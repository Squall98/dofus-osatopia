#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tableau de bord du bot de vote
==============================

Petite interface web pour diagnostiquer et debloquer le bot sans SSH, depuis
un telephone ou un PC. Concue pour l'usage type : tu recois une alerte Discord,
tu tapes sur le lien, tu vois ce qui cloche, tu colles de nouveaux cookies,
tu redemarres. Trois taps.

Ce qu'elle expose :
  - l'etat du service systemd et depuis quand
  - le dernier vote, le prochain, les compteurs du recap
  - la validite des cookies (nombre, expirations)
  - les dernieres lignes du journal, rafraichies toutes les 10 s
  - des boutons : redemarrer / arreter / demarrer, tester Discord,
    diagnostiquer la page, forcer le recap
  - un champ pour coller un export Cookie-Editor : il est valide, ecrit en
    chmod 600, puis le service est redemarre

Acces : un jeton, lu depuis jeton.txt (genere au premier lancement).
Le serveur ecoute sur le LAN et le tailnet, jamais sur Internet.

Lancement : ./venv/bin/python tableau_bord.py  (ou via le service bot-vote-web)
"""

import json
import re
import secrets
import subprocess
import time
from datetime import datetime
from pathlib import Path

from flask import Flask, jsonify, request, make_response

import bot_vote

RACINE = Path(__file__).resolve().parent
FICHIER_JETON = RACINE / "jeton.txt"
SERVICE = "bot-vote"
PORT = 8787

app = Flask(__name__)


# ==============================================================================
#  Authentification
# ==============================================================================

def jeton_acces():
    """Lit le jeton, ou en genere un au premier lancement."""
    if FICHIER_JETON.exists():
        jeton = FICHIER_JETON.read_text(encoding="utf-8").strip()
        if jeton:
            return jeton
    jeton = secrets.token_urlsafe(24)
    FICHIER_JETON.write_text(jeton + "\n", encoding="utf-8")
    FICHIER_JETON.chmod(0o600)
    return jeton


JETON = jeton_acces()


def acces_autorise():
    """Le jeton peut venir de l'URL (premier acces) ou du cookie (ensuite)."""
    fourni = request.args.get("jeton") or request.cookies.get("jeton_bot")
    return bool(fourni) and secrets.compare_digest(fourni, JETON)


# ==============================================================================
#  Collecte d'informations
# ==============================================================================

def executer(commande, delai=25):
    """Lance une commande et renvoie (code, sortie)."""
    try:
        r = subprocess.run(commande, capture_output=True, text=True,
                           timeout=delai, check=False)
        return r.returncode, (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "Delai depasse ({} s).".format(delai)
    except OSError as e:
        return 1, str(e)


def etat_service():
    _, actif = executer(["systemctl", "is-active", SERVICE], 10)
    _, depuis = executer(
        ["systemctl", "show", SERVICE, "-p", "ActiveEnterTimestamp", "--value"], 10)
    _, code = executer(
        ["systemctl", "show", SERVICE, "-p", "ExecMainStatus", "--value"], 10)
    return {"actif": actif, "depuis": depuis, "code_sortie": code}


def etat_cookies(config):
    try:
        _, cookies = bot_vote.charger_cookies(config["fichier_cookies"])
    except Exception as e:
        return {"ok": False, "message": str(e), "total": 0, "expires": []}

    maintenant = time.time()
    expires, bientot = [], []
    for c in cookies:
        fin = c.get("expires", 0)
        if not fin:
            continue
        if fin < maintenant:
            expires.append(c["name"])
        elif fin < maintenant + 7 * 86400:
            bientot.append(c["name"])

    # Seul le cookie de session longue duree conditionne la connexion. Les
    # jetons courts (XSRF-TOKEN, vote_<id>) expirent en permanence et sont
    # regeneres par le site a chaque visite : les signaler en rouge enverrait
    # chercher un probleme qui n'existe pas.
    session = next((c for c in cookies if c["name"].startswith("remember_web_")), None)
    fin_session = None
    session_valide = False
    if session:
        fin = session.get("expires", 0)
        session_valide = (not fin) or fin > maintenant
        if fin:
            fin_session = datetime.fromtimestamp(fin).strftime("%d/%m/%Y")

    if not session:
        message = "cookie de session absent"
    elif not session_valide:
        message = "session expiree"
    else:
        message = "{} cookies".format(len(cookies))

    return {
        "ok": session_valide,
        "message": message,
        "total": len(cookies),
        "expires": expires,       # informatif : jetons courts, sans gravite
        "bientot": bientot,
        "fin_session": fin_session,
    }


def dernieres_lignes(nombre=40):
    fichier = bot_vote.FICHIER_LOG
    if not fichier.exists():
        return []
    try:
        with open(fichier, encoding="utf-8", errors="replace") as f:
            return [l.rstrip() for l in f.readlines()[-nombre:]]
    except OSError as e:
        return ["Lecture du journal impossible : {}".format(e)]


def diagnostic_rapide(lignes):
    """
    Traduit le journal en un verdict lisible, avec la marche a suivre.
    C'est le coeur de l'outil : savoir quoi faire sans lire les logs.
    """
    texte = "\n".join(lignes[-25:])

    if re.search(r"Defi Cloudflare \(HTTP", texte):
        m = re.search(r"tentative (\d+)/(\d+)", texte)
        progression = " (tentative {}/{})".format(*m.groups()) if m else ""
        return {
            "niveau": "alerte",
            "titre": "Cloudflare demande une verification" + progression,
            "explication": (
                "L'IP de la VM est challengee par Cloudflare. C'est presque "
                "toujours passager et le bot reessaie tout seul, avec un delai "
                "qui double a chaque fois."),
            "action": (
                "Ne fais rien pour l'instant : laisse-le reessayer. Si ca dure "
                "plus de deux heures, redemarre la box pour changer d'IP "
                "publique, puis redemarre le bot."),
        }

    if "Blocage Cloudflare persistant" in texte:
        return {
            "niveau": "erreur",
            "titre": "Cloudflare bloque depuis plusieurs heures",
            "explication": ("Le bot continue de reessayer toutes les heures et "
                            "repartira tout seul des que ca se debloque."),
            "action": ("Tu peux attendre. Pour accelerer : redemarre ta box "
                       "(nouvelle IP publique), puis Redemarrer le bot."),
        }

    if "retour a la normale" in texte.lower():
        return {
            "niveau": "ok",
            "titre": "Sorti d'un blocage Cloudflare",
            "explication": "La page est de nouveau accessible, le rythme normal a repris.",
            "action": "",
        }

    if "Session expiree" in texte:
        return {
            "niveau": "erreur",
            "titre": "Session expiree",
            "explication": "Les cookies ne sont plus valides cote site.",
            "action": ("Reconnecte-toi sur serveur-prive.net, exporte tes cookies "
                       "avec Cookie-Editor, et colle-les ci-dessous."),
        }

    if "Vote enregistre" in texte:
        return {
            "niveau": "ok",
            "titre": "Tout va bien",
            "explication": "Le dernier vote est passe. Le bot attend le prochain creneau.",
            "action": "",
        }

    if "vote en cooldown" in texte or "Compte a rebours" in texte:
        return {
            "niveau": "ok",
            "titre": "En veille",
            "explication": "Le bot attend la reouverture du vote.",
            "action": "",
        }

    return {
        "niveau": "neutre",
        "titre": "Etat indetermine",
        "explication": "Rien de caracteristique dans les dernieres lignes.",
        "action": "Regarde le journal ci-dessous, ou lance un diagnostic.",
    }


# ==============================================================================
#  API
# ==============================================================================

@app.route("/api/etat")
def api_etat():
    if not acces_autorise():
        return jsonify({"erreur": "jeton invalide"}), 403

    config = bot_vote.charger_config()
    etat = bot_vote.Etat(bot_vote.FICHIER_ETAT).donnees
    lignes = dernieres_lignes(40)

    return jsonify({
        "service": etat_service(),
        "cookies": etat_cookies(config),
        "stats": etat,
        "journal": lignes,
        "diagnostic": diagnostic_rapide(lignes),
        "horodatage": datetime.now().strftime("%d/%m %H:%M:%S"),
    })


ACTIONS = {
    "redemarrer": (["sudo", "systemctl", "restart", SERVICE], 40),
    "arreter": (["sudo", "systemctl", "stop", SERVICE], 40),
    "demarrer": (["sudo", "systemctl", "start", SERVICE], 40),
}


@app.route("/api/action/<nom>", methods=["POST"])
def api_action(nom):
    if not acces_autorise():
        return jsonify({"erreur": "jeton invalide"}), 403

    python = str(RACINE / "venv" / "bin" / "python")
    script = str(RACINE / "bot_vote.py")

    if nom in ACTIONS:
        commande, delai = ACTIONS[nom]
    elif nom == "test-discord":
        commande, delai = [python, script, "--test-discord"], 60
    elif nom == "recap":
        commande, delai = [python, script, "--recap"], 60
    elif nom == "diagnostic":
        commande, delai = [python, script, "--inspect"], 180
    else:
        return jsonify({"erreur": "action inconnue"}), 400

    code, sortie = executer(commande, delai)
    return jsonify({"ok": code == 0, "code": code,
                    "sortie": sortie[-4000:] or "(aucune sortie)"})


@app.route("/api/cookies", methods=["POST"])
def api_cookies():
    if not acces_autorise():
        return jsonify({"erreur": "jeton invalide"}), 403

    brut = (request.json or {}).get("contenu", "").strip()
    if not brut:
        return jsonify({"ok": False, "message": "Colle d'abord l'export Cookie-Editor."})

    # 1. JSON valide ?
    try:
        donnees = json.loads(brut)
    except json.JSONDecodeError as e:
        return jsonify({"ok": False,
                        "message": "Ce n'est pas du JSON valide : {}".format(e)})

    config = bot_vote.charger_config()
    chemin = Path(config["fichier_cookies"])

    # 2. Exploitable par le bot ? On ecrit dans un fichier temporaire et on le
    #    valide avec le meme code que le bot, avant de toucher a l'existant.
    temporaire = chemin.with_suffix(".nouveau")
    temporaire.write_text(json.dumps(donnees, ensure_ascii=False), encoding="utf-8")
    try:
        _, cookies = bot_vote.charger_cookies(temporaire)
    except Exception as e:
        temporaire.unlink(missing_ok=True)
        return jsonify({"ok": False, "message": "Cookies inexploitables : {}".format(e)})

    # 3. La session longue duree est-elle presente ? Sans elle, le bot sera
    #    deconnecte des le premier cycle.
    if not any(c["name"].startswith("remember_web_") for c in cookies):
        temporaire.unlink(missing_ok=True)
        return jsonify({"ok": False, "message": (
            "Il manque le cookie de session (remember_web_...). "
            "Verifie que tu etais bien connecte sur serveur-prive.net au moment "
            "de l'export.")})

    # 4. Sauvegarde de l'ancien, puis remplacement.
    if chemin.exists():
        chemin.replace(chemin.with_suffix(".precedent"))
    temporaire.replace(chemin)
    chemin.chmod(0o600)

    code, sortie = executer(ACTIONS["redemarrer"][0], 40)
    return jsonify({
        "ok": True,
        "message": "{} cookies enregistres. Service {}.".format(
            len(cookies), "redemarre" if code == 0 else "NON redemarre"),
        "sortie": sortie,
    })


# ==============================================================================
#  Reglages modifiables depuis l'interface
# ==============================================================================

# Volontairement limite aux reglages de comportement. Les webhooks et chemins
# ne sont pas editables ici : une faute de frappe couperait les alertes, et
# c'est exactement ce dont on a besoin quand ca va mal.
REGLAGES = [
    {"cle": "vote_automatique", "type": "bool", "libelle": "Voter automatiquement",
     "aide": "Decoche pour recevoir seulement un rappel Discord sans que le bot clique."},
    {"cle": "discord_verbeux", "type": "bool", "libelle": "Flux detaille sur Discord",
     "aide": "Un message par cycle dans #vote-journal (~16 par jour)."},
    {"cle": "recap_quotidien_actif", "type": "bool", "libelle": "Recap quotidien",
     "aide": "Le bilan du jour dans #vote-recap."},
    {"cle": "recap_quotidien_heure", "type": "heure", "libelle": "Heure du recap",
     "aide": "Heure francaise, format HH:MM."},
    {"cle": "marge_securite_secondes", "type": "entier", "libelle": "Marge de securite (s)",
     "min": 0, "max": 600,
     "aide": "Ajoutee au compte a rebours avant de retenter un vote."},
    {"cle": "intervalle_verification_secondes", "type": "entier",
     "libelle": "Revanche apres incident (s)", "min": 60, "max": 3600,
     "aide": "Delai avant nouvelle verification quand l'etat est indetermine."},
    {"cle": "pause_cloudflare_secondes", "type": "entier",
     "libelle": "1re attente apres blocage (s)", "min": 60, "max": 3600,
     "aide": "Point de depart du delai qui double a chaque echec."},
    {"cle": "pause_cloudflare_max_secondes", "type": "entier",
     "libelle": "Attente maximale (s)", "min": 300, "max": 21600,
     "aide": "Plafond du delai entre deux tentatives."},
    {"cle": "max_defis_cloudflare", "type": "entier",
     "libelle": "Tentatives avant alerte forte", "min": 2, "max": 30,
     "aide": "Au-dela, une alerte avec ping. Le bot continue quand meme."},
    {"cle": "abandon_apres_cloudflare", "type": "bool",
     "libelle": "Arreter le bot apres ce seuil",
     "aide": "Deconseille : laisser decoche permet au bot de repartir seul."},
]

CLES_REGLAGES = {r["cle"]: r for r in REGLAGES}


@app.route("/api/config")
def api_config_lire():
    if not acces_autorise():
        return jsonify({"erreur": "jeton invalide"}), 403
    config = bot_vote.charger_config()
    return jsonify({
        "schema": REGLAGES,
        "valeurs": {r["cle"]: config.get(r["cle"]) for r in REGLAGES},
    })


@app.route("/api/config", methods=["POST"])
def api_config_ecrire():
    if not acces_autorise():
        return jsonify({"erreur": "jeton invalide"}), 403

    envoi = (request.json or {}).get("valeurs", {})
    propres, erreurs = {}, []

    for cle, valeur in envoi.items():
        regle = CLES_REGLAGES.get(cle)
        if not regle:
            continue  # on ignore tout ce qui n'est pas explicitement editable

        if regle["type"] == "bool":
            propres[cle] = bool(valeur)

        elif regle["type"] == "entier":
            try:
                n = int(valeur)
            except (TypeError, ValueError):
                erreurs.append("{} : nombre attendu.".format(regle["libelle"]))
                continue
            if not (regle["min"] <= n <= regle["max"]):
                erreurs.append("{} : doit etre entre {} et {}.".format(
                    regle["libelle"], regle["min"], regle["max"]))
                continue
            propres[cle] = n

        elif regle["type"] == "heure":
            if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(valeur).strip()):
                erreurs.append("{} : format HH:MM attendu.".format(regle["libelle"]))
                continue
            propres[cle] = str(valeur).strip()

    if erreurs:
        return jsonify({"ok": False, "message": " ".join(erreurs)})

    # Coherence : un plafond inferieur au delai de depart n'aurait aucun sens.
    config = bot_vote.charger_config()
    depart = propres.get("pause_cloudflare_secondes",
                         config.get("pause_cloudflare_secondes"))
    plafond = propres.get("pause_cloudflare_max_secondes",
                          config.get("pause_cloudflare_max_secondes"))
    if plafond < depart:
        return jsonify({"ok": False, "message": (
            "L'attente maximale ({} s) ne peut pas etre inferieure a la premiere "
            "attente ({} s).".format(plafond, depart))})

    chemin = bot_vote.FICHIER_CONFIG
    brut = json.loads(chemin.read_text(encoding="utf-8"))
    brut.update(propres)
    chemin.with_suffix(".json.precedent").write_text(
        json.dumps(json.loads(chemin.read_text(encoding="utf-8")), indent=2,
                   ensure_ascii=False) + "\n", encoding="utf-8")
    chemin.write_text(json.dumps(brut, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    chemin.chmod(0o600)

    code, _ = executer(ACTIONS["redemarrer"][0], 40)
    return jsonify({"ok": True, "message": "{} reglage(s) enregistre(s). Service {}.".format(
        len(propres), "redemarre" if code == 0 else "NON redemarre")})


# ==============================================================================
#  Interface
# ==============================================================================

PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bot Vote Dofus</title>
<style>
  :root {
    --fond: #14161a; --carte: #1d2027; --bord: #2c313b;
    --texte: #e7e9ee; --doux: #9aa1ae;
    --ok: #2ecc71; --alerte: #e67e22; --erreur: #e74c3c; --accent: #3498db;
  }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 14px; background: var(--fond); color: var(--texte);
         font: 15px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
  h1 { font-size: 19px; margin: 0 0 4px; }
  .sous { color: var(--doux); font-size: 13px; margin-bottom: 14px; }
  .carte { background: var(--carte); border: 1px solid var(--bord);
           border-radius: 12px; padding: 14px; margin-bottom: 12px; }
  .carte h2 { font-size: 13px; text-transform: uppercase; letter-spacing: .06em;
              color: var(--doux); margin: 0 0 10px; font-weight: 600; }
  .verdict { border-left: 4px solid var(--doux); padding-left: 12px; }
  .verdict.ok { border-color: var(--ok); }
  .verdict.alerte { border-color: var(--alerte); }
  .verdict.erreur { border-color: var(--erreur); }
  .verdict .titre { font-weight: 700; font-size: 17px; margin-bottom: 6px; }
  .verdict .action { margin-top: 10px; padding: 10px; border-radius: 8px;
                     background: rgba(52,152,219,.12); font-size: 14px; }
  .grille { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 10px; }
  .kpi { background: #171a20; border: 1px solid var(--bord); border-radius: 9px; padding: 10px; }
  .kpi .val { font-size: 20px; font-weight: 700; }
  .kpi .lib { color: var(--doux); font-size: 11px; text-transform: uppercase;
              letter-spacing: .05em; margin-top: 2px; }
  .pastille { display: inline-block; padding: 3px 9px; border-radius: 20px;
              font-size: 12px; font-weight: 700; }
  .pastille.ok { background: rgba(46,204,113,.18); color: var(--ok); }
  .pastille.ko { background: rgba(231,76,60,.18); color: var(--erreur); }
  button { font: inherit; font-weight: 600; border: 1px solid var(--bord);
           background: #262b34; color: var(--texte); border-radius: 9px;
           padding: 11px 14px; cursor: pointer; }
  button:hover { background: #2f3540; }
  button.primaire { background: var(--accent); border-color: var(--accent); color: #fff; }
  button.danger { background: rgba(231,76,60,.16); border-color: rgba(231,76,60,.4);
                  color: #ff8b7e; }
  button:disabled { opacity: .5; cursor: wait; }
  .boutons { display: flex; flex-wrap: wrap; gap: 8px; }
  textarea { width: 100%; min-height: 130px; background: #12141a; color: var(--texte);
             border: 1px solid var(--bord); border-radius: 9px; padding: 10px;
             font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 12px; }
  pre { background: #12141a; border: 1px solid var(--bord); border-radius: 9px;
        padding: 10px; overflow-x: auto; font-size: 11.5px; line-height: 1.45;
        max-height: 340px; margin: 0; }
  .msg { margin-top: 10px; padding: 10px; border-radius: 8px; font-size: 14px; display: none; }
  .msg.ok { background: rgba(46,204,113,.14); color: var(--ok); display: block; }
  .msg.ko { background: rgba(231,76,60,.14); color: #ff8b7e; display: block; }
  .ligne-err { color: #ff8b7e; }
  .ligne-warn { color: #f0b27a; }
  .reglage { display: flex; align-items: center; gap: 12px; padding: 10px 0;
             border-bottom: 1px solid var(--bord); }
  .reglage:last-child { border-bottom: 0; }
  .reglage-txt { flex: 1; min-width: 0; }
  .reglage-lib { font-weight: 600; }
  .reglage-aide { color: var(--doux); font-size: 12.5px; margin-top: 2px; }
  .reglage-champ input[type=number] { width: 92px; }
  .reglage-champ input[type=number], .reglage-champ input[type=time] {
    background: #12141a; color: var(--texte); border: 1px solid var(--bord);
    border-radius: 8px; padding: 9px; font: inherit; }
  .reglage-champ input[type=checkbox] { width: 26px; height: 26px; accent-color: var(--accent); }
</style>
</head>
<body>
  <h1>Bot Vote Dofus</h1>
  <div class="sous" id="maj">Chargement…</div>

  <div class="carte">
    <div class="verdict" id="verdict">
      <div class="titre">…</div>
      <div class="expl"></div>
    </div>
  </div>

  <div class="carte">
    <h2>Etat</h2>
    <div class="grille" id="kpis"></div>
  </div>

  <div class="carte">
    <h2>Actions</h2>
    <div class="boutons">
      <button class="primaire" onclick="agir('redemarrer', this)">Redemarrer le bot</button>
      <button onclick="agir('diagnostic', this)">Diagnostiquer</button>
      <button onclick="agir('test-discord', this)">Tester Discord</button>
      <button onclick="agir('recap', this)">Forcer le recap</button>
      <button class="danger" onclick="agir('arreter', this)">Arreter</button>
      <button onclick="agir('demarrer', this)">Demarrer</button>
    </div>
    <div class="msg" id="msg-action"></div>
    <pre id="sortie-action" style="display:none; margin-top:10px"></pre>
  </div>

  <div class="carte">
    <h2>Reglages</h2>
    <div id="reglages"></div>
    <div class="boutons" style="margin-top:12px">
      <button class="primaire" onclick="enregistrerReglages(this)">Enregistrer et redemarrer</button>
    </div>
    <div class="msg" id="msg-reglages"></div>
  </div>

  <div class="carte">
    <h2>Remplacer les cookies</h2>
    <div class="sous" style="margin:0 0 10px">
      Connecte-toi sur serveur-prive.net, Cookie-Editor puis Export as JSON, et colle ici.
      Le contenu est verifie avant d'ecraser l'existant, et le bot redemarre tout seul.
    </div>
    <textarea id="cookies" placeholder="[ { &quot;domain&quot;: &quot;serveur-prive.net&quot;, ... } ]"></textarea>
    <div class="boutons" style="margin-top:10px">
      <button class="primaire" onclick="envoyerCookies(this)">Valider et redemarrer</button>
    </div>
    <div class="msg" id="msg-cookies"></div>
  </div>

  <div class="carte">
    <h2>Journal</h2>
    <pre id="journal">…</pre>
  </div>

<script>
const jeton = new URLSearchParams(location.search).get('jeton');
if (jeton) {
  document.cookie = 'jeton_bot=' + jeton + '; path=/; max-age=31536000; SameSite=Strict';
  history.replaceState({}, '', location.pathname);
}

function texte(el, v) { document.querySelector(el).textContent = v; }

async function rafraichir() {
  try {
    const r = await fetch('/api/etat');
    if (!r.ok) { texte('#maj', 'Acces refuse : jeton invalide.'); return; }
    const d = await r.json();

    const v = d.diagnostic;
    const bloc = document.getElementById('verdict');
    bloc.className = 'verdict ' + v.niveau;
    bloc.querySelector('.titre').textContent = v.titre;
    bloc.querySelector('.expl').textContent = v.explication;
    let action = bloc.querySelector('.action');
    if (v.action) {
      if (!action) { action = document.createElement('div'); action.className = 'action'; bloc.appendChild(action); }
      action.textContent = 'A faire : ' + v.action;
    } else if (action) { action.remove(); }

    const s = d.service, c = d.cookies, st = d.stats;
    const pastille = (ok, txt) => '<span class="pastille ' + (ok ? 'ok' : 'ko') + '">' + txt + '</span>';
    document.getElementById('kpis').innerHTML = [
      ['Service', pastille(s.actif === 'active', s.actif)],
      ['Cookies', pastille(c.ok, c.total + ' charges')],
      ['Session jusqu\\'au', c.fin_session || '-'],
      ['Votes reussis', st.votes_reussis],
      ['Votes rates', st.votes_rates],
      ['Dernier vote', (st.dernier_vote || '-').replace('T', ' ').slice(5, 16)],
      ['Incidents reseau', st.incidents_reseau],
      ['Cycles', st.cycles],
    ].map(([lib, val]) =>
      '<div class="kpi"><div class="val">' + val + '</div><div class="lib">' + lib + '</div></div>'
    ).join('');

    document.getElementById('journal').innerHTML = d.journal.map(l => {
      const cls = /ERROR/.test(l) ? 'ligne-err' : (/WARNING/.test(l) ? 'ligne-warn' : '');
      const propre = l.replace(/[&<>]/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;'}[m]));
      return cls ? '<span class="' + cls + '">' + propre + '</span>' : propre;
    }).join('\\n');

    texte('#maj', 'Mis a jour a ' + d.horodatage);
  } catch (e) {
    texte('#maj', 'Serveur injoignable : ' + e.message);
  }
}

async function agir(nom, bouton) {
  const msg = document.getElementById('msg-action');
  const sortie = document.getElementById('sortie-action');
  const anciens = document.querySelectorAll('button');
  anciens.forEach(b => b.disabled = true);
  const libelle = bouton.textContent;
  bouton.textContent = 'En cours…';
  msg.className = 'msg'; sortie.style.display = 'none';
  try {
    const r = await fetch('/api/action/' + nom, {method: 'POST'});
    const d = await r.json();
    msg.className = 'msg ' + (d.ok ? 'ok' : 'ko');
    msg.textContent = d.ok ? 'Termine.' : 'Echec (code ' + d.code + ').';
    if (d.sortie && d.sortie !== '(aucune sortie)') {
      sortie.textContent = d.sortie; sortie.style.display = 'block';
    }
  } catch (e) {
    msg.className = 'msg ko'; msg.textContent = 'Erreur : ' + e.message;
  } finally {
    anciens.forEach(b => b.disabled = false);
    bouton.textContent = libelle;
    rafraichir();
  }
}

async function envoyerCookies(bouton) {
  const msg = document.getElementById('msg-cookies');
  const zone = document.getElementById('cookies');
  bouton.disabled = true; bouton.textContent = 'Verification…';
  try {
    const r = await fetch('/api/cookies', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({contenu: zone.value})
    });
    const d = await r.json();
    msg.className = 'msg ' + (d.ok ? 'ok' : 'ko');
    msg.textContent = d.message;
    if (d.ok) zone.value = '';
  } catch (e) {
    msg.className = 'msg ko'; msg.textContent = 'Erreur : ' + e.message;
  } finally {
    bouton.disabled = false; bouton.textContent = 'Valider et redemarrer';
    rafraichir();
  }
}

let schemaReglages = [];

async function chargerReglages() {
  try {
    const r = await fetch('/api/config');
    if (!r.ok) return;
    const d = await r.json();
    schemaReglages = d.schema;
    document.getElementById('reglages').innerHTML = d.schema.map(reg => {
      const v = d.valeurs[reg.cle];
      let champ;
      if (reg.type === 'bool') {
        champ = '<input type="checkbox" id="reg-' + reg.cle + '"' + (v ? ' checked' : '') + '>';
      } else if (reg.type === 'heure') {
        champ = '<input type="time" id="reg-' + reg.cle + '" value="' + (v || '09:00') + '">';
      } else {
        champ = '<input type="number" id="reg-' + reg.cle + '" value="' + v +
                '" min="' + reg.min + '" max="' + reg.max + '">';
      }
      return '<div class="reglage">' +
               '<div class="reglage-txt"><div class="reglage-lib">' + reg.libelle + '</div>' +
               '<div class="reglage-aide">' + reg.aide + '</div></div>' +
               '<div class="reglage-champ">' + champ + '</div>' +
             '</div>';
    }).join('');
  } catch (e) { /* silencieux : le reste de la page reste utilisable */ }
}

async function enregistrerReglages(bouton) {
  const msg = document.getElementById('msg-reglages');
  const valeurs = {};
  for (const reg of schemaReglages) {
    const el = document.getElementById('reg-' + reg.cle);
    if (!el) continue;
    valeurs[reg.cle] = (reg.type === 'bool') ? el.checked : el.value;
  }
  bouton.disabled = true; bouton.textContent = 'Enregistrement…';
  try {
    const r = await fetch('/api/config', {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({valeurs})
    });
    const d = await r.json();
    msg.className = 'msg ' + (d.ok ? 'ok' : 'ko');
    msg.textContent = d.message;
  } catch (e) {
    msg.className = 'msg ko'; msg.textContent = 'Erreur : ' + e.message;
  } finally {
    bouton.disabled = false; bouton.textContent = 'Enregistrer et redemarrer';
    chargerReglages(); rafraichir();
  }
}

rafraichir();
chargerReglages();
setInterval(rafraichir, 10000);
</script>
</body>
</html>"""


@app.route("/")
def accueil():
    if not acces_autorise():
        return ("<h2 style='font-family:sans-serif'>Acces refuse</h2>"
                "<p style='font-family:sans-serif'>Ajoute <code>?jeton=...</code> "
                "a l'URL. Le jeton est dans <code>~/bot_vote/jeton.txt</code>.</p>"), 403
    reponse = make_response(PAGE)
    reponse.headers["Content-Type"] = "text/html; charset=utf-8"
    return reponse


if __name__ == "__main__":
    print("=" * 62)
    print("Tableau de bord du bot de vote")
    print("=" * 62)
    print("URL locale  : http://192.168.X.X:{}/?jeton={}".format(PORT, JETON))
    print("URL tailnet : http://IP-TAILSCALE:{}/?jeton={}".format(PORT, JETON))
    print("Jeton stocke dans : {}".format(FICHIER_JETON))
    print("=" * 62)
    app.run(host="0.0.0.0", port=PORT, threaded=True)
