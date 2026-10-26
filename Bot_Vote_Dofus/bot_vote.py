#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot de surveillance des votes serveur-prive.net
===============================================

Tourne 24/7 sur Debian. Il ouvre la page de vote dans un Chromium invisible en
reutilisant une session (cookies.json), puis :

  - Cas A (connecte, vote pas encore dispo) : il lit le compte a rebours du site,
    calcule la duree exacte et se met en veille jusqu'a la reouverture du vote.
  - Cas A' (connecte, vote dispo)           : il clique sur "Je vote maintenant",
    verifie la confirmation du site, notifie Discord, puis se remet en veille
    jusqu'au prochain creneau.
  - Cas B (page inexploitable)              : site down (5xx / 52x Cloudflare),
    defi Cloudflare, ou page inattendue. Le bot reessaie avec un delai qui
    double, alerte une fois, et NE S'ARRETE PAS -- ces incidents se resorbent
    seuls. Il notifie le retour a la normale.
  - Cas C (session reellement expiree)      : conclu uniquement depuis une vraie
    page du site montrant le lien "Se connecter". La, et seulement la, pause
    complete en attendant une mise a jour de cookies.json.

Regle de conception centrale : ne jamais rien conclure a partir d'une page qui
n'est pas le site. Les trois incidents de production (403 Cloudflare, 522 site
down, page vide) ont tous ete pris a tort pour une session perdue.

Note sur le captcha : deconnecte, le formulaire de vote embarque un MTCaptcha.
Connecte avec EasyVote actif, le site le retire de lui-meme ("Pas de captcha a
completer pour voter") et le vote se reduit a un clic. Le bot ne contourne donc
aucun captcha : il n'y en a pas dans ce parcours. Si le captcha reapparaissait,
le clic echouerait et le bot alerterait sur Discord au lieu d'insister --
mettre alors "vote_automatique": false pour revenir aux simples rappels.

Usage :
    python3 bot_vote.py                 # boucle de surveillance (mode normal)
    python3 bot_vote.py --check         # verifie config + cookies, puis quitte
    python3 bot_vote.py --test-discord  # envoie une notification de test
    python3 bot_vote.py --once          # un seul passage, puis quitte
    python3 bot_vote.py --inspect       # dump des selecteurs de la page (debug)
"""

import argparse
import json
import logging
import logging.handlers
import re
import signal
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

RACINE = Path(__file__).resolve().parent
FICHIER_CONFIG = RACINE / "config.json"
FICHIER_LOG = RACINE / "historique.log"
FICHIER_ETAT = RACINE / "etat.json"

# Marqueurs d'une page de defi Cloudflare (et non de la vraie page).
MARQUEURS_CLOUDFLARE = (
    "just a moment",
    "un instant",
    "checking your browser",
    "verification de votre navigateur",
)

log = logging.getLogger("bot_vote")

# Drapeau bascule par SIGTERM/SIGINT pour un arret propre (systemctl stop).
_arret_demande = False


def _demande_arret(signum, _frame):
    global _arret_demande
    _arret_demande = True
    log.info("Signal %s recu : arret propre demande.", signum)


# ==============================================================================
#  Journalisation
# ==============================================================================

def configurer_logs(verbeux=False):
    """Logs horodates, en console et dans historique.log (avec rotation)."""
    log.setLevel(logging.DEBUG if verbeux else logging.INFO)
    log.handlers.clear()

    format_log = logging.Formatter(
        "%(asctime)s - %(levelname)-7s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )

    # 5 fichiers de 2 Mo : l'historique ne peut pas saturer le disque.
    fichier = logging.handlers.RotatingFileHandler(
        FICHIER_LOG, maxBytes=2_000_000, backupCount=5, encoding="utf-8"
    )
    fichier.setFormatter(format_log)
    log.addHandler(fichier)

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(format_log)
    log.addHandler(console)


# ==============================================================================
#  Configuration
# ==============================================================================

CONFIG_DEFAUT = {
    "url_cible": "https://serveur-prive.net/dofus/alterya/vote",
    "fichier_cookies": "cookies.json",
    "webhook_discord": "",
    "discord_user_id": "",
    "chemin_chromium": "/usr/bin/chromium",
    "headless": True,
    "user_agent": (
        "Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36"
    ),
    "selecteur_temoin_deconnecte": "a[href*='/connexion']",
    "selecteur_temoin_connecte": "a[href*='/deconnexion'], a[href*='/mon-compte'], .header-user, .user-menu",
    "selecteur_formulaire_vote": "#voteForm",
    "selecteur_bouton_vote": "#voteBtn",
    "selecteur_compte_a_rebours": ".ajax-msg, .bloc-vote",
    "vote_automatique": True,
    "marge_securite_secondes": 20,
    "intervalle_verification_secondes": 300,
    "intervalle_rappel_secondes": 3600,
    "pause_erreur_secondes": 300,
    "max_erreurs_avant_alerte": 3,

    # Defis Cloudflare : on reessaie avec un delai qui double, plutot que
    # d'abandonner au premier 403 (qui est presque toujours transitoire).
    "pause_cloudflare_secondes": 300,
    "pause_cloudflare_max_secondes": 3600,
    # Nombre d'essais avant d'alerter. Passe ce seuil, le bot n'abandonne PAS :
    # il continue toutes les pause_cloudflare_max_secondes jusqu'a ce que ca
    # repasse, puis notifie le retour a la normale.
    "max_defis_cloudflare": 6,
    # A ne passer a true que si tu preferes l'ancien comportement (arret net).
    "abandon_apres_cloudflare": False,

    # --- Remontee d'informations sur Discord ---
    # Trois canaux possibles. Chaque webhook vide retombe sur webhook_discord,
    # donc une config a un seul webhook continue de fonctionner.
    #   webhook_discord       -> alertes (ce qui demande une action)
    #   webhook_discord_logs  -> flux detaille, un embed par cycle
    #   webhook_discord_recap -> recap quotidien (retombe sur logs si vide)
    "webhook_discord_logs": "",
    "webhook_discord_recap": "",
    # Un embed structure a chaque cycle de surveillance (~16 par jour).
    "discord_verbeux": True,
    "recap_quotidien_actif": True,
    "recap_quotidien_heure": "09:00",
}


def charger_config():
    if not FICHIER_CONFIG.exists():
        raise SystemExit(
            "ERREUR : {} est introuvable.\n"
            "Copie config.example.json en config.json puis complete-le.".format(FICHIER_CONFIG)
        )
    with open(FICHIER_CONFIG, encoding="utf-8") as f:
        perso = json.load(f)

    config = dict(CONFIG_DEFAUT)
    config.update(perso)

    # Le chemin des cookies est relatif au dossier du script.
    chemin = Path(config["fichier_cookies"])
    if not chemin.is_absolute():
        chemin = RACINE / chemin
    config["fichier_cookies"] = str(chemin)
    return config


# ==============================================================================
#  Notifications Discord
# ==============================================================================

class Notificateur:
    """
    Envoi vers Discord, sur trois canaux :
      - "alertes" : ce qui demande une action de ta part (session morte, vote rate).
      - "journal" : le flux detaille, un embed par cycle.
      - "recap"   : le bilan quotidien.

    Chaque webhook non renseigne retombe sur le precedent, et en dernier
    ressort sur celui des alertes : une config a un seul webhook marche donc
    telle quelle. Les separer garde les alertes lisibles et evite que le
    recap soit enterre sous le flux.
    """

    COULEURS = {
        "info": 0x3498DB,      # bleu
        "succes": 0x2ECC71,    # vert
        "alerte": 0xE67E22,    # orange
        "erreur": 0xE74C3C,    # rouge
        "neutre": 0x95A5A6,    # gris (cycles de routine)
        "recap": 0x9B59B6,     # violet (recap quotidien)
    }

    def __init__(self, config):
        alertes = (config.get("webhook_discord") or "").strip()
        journal = (config.get("webhook_discord_logs") or "").strip()
        recap = (config.get("webhook_discord_recap") or "").strip()

        self.webhooks = {
            "alertes": alertes,
            "journal": journal or alertes,
            "recap": recap or journal or alertes,
        }
        self.user_id = (config.get("discord_user_id") or "").strip()
        self.actif = alertes.startswith("https://")
        self.nb_canaux = len(set(w for w in self.webhooks.values() if w))
        self.canaux_separes = self.nb_canaux > 1

        if not self.actif:
            log.warning(
                "Aucun webhook Discord valide dans config.json : "
                "les alertes ne seront ecrites que dans les logs."
            )

    def envoyer(self, titre, message="", niveau="info", url=None,
                mentionner=False, champs=None, canal="alertes"):
        """
        champs : liste de tuples (nom, valeur, en_ligne) rendus en champs d'embed.
        canal  : "alertes", "journal" ou "recap".
        """
        log_fn = log.error if niveau == "erreur" else log.info
        log_fn("[Discord/%s] %s%s", canal, titre, " - " + message if message else "")

        cible = self.webhooks.get(canal, self.webhooks["alertes"])
        if not cible.startswith("https://"):
            return False

        embed = {
            "title": titre,
            "color": self.COULEURS.get(niveau, self.COULEURS["info"]),
            "timestamp": datetime.utcnow().isoformat(),
            "footer": {"text": "Bot Vote Dofus - FreeLLMAPI"},
        }
        if message:
            embed["description"] = message
        if url:
            embed["url"] = url
        if champs:
            # Discord plafonne a 25 champs par embed.
            embed["fields"] = [
                {"name": str(nom)[:256], "value": str(valeur)[:1024] or "-",
                 "inline": bool(en_ligne)}
                for nom, valeur, en_ligne in champs[:25]
            ]

        # Le ping force la notification push sur le telephone.
        contenu = "<@{}>".format(self.user_id) if (mentionner and self.user_id) else ""

        payload = {"content": contenu, "embeds": [embed]}

        # 3 tentatives : une coupure reseau ne doit pas faire perdre l'alerte.
        for tentative in range(1, 4):
            try:
                r = requests.post(cible, json=payload, timeout=15)
                if r.status_code in (200, 204):
                    return True
                # 429 = rate limit Discord, on respecte le delai annonce.
                if r.status_code == 429:
                    attente = r.json().get("retry_after", 5)
                    log.warning("Discord rate limit, nouvelle tentative dans %ss.", attente)
                    time.sleep(float(attente))
                    continue
                log.error("Discord a repondu %s : %s", r.status_code, r.text[:200])
            except requests.RequestException as e:
                log.error("Echec envoi Discord (tentative %s/3) : %s", tentative, e)
            time.sleep(3 * tentative)
        return False


# ==============================================================================
#  Etat persistant (statistiques du recap)
# ==============================================================================

class Etat:
    """
    Compteurs survivant aux redemarrages, stockes dans etat.json.
    Sert a alimenter le recap quotidien.
    """

    GABARIT = {
        "demarrages": 0,
        "cycles": 0,
        "votes_reussis": 0,
        "votes_rates": 0,
        "incidents_reseau": 0,
        "sessions_perdues": 0,
        "dernier_vote": None,
        "derniere_erreur": None,
        "dernier_recap": None,      # date ISO du dernier recap envoye
        "depuis": None,             # debut de la periode couverte par le recap
    }

    def __init__(self, chemin):
        self.chemin = Path(chemin)
        self.donnees = dict(self.GABARIT)
        if self.chemin.exists():
            try:
                self.donnees.update(json.loads(self.chemin.read_text(encoding="utf-8")))
            except (json.JSONDecodeError, OSError) as e:
                log.warning("etat.json illisible (%s), on repart de zero.", e)

    def sauver(self):
        try:
            self.chemin.write_text(
                json.dumps(self.donnees, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
        except OSError as e:
            log.warning("Impossible d'ecrire etat.json : %s", e)

    def incrementer(self, cle, valeur=1):
        self.donnees[cle] = self.donnees.get(cle, 0) + valeur
        self.sauver()

    def definir(self, cle, valeur):
        self.donnees[cle] = valeur
        self.sauver()

    def remettre_compteurs_a_zero(self):
        """Appele juste apres l'envoi du recap : la periode repart."""
        for cle in ("cycles", "votes_reussis", "votes_rates",
                    "incidents_reseau", "sessions_perdues"):
            self.donnees[cle] = 0
        self.donnees["depuis"] = datetime.now().isoformat(timespec="seconds")
        self.sauver()


# ==============================================================================
#  Cookies
# ==============================================================================

def charger_cookies(chemin):
    """
    Accepte les deux formats courants :
      - export d'extension (Cookie-Editor / EditThisCookie) : liste de cookies
      - storage_state Playwright : {"cookies": [...], "origins": [...]}
    Renvoie (storage_state, liste_cookies).
    """
    chemin = Path(chemin)
    if not chemin.exists():
        raise FileNotFoundError("Fichier de cookies introuvable : {}".format(chemin))

    with open(chemin, encoding="utf-8") as f:
        donnees = json.load(f)

    if isinstance(donnees, dict) and "cookies" in donnees:
        cookies_bruts = donnees["cookies"]
        origins = donnees.get("origins", [])
    elif isinstance(donnees, list):
        cookies_bruts = donnees
        origins = []
    else:
        raise ValueError(
            "Format de cookies non reconnu : attendu une liste de cookies "
            "ou un objet storage_state Playwright."
        )

    cookies = []
    for c in cookies_bruts:
        if not c.get("name") or "value" not in c:
            continue

        # Les extensions ecrivent sameSite en minuscules ou "no_restriction".
        same_site = str(c.get("sameSite", "Lax")).lower()
        same_site = {
            "no_restriction": "None", "none": "None",
            "lax": "Lax", "strict": "Strict", "unspecified": "Lax", "": "Lax",
        }.get(same_site, "Lax")

        cookie = {
            "name": c["name"],
            "value": c["value"],
            "domain": c.get("domain") or ".serveur-prive.net",
            "path": c.get("path", "/"),
            "httpOnly": bool(c.get("httpOnly", False)),
            "secure": bool(c.get("secure", False)),
            "sameSite": same_site,
        }

        # expirationDate (extensions) ou expires (Playwright) ; -1 = session.
        expiration = c.get("expirationDate", c.get("expires"))
        if expiration and float(expiration) > 0:
            cookie["expires"] = float(expiration)

        cookies.append(cookie)

    if not cookies:
        raise ValueError("Aucun cookie exploitable dans le fichier.")

    return {"cookies": cookies, "origins": origins}, cookies


def diagnostiquer_cookies(cookies):
    """Previent si des cookies sont deja expires au chargement."""
    maintenant = time.time()
    expires = [c["name"] for c in cookies if c.get("expires", 0) and c["expires"] < maintenant]
    if expires:
        log.warning("Cookies deja expires : %s", ", ".join(expires[:5]))
    proches = [
        c["name"] for c in cookies
        if c.get("expires", 0) and maintenant < c["expires"] < maintenant + 7 * 86400
    ]
    if proches:
        log.info("Cookies expirant sous 7 jours : %s", ", ".join(proches[:5]))
    return len(expires)


# ==============================================================================
#  Analyse de la page
# ==============================================================================

def extraire_secondes(texte):
    """
    Convertit un compte a rebours en secondes.
    Gere "01 heures 19 minutes et 27 secondes", "1h30", "45 min", "01:19:27",
    et "13 jours 14 heures ..." (le compteur de reset des classements).
    Renvoie None si aucune duree n'est trouvee.

    Les jours DOIVENT etre comptes : sans ca, "13 jours 14 heures" serait lu
    comme 14 heures, et le bot se croirait en cooldown pour une duree absurde.
    """
    if not texte:
        return None

    texte = texte.lower()

    jours = heures = minutes = secondes = 0
    trouve = False

    for motif, poids in (
        (r"(\d+)\s*(?:jours?|j\b)", "j"),
        (r"(\d+)\s*(?:heures?|hrs?|h\b)", "h"),
        (r"(\d+)\s*(?:minutes?|mins?|m\b)", "m"),
        (r"(\d+)\s*(?:secondes?|secs?|s\b)", "s"),
    ):
        m = re.search(motif, texte)
        if m:
            trouve = True
            valeur = int(m.group(1))
            if poids == "j":
                jours = valeur
            elif poids == "h":
                heures = valeur
            elif poids == "m":
                minutes = valeur
            else:
                secondes = valeur

    if not trouve:
        # Format horloge 01:19:27 ou 19:27
        horloge = re.search(r"\b(\d{1,2}):(\d{2})(?::(\d{2}))?\b", texte)
        if horloge:
            trouve = True
            if horloge.group(3):
                heures = int(horloge.group(1))
                minutes = int(horloge.group(2))
                secondes = int(horloge.group(3))
            else:
                minutes = int(horloge.group(1))
                secondes = int(horloge.group(2))

    if not trouve:
        return None

    return jours * 86400 + heures * 3600 + minutes * 60 + secondes


def page_est_un_defi_cloudflare(page, statut_http):
    """Vrai si on est sur une page de challenge Cloudflare et non sur le site."""
    if statut_http in (403, 429, 503):
        return True
    try:
        titre = (page.title() or "").lower()
    except PlaywrightError:
        return False
    if any(m in titre for m in MARQUEURS_CLOUDFLARE):
        return True
    # Le formulaire de challenge n'existe que sur la page de defi.
    try:
        return page.locator("#challenge-form, #cf-challenge-running").count() > 0
    except PlaywrightError:
        return False


# Codes signalant que le site (ou son origine derriere Cloudflare) ne repond
# pas. Les 52x sont propres a Cloudflare : l'origine est injoignable, en
# timeout ou en erreur SSL. Vu en production le 01/09/2026 avec un HTTP 522 --
# serveur-prive.net etait down, ce qui n'a rien a voir avec notre session.
CODES_SITE_INDISPONIBLE = (500, 502, 503, 504, 520, 521, 522, 523, 524, 525, 526, 527)


def raison_acces_impossible(page, statut_http):
    """
    Dit si la page recue est inexploitable, et pourquoi.

    Renvoie None si on est bien sur le site, sinon un dict decrivant l'incident.

    Regle d'or, apprise a nos depens trois fois : on ne conclut JAMAIS rien --
    surtout pas "session expiree" -- a partir d'une page qui n'est pas le site.
    Toute page inexploitable est un incident transitoire dont on se remet en
    reessayant, jamais un motif d'arret.
    """
    if statut_http in CODES_SITE_INDISPONIBLE:
        return {
            "cle": "site_indisponible",
            "titre": "Le site ne repond pas",
            "detail": ("serveur-prive.net est injoignable (HTTP {}). "
                       "Ca vient du site, pas du bot ni de ta session.".format(statut_http)),
            "conseil": "Rien a faire : le bot reessaie tout seul.",
        }

    if page_est_un_defi_cloudflare(page, statut_http):
        return {
            "cle": "cloudflare",
            "titre": "Cloudflare demande une verification",
            "detail": "L'IP de la VM est challengee par Cloudflare (HTTP {}).".format(statut_http),
            "conseil": ("Rien a faire dans l'immediat. Si ca dure des heures, "
                        "redemarre la box pour changer d'IP publique."),
        }

    if not page_est_le_site(page):
        return {
            "cle": "page_inconnue",
            "titre": "Page inattendue",
            "detail": ("La reponse (HTTP {}) ne ressemble pas a une page du site : "
                       "ni formulaire de vote, ni navigation.".format(statut_http)),
            "conseil": "Le bot reessaie. Si ca persiste, lance un --inspect.",
        }

    return None


# Racines des principaux bandeaux de consentement (CMP). serveur-prive.net
# utilise Google Funding Choices : .fc-consent-root.
SELECTEURS_BANDEAU_CONSENTEMENT = (
    ".fc-consent-root",       # Google Funding Choices
    "#didomi-host",
    ".qc-cmp2-container",
    "#onetrust-consent-sdk",
    "#axeptio_overlay",
)


def neutraliser_bandeau_consentement(page):
    """
    Empeche le bandeau de consentement d'intercepter les clics.

    Le bot ne REPOND PAS au bandeau : il ne l'accepte pas, ne le refuse pas,
    il l'ecarte du chemin. Repondre reviendrait a donner un consentement
    publicitaire au nom de Nykaro, a chaque visite -- et le dialogue de
    serveur-prive.net ne propose de toute facon que "Tout accepter", jamais
    "Tout refuser".

    Consequence assumee : aucun cookie de consentement n'est pose, le bandeau
    reapparait a chaque visite, et le bot l'ignore a chaque fois. Ne rien
    repondre, c'est ne rien accorder -- l'option la plus respectueuse ici.

    Si Nykaro veut trancher lui-meme, il repond au bandeau dans son navigateur
    puis reexporte ses cookies : son choix sera alors porte par la session.
    """
    try:
        retires = page.evaluate(
            """(selecteurs) => {
                let n = 0;
                for (const s of selecteurs) {
                    for (const el of document.querySelectorAll(s)) { el.remove(); n += 1; }
                }
                // Les CMP verrouillent souvent le defilement : on le rend.
                document.documentElement.style.overflow = '';
                if (document.body) document.body.style.overflow = '';
                return n;
            }""",
            list(SELECTEURS_BANDEAU_CONSENTEMENT),
        )
    except (PlaywrightError, PlaywrightTimeout) as e:
        log.debug("Neutralisation du bandeau impossible : %s", e)
        return 0

    if retires:
        log.info("Bandeau de consentement ecarte (%s element(s)), sans y repondre.",
                 retires)
    return retires


def page_est_le_site(page):
    """
    Vrai si on regarde bien une page de serveur-prive.net, et non un ecran
    intermediaire (defi Cloudflare, page d'erreur, timeout).

    Sans ce garde-fou, une page de defi Cloudflare — qui ne contient aucun
    contenu du site, donc aucun lien "Se connecter" — etait interpretee comme
    "utilisateur connecte". Une absence de preuve n'est pas une preuve.
    """
    try:
        return page.locator("#voteForm, .bloc-vote, header nav, footer").count() > 0
    except PlaywrightError:
        return False


def est_connecte(page, config):
    """
    Session valide = le lien "Se connecter" a disparu d'une page du site.

    L'ordre compte :
      1. un temoin positif (lien de deconnexion / espace compte) suffit ;
      2. sinon on exige d'abord d'etre reellement sur le site, avant de
         conclure quoi que ce soit a partir d'une absence.
    """
    try:
        if page.locator(config["selecteur_temoin_connecte"]).count() > 0:
            return True
    except PlaywrightError:
        pass

    if not page_est_le_site(page):
        return False

    try:
        deconnecte = page.locator(config["selecteur_temoin_deconnecte"]).count() > 0
    except PlaywrightError:
        deconnecte = False

    return not deconnecte


# Le vote se rouvre toutes les 1h30 (data-vote-interval-ms="5400000").
# Toute duree au-dela de 2 h ne peut donc PAS etre un cooldown de vote :
# c'est forcement un autre compteur de la page (reset des classements...).
COOLDOWN_MAX_PLAUSIBLE = 2 * 3600


def lire_compte_a_rebours(page, config):
    """
    Cherche le message "Vous avez deja vote... revenez dans XX heures...".
    Renvoie (secondes_restantes, texte_source) ou (None, None).

    Deux pieges, tous deux rencontres en production :

    1. Le site eclate le message sur trois elements distincts. L'innerText
       du bloc ressemble a :
           "Vous avez deja vote pour ce serveur, revenez dans\n\n
            00 heures 51 minutes et 02 secondes\n\npour voter a nouveau."
       Une recherche ligne par ligne tombe donc sur une phrase sans chiffres.

    2. La page affiche AILLEURS un "Prochain reset des classements & votes
       dans 13 jours 14 heures...". Elargir la recherche a toute la page fait
       lire ce compteur-la et endort le bot pendant des heures alors que le
       vote est ouvert. On reste donc strictement dans le bloc de vote, et on
       exige la formulation exacte du cooldown.
    """
    try:
        zone = page.locator(config["selecteur_compte_a_rebours"]).first
        if zone.count() == 0:
            return None, None
        texte = zone.inner_text(timeout=5000)
    except (PlaywrightError, PlaywrightTimeout):
        return None, None

    # On borne la recherche entre les deux phrases encadrant le compteur.
    borne = re.search(r"revenez dans(.{0,160}?)pour voter", texte, re.I | re.S)
    if not borne:
        return None, None

    fragment = " ".join(borne.group(1).split())
    secondes = extraire_secondes(fragment)
    if not secondes:
        return None, None

    # Garde-fou : un cooldown de vote ne depasse jamais 1h30.
    if secondes > COOLDOWN_MAX_PLAUSIBLE:
        log.warning(
            "Duree aberrante lue dans le bloc de vote (%s pour \"%s\") : "
            "ce n'est pas un cooldown de vote, on l'ignore.",
            formater_duree(secondes), fragment,
        )
        return None, None

    return secondes, fragment


def vote_disponible(page, config):
    """Le formulaire de vote est present, deverrouille, et son bouton actif."""
    try:
        formulaire = page.locator(config["selecteur_formulaire_vote"]).first
        if formulaire.count() == 0:
            return False

        # Le site pose lui-meme ce drapeau pendant le cooldown : c'est le
        # signal le plus fiable, plus que le texte affiche.
        verrou = formulaire.get_attribute("data-vote-cooldown-locked") or ""
        if verrou.lower() == "true":
            return False

        bouton = page.locator(config["selecteur_bouton_vote"]).first
        return bouton.count() > 0 and bouton.is_enabled(timeout=5000)
    except (PlaywrightError, PlaywrightTimeout):
        return False


def voter(page, config):
    """
    Clique sur "Je vote maintenant" et attend la confirmation du site.

    Le formulaire part en AJAX (data-ajax="true") : on considere le vote
    enregistre quand le site repasse le formulaire en cooldown.
    Renvoie (succes, message).
    """
    # Le bandeau de consentement peut avoir ete re-injecte depuis le chargement :
    # on l'ecarte juste avant de cliquer.
    neutraliser_bandeau_consentement(page)

    try:
        bouton = page.locator(config["selecteur_bouton_vote"]).first
        bouton.scroll_into_view_if_needed(timeout=5000)
        bouton.click(timeout=10000)
        log.info("Clic effectue sur le bouton de vote.")
    except (PlaywrightError, PlaywrightTimeout) as e:
        # Un overlay a intercepte le clic : on le retire et on retente une fois
        # avant de declarer l'echec.
        if "intercepts pointer events" in str(e):
            log.warning("Un overlay a intercepte le clic, seconde tentative.")
            neutraliser_bandeau_consentement(page)
            try:
                page.locator(config["selecteur_bouton_vote"]).first.click(timeout=10000)
                log.info("Clic effectue sur le bouton de vote (2e tentative).")
            except (PlaywrightError, PlaywrightTimeout) as e2:
                return False, "clic impossible malgre le retrait de l'overlay : {}".format(e2)
        else:
            return False, "clic impossible : {}".format(e)

    message = ""
    date_limite = time.time() + 30
    while time.time() < date_limite:
        page.wait_for_timeout(1000)

        try:
            zone = page.locator(".ajax-msg").first
            if zone.count() > 0:
                texte = zone.inner_text(timeout=2000).strip()
                if texte:
                    message = " ".join(texte.split())
        except (PlaywrightError, PlaywrightTimeout):
            pass

        try:
            formulaire = page.locator(config["selecteur_formulaire_vote"]).first
            verrou = (formulaire.get_attribute("data-vote-cooldown-locked") or "").lower()
        except PlaywrightError:
            verrou = ""

        if verrou == "true":
            return True, message or "vote enregistre"

        if message and re.search(r"erreur|error|invalide|echou|captcha", message, re.I):
            return False, message

    return False, message or "aucune confirmation du site apres 30 s"


# ==============================================================================
#  Navigateur
# ==============================================================================

SCRIPT_FURTIF = (
    "Object.defineProperty(navigator, 'webdriver', {get: () => undefined});"
    "Object.defineProperty(navigator, 'languages', {get: () => ['fr-FR', 'fr']});"
)


def ouvrir_navigateur(playwright, config, storage_state):
    navigateur = playwright.chromium.launch(
        headless=config["headless"],
        executable_path=config["chemin_chromium"],
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",   # indispensable : /dev/shm est petit sur la VM
            "--disable-blink-features=AutomationControlled",
            "--disable-gpu",
        ],
    )
    contexte = navigateur.new_context(
        storage_state=storage_state,
        user_agent=config["user_agent"],
        locale="fr-FR",
        timezone_id="Europe/Paris",
        viewport={"width": 1280, "height": 800},
    )
    contexte.add_init_script(SCRIPT_FURTIF)
    return navigateur, contexte


def charger_page(contexte, config):
    """Ouvre la page de vote. Renvoie (page, statut_http)."""
    page = contexte.new_page()
    reponse = page.goto(config["url_cible"], timeout=60000, wait_until="domcontentloaded")
    # Laisse Cloudflare et le JS du site finir leur travail.
    try:
        page.wait_for_load_state("networkidle", timeout=20000)
    except PlaywrightTimeout:
        pass
    # Le bandeau de consentement est injecte apres coup : on l'ecarte des que
    # la page est posee, pour qu'il ne gene aucune interaction.
    neutraliser_bandeau_consentement(page)
    return page, (reponse.status if reponse else 0)


def dormir(secondes, tache_periodique=None):
    """
    Sommeil interruptible : reagit a systemctl stop sans attendre la fin.

    tache_periodique est appelee environ chaque minute pendant le sommeil.
    C'est ce qui permet au recap quotidien de partir a l'heure meme quand
    le bot dort 1h30 d'affilee.
    """
    fin = time.time() + secondes
    prochain_controle = time.time() + 60

    while time.time() < fin and not _arret_demande:
        time.sleep(min(5, max(0, fin - time.time())))
        if tache_periodique and time.time() >= prochain_controle:
            prochain_controle = time.time() + 60
            try:
                tache_periodique()
            except Exception as e:  # une tache annexe ne doit jamais tuer le bot
                log.error("Tache periodique en echec : %s", e)


def formater_duree(secondes):
    return str(timedelta(seconds=int(secondes)))


def formater_heure(horodatage_iso):
    """Affiche un horodatage ISO en JJ/MM a HHhMM, ou '-' si absent."""
    if not horodatage_iso:
        return "-"
    try:
        return datetime.fromisoformat(horodatage_iso).strftime("%d/%m a %Hh%M")
    except (ValueError, TypeError):
        return str(horodatage_iso)


# ==============================================================================
#  Recap quotidien
# ==============================================================================

def recap_est_du(config, etat):
    """Vrai si l'heure du recap est passee et qu'il n'a pas encore ete envoye."""
    if not config.get("recap_quotidien_actif", True):
        return False

    try:
        heure, minute = (int(x) for x in str(config["recap_quotidien_heure"]).split(":"))
    except (ValueError, KeyError):
        log.warning("recap_quotidien_heure invalide, recap desactive.")
        return False

    maintenant = datetime.now()
    echeance = maintenant.replace(hour=heure, minute=minute, second=0, microsecond=0)
    if maintenant < echeance:
        return False

    # Un seul recap par jour.
    return etat.donnees.get("dernier_recap") != maintenant.date().isoformat()


def envoyer_recap(config, notif, etat, prochain_vote=None):
    """Envoie le bilan de la periode ecoulee, puis remet les compteurs a zero."""
    d = etat.donnees
    reussis = d.get("votes_reussis", 0)
    rates = d.get("votes_rates", 0)
    total = reussis + rates

    if rates == 0 and reussis > 0:
        niveau, verdict = "succes", "Rien a signaler."
    elif rates > 0 and reussis > 0:
        niveau, verdict = "alerte", "{} vote(s) rate(s) sur {}.".format(rates, total)
    elif rates > 0:
        niveau, verdict = "erreur", "Aucun vote n'est passe."
    else:
        niveau, verdict = "recap", "Aucun vote sur la periode."

    champs = [
        ("Votes reussis", "**{}**".format(reussis), True),
        ("Votes rates", "**{}**".format(rates), True),
        ("Cycles effectues", d.get("cycles", 0), True),
        ("Incidents reseau", d.get("incidents_reseau", 0), True),
        ("Sessions perdues", d.get("sessions_perdues", 0), True),
        ("Redemarrages du bot", d.get("demarrages", 0), True),
        ("Dernier vote", formater_heure(d.get("dernier_vote")), True),
        ("Prochain vote", prochain_vote or "-", True),
        ("Periode couverte", "depuis le {}".format(formater_heure(d.get("depuis"))), False),
    ]
    if d.get("derniere_erreur"):
        champs.append(("Derniere erreur", "`{}`".format(str(d["derniere_erreur"])[:300]), False))

    notif.envoyer(
        "Recap quotidien - {}".format(datetime.now().strftime("%d/%m/%Y")),
        verdict,
        niveau=niveau if niveau != "succes" else "recap",
        champs=champs,
        canal="recap",
    )

    etat.definir("dernier_recap", datetime.now().date().isoformat())
    etat.remettre_compteurs_a_zero()
    log.info("Recap quotidien envoye (%s reussis, %s rates).", reussis, rates)


# ==============================================================================
#  Boucle principale
# ==============================================================================

def surveiller(config, notif, etat, storage_state, une_seule_fois=False):
    erreurs_consecutives = 0
    echecs_acces = 0
    dernier_rappel = 0.0
    prochain_vote_texte = "-"

    def journal_cycle(titre, niveau, champs):
        """Flux detaille : un embed par cycle, sur le canal JOURNAL."""
        if config.get("discord_verbeux", True):
            notif.envoyer(titre, niveau=niveau, champs=champs, canal="journal")

    def controler_recap():
        """Appele entre les cycles ET pendant les longues veilles."""
        if recap_est_du(config, etat):
            envoyer_recap(config, notif, etat, prochain_vote_texte)

    with sync_playwright() as playwright:
        navigateur, contexte = ouvrir_navigateur(playwright, config, storage_state)
        log.info("Chromium lance (%s, headless=%s).",
                 config["chemin_chromium"], config["headless"])

        try:
            while not _arret_demande:
                page = None
                debut_cycle = time.time()
                try:
                    controler_recap()
                    etat.incrementer("cycles")

                    log.info("Navigation vers %s", config["url_cible"])
                    page, statut = charger_page(contexte, config)
                    log.info("Page chargee (HTTP %s).", statut)

                    # --- Page inexploitable (site down, Cloudflare, autre) ----
                    # Un seul traitement pour tous les cas ou la reponse n'est
                    # pas une page du site. On reessaie avec un delai qui double,
                    # on alerte une fois, et on N'ABANDONNE JAMAIS : les trois
                    # incidents rencontres en production (403 Cloudflare, 522 site
                    # down, page vide) se sont tous resorbes seuls.
                    incident = raison_acces_impossible(page, statut)
                    if incident:
                        echecs_acces += 1
                        etat.definir("derniere_erreur",
                                     "{} (HTTP {})".format(incident["titre"], statut))

                        attente = min(
                            config["pause_cloudflare_max_secondes"],
                            config["pause_cloudflare_secondes"] * (2 ** (echecs_acces - 1)),
                        )
                        seuil = config["max_defis_cloudflare"]

                        log.warning(
                            "%s (HTTP %s), tentative %s%s. Nouvel essai dans %s.",
                            incident["titre"], statut, echecs_acces,
                            "" if echecs_acces > seuil else "/{}".format(seuil),
                            formater_duree(attente),
                        )

                        # Alerte a la 1re occurrence, puis une seule fois au seuil.
                        # Entre les deux, silence : le telephone ne sonne pas a
                        # chaque reessai.
                        if echecs_acces == 1:
                            notif.envoyer(
                                incident["titre"],
                                incident["detail"] + "\n\nLe bot reessaie tout seul.",
                                niveau="alerte", url=config["url_cible"],
                                champs=[
                                    ("Code HTTP", statut, True),
                                    ("Nouvel essai", "dans {}".format(
                                        formater_duree(attente)), True),
                                ],
                            )
                        elif echecs_acces == seuil:
                            notif.envoyer(
                                "{} - ca dure".format(incident["titre"]),
                                "{}\n\nToujours bloque apres {} tentatives. "
                                "**Le bot continue de reessayer** toutes les {} et "
                                "te previendra des que ca repart.\n\n{}".format(
                                    incident["detail"], echecs_acces,
                                    formater_duree(config["pause_cloudflare_max_secondes"]),
                                    incident["conseil"]),
                                niveau="erreur", url=config["url_cible"], mentionner=True,
                                champs=[("Code HTTP", statut, True)],
                            )
                            if config.get("abandon_apres_cloudflare", False):
                                log.error("abandon_apres_cloudflare actif : pause complete.")
                                return "cloudflare"

                        journal_cycle("Cycle - {}".format(incident["titre"]), "alerte", [
                            ("HTTP", statut, True),
                            ("Tentative", "{}/{}".format(echecs_acces, seuil), True),
                            ("Nouvel essai", "dans {}".format(formater_duree(attente)), True),
                            ("Detail", incident["detail"], False),
                        ])

                        page.close()
                        page = None
                        if une_seule_fois:
                            return incident["cle"]
                        dormir(attente, controler_recap)
                        continue

                    # La page du site repond de nouveau. Si on sortait d'un
                    # episode signale, on previent que c'est rentre dans l'ordre :
                    # sans ca, l'alerte precedente reste sans suite.
                    if echecs_acces >= config["max_defis_cloudflare"]:
                        notif.envoyer(
                            "Retour a la normale",
                            "La page de vote est de nouveau accessible. "
                            "Le bot reprend son rythme normal.",
                            niveau="succes", url=config["url_cible"],
                            champs=[("Tentatives avant reprise", echecs_acces, True)],
                        )
                        log.info("Sortie de l'incident d'acces apres %s tentatives.",
                                 echecs_acces)
                    echecs_acces = 0

                    # --- Cas B : session expiree ------------------------------
                    if not est_connecte(page, config):
                        etat.incrementer("sessions_perdues")
                        etat.definir("derniere_erreur", "Session expiree")
                        notif.envoyer(
                            "Session expiree",
                            "Le bot n'est plus connecte au site (le temoin de session "
                            "a disparu).\n"
                            "Aucune action n'a ete tentee, par securite.\n\n"
                            "**A faire :** reexporte tes cookies depuis le navigateur, "
                            "remplace `cookies.json` sur le serveur puis relance :\n"
                            "`sudo systemctl restart bot-vote`",
                            niveau="erreur", url=config["url_cible"], mentionner=True,
                        )
                        log.error("Session expiree : mise en pause complete (Cas B).")
                        return "deconnecte"

                    log.info("Session valide (connecte).")
                    erreurs_consecutives = 0

                    # --- Cas A' : le vote est ouvert --------------------------
                    # On interroge d'abord le drapeau data-vote-cooldown-locked
                    # pose par le site : il fait autorite. Lire le texte en
                    # premier a deja fait rater un vote (compteur de reset des
                    # classements confondu avec le cooldown).
                    if vote_disponible(page, config):
                        log.info("Le vote est ouvert.")

                        if config.get("vote_automatique", True):
                            succes, message = voter(page, config)

                            if succes:
                                log.info("Vote enregistre. Reponse du site : %s", message)
                                etat.incrementer("votes_reussis")
                                etat.definir("dernier_vote",
                                             datetime.now().isoformat(timespec="seconds"))

                                # On relit le compteur qui vient d'apparaitre.
                                restant, texte = lire_compte_a_rebours(page, config)
                                attente = (restant or 5400) + config["marge_securite_secondes"]
                                reveil = datetime.now() + timedelta(seconds=attente)
                                prochain_vote_texte = reveil.strftime("%d/%m a %Hh%M")
                                log.info("Prochain vote dans %s.", formater_duree(attente))

                                notif.envoyer(
                                    "Vote enregistre",
                                    "Le bot vient de voter pour "
                                    "**Alteria - Osatopia 2 modifie**.",
                                    niveau="succes", url=config["url_cible"],
                                    champs=[
                                        ("Reponse du site", message or "-", False),
                                        ("Prochain vote", "{} (dans {})".format(
                                            prochain_vote_texte, formater_duree(attente)), False),
                                        ("Total sur la periode",
                                         "{} vote(s) reussi(s)".format(
                                             etat.donnees.get("votes_reussis", 0)), True),
                                    ],
                                )

                                page.close()
                                page = None
                                if une_seule_fois:
                                    return "vote"
                                dormir(attente, controler_recap)
                                continue

                            # "Vous avez deja vote" n'est pas un echec : la page
                            # etait juste en avance sur le drapeau de cooldown
                            # (typiquement au redemarrage, juste apres un vote).
                            # Le site nous donne la duree exacte, on s'en sert.
                            if re.search(r"d[ée]j[àa]\s+vot[ée]", message, re.I):
                                restant = extraire_secondes(message)
                                attente = (restant or 5400) + config["marge_securite_secondes"]
                                reveil = datetime.now() + timedelta(seconds=attente)
                                prochain_vote_texte = reveil.strftime("%d/%m a %Hh%M")

                                log.info("Le site indique un vote deja enregistre. "
                                         "Pas un echec : veille de %s.",
                                         formater_duree(attente))
                                journal_cycle("Cycle - vote deja enregistre", "neutre", [
                                    ("Reponse du site", message, False),
                                    ("Reprise prevue", "{} (dans {})".format(
                                        prochain_vote_texte, formater_duree(attente)), False),
                                ])

                                page.close()
                                page = None
                                if une_seule_fois:
                                    return "cooldown"
                                dormir(attente, controler_recap)
                                continue

                            log.error("Le vote automatique a echoue : %s", message)
                            etat.incrementer("votes_rates")
                            etat.definir("derniere_erreur", "Vote echoue : {}".format(message)[:300])
                            notif.envoyer(
                                "Le vote automatique a echoue",
                                "Le bot n'a pas pu voter. Tu peux voter manuellement "
                                "en attendant.",
                                niveau="alerte", url=config["url_cible"], mentionner=True,
                                champs=[
                                    ("Detail", "`{}`".format(message or "-"), False),
                                    ("Nouvelle tentative", "dans {}".format(formater_duree(
                                        config["intervalle_verification_secondes"])), True),
                                    ("Votes rates sur la periode",
                                     etat.donnees.get("votes_rates", 0), True),
                                ],
                            )
                            page.close()
                            page = None
                            if une_seule_fois:
                                return "echec_vote"
                            dormir(config["intervalle_verification_secondes"], controler_recap)
                            continue

                        # Mode notification seule (vote_automatique = false).
                        maintenant = time.time()
                        if maintenant - dernier_rappel >= config["intervalle_rappel_secondes"]:
                            notif.envoyer(
                                "Le vote est disponible !",
                                "Tu peux voter pour **Alteria - Osatopia 2 modifie**.",
                                niveau="succes", url=config["url_cible"], mentionner=True,
                            )
                            dernier_rappel = maintenant
                        else:
                            log.info("Vote toujours disponible (rappel deja envoye recemment).")

                        page.close()
                        page = None
                        if une_seule_fois:
                            return "disponible"
                        dormir(config["intervalle_verification_secondes"], controler_recap)
                        continue

                    # --- Cas A : cooldown en cours ----------------------------
                    restant, texte = lire_compte_a_rebours(page, config)
                    if restant:
                        attente = restant + config["marge_securite_secondes"]
                        reveil = datetime.now() + timedelta(seconds=attente)
                        prochain_vote_texte = reveil.strftime("%d/%m a %Hh%M")

                        log.info("Compte a rebours detecte : \"%s\"", texte)
                        log.info("Vote indisponible. Veille de %s (marge incluse).",
                                 formater_duree(attente))

                        journal_cycle("Cycle - vote en cooldown", "neutre", [
                            ("Session", "valide", True),
                            ("HTTP", statut, True),
                            ("Duree du cycle", "{:.1f} s".format(time.time() - debut_cycle), True),
                            ("Compte a rebours", texte, False),
                            ("Reprise prevue", "{} (dans {})".format(
                                prochain_vote_texte, formater_duree(attente)), False),
                        ])

                        page.close()
                        page = None
                        if une_seule_fois:
                            return "cooldown"
                        dormir(attente, controler_recap)
                        continue

                    # --- Cas indetermine --------------------------------------
                    # Le formulaire est verrouille mais aucun compteur lisible.
                    # On revient vite plutot que de dormir longtemps a l'aveugle.
                    log.warning(
                        "Formulaire verrouille sans compte a rebours exploitable. "
                        "Nouvelle verification dans %s s.",
                        config["intervalle_verification_secondes"],
                    )
                    journal_cycle("Cycle - etat indetermine", "alerte", [
                        ("Session", "valide", True),
                        ("HTTP", statut, True),
                        ("Constat", "vote verrouille, aucun compte a rebours lisible", False),
                        ("Nouvelle verification", "dans {}".format(formater_duree(
                            config["intervalle_verification_secondes"])), False),
                    ])
                    page.close()
                    page = None
                    if une_seule_fois:
                        return "indetermine"
                    dormir(config["intervalle_verification_secondes"], controler_recap)

                except (PlaywrightError, PlaywrightTimeout) as e:
                    erreurs_consecutives += 1
                    etat.incrementer("incidents_reseau")
                    etat.definir("derniere_erreur", str(e)[:300])
                    log.error("Erreur navigateur (%s/%s) : %s",
                              erreurs_consecutives, config["max_erreurs_avant_alerte"], e)

                    journal_cycle("Cycle - erreur de chargement", "erreur", [
                        ("Echecs consecutifs", "{}/{}".format(
                            erreurs_consecutives, config["max_erreurs_avant_alerte"]), True),
                        ("Nouvelle tentative", "dans {}".format(formater_duree(
                            config["pause_erreur_secondes"])), True),
                        ("Erreur", "`{}`".format(str(e)[:400]), False),
                    ])

                    if erreurs_consecutives >= config["max_erreurs_avant_alerte"]:
                        notif.envoyer(
                            "Erreurs repetees",
                            "Le bot n'arrive plus a charger la page. Il continue d'essayer.",
                            niveau="alerte", mentionner=False,
                            champs=[
                                ("Echecs consecutifs", erreurs_consecutives, True),
                                ("Derniere erreur", "`{}`".format(str(e)[:400]), False),
                            ],
                        )
                        erreurs_consecutives = 0

                    if une_seule_fois:
                        return "erreur"
                    dormir(config["pause_erreur_secondes"], controler_recap)

                finally:
                    if page is not None:
                        try:
                            page.close()
                        except PlaywrightError:
                            pass
        finally:
            try:
                navigateur.close()
            except PlaywrightError:
                pass
            log.info("Navigateur ferme.")

    return "arret"


# ==============================================================================
#  Modes utilitaires
# ==============================================================================

JS_INSPECTION = """() => {
    const propre = e => ({
        tag: e.tagName,
        text: (e.innerText || e.value || '').trim().replace(/\\s+/g, ' ').slice(0, 70),
        id: e.id || null,
        cls: e.className || null,
        href: e.getAttribute ? e.getAttribute('href') : null
    });
    return {
        titre: document.title,
        connexion: [...document.querySelectorAll("a[href*='connexion'], a[href*='deconnexion'], a[href*='mon-compte']")].map(propre).slice(0, 15),
        formulaire_vote: !!document.querySelector('#voteForm'),
        bouton_vote: [...document.querySelectorAll('#voteBtn, button[type=submit]')].map(propre).slice(0, 10),
        captcha: [...document.querySelectorAll("iframe[src*='captcha'], .mtcaptcha")].map(e => e.className || e.src).slice(0, 5),
        cooldown: [...document.querySelectorAll('*')]
            .filter(e => e.children.length === 0 && /vot[eé]|revenez dans|heures|minutes/i.test(e.innerText || ''))
            .map(propre).slice(0, 15)
    };
}"""


def mode_inspection(config, storage_state):
    """Dump des elements cles de la page, session reelle incluse."""
    with sync_playwright() as playwright:
        navigateur, contexte = ouvrir_navigateur(playwright, config, storage_state)
        try:
            page, statut = charger_page(contexte, config)
            print("\n=== HTTP {} ===".format(statut))
            print(json.dumps(page.evaluate(JS_INSPECTION), indent=2, ensure_ascii=False))
            print("\n=== Detection du bot ===")
            print("Cloudflare  : {}".format(page_est_un_defi_cloudflare(page, statut)))
            print("Connecte    : {}".format(est_connecte(page, config)))
            restant, texte = lire_compte_a_rebours(page, config)
            print("Cooldown    : {} s  (\"{}\")".format(restant, texte))
            print("Vote dispo  : {}".format(vote_disponible(page, config)))
        finally:
            navigateur.close()


def mode_verification(config, notif):
    """Controle la config et les cookies sans toucher au site."""
    print("=== Verification de la configuration ===")
    ok = True

    print("URL cible          : {}".format(config["url_cible"]))
    print("Chromium           : {}".format(config["chemin_chromium"]), end="")
    if Path(config["chemin_chromium"]).exists():
        print("  [OK]")
    else:
        print("  [INTROUVABLE]")
        ok = False

    print("Webhook alertes    : ", end="")
    if notif.actif:
        print("configure  [OK]")
    else:
        print("absent ou invalide  [A COMPLETER]")
        ok = False

    for canal, libelle in (("journal", "Webhook journal   "),
                           ("recap", "Webhook recap     ")):
        adresse = notif.webhooks.get(canal, "")
        if not adresse:
            etiquette = "non configure"
        elif adresse == notif.webhooks["alertes"]:
            etiquette = "identique aux alertes (tout arrive au meme endroit)"
        elif canal == "recap" and adresse == notif.webhooks["journal"]:
            etiquette = "identique au journal"
        else:
            etiquette = "salon separe  [OK]"
        print(" {} : {}".format(libelle, etiquette))

    print("Canaux distincts   : {}".format(notif.nb_canaux))
    print("Flux detaille      : {}".format(
        "actif (1 embed par cycle)" if config.get("discord_verbeux", True) else "desactive"))
    print("Recap quotidien    : {}".format(
        "actif a {}".format(config.get("recap_quotidien_heure"))
        if config.get("recap_quotidien_actif", True) else "desactive"))

    print("Ping Discord (ID)  : {}".format(config["discord_user_id"] or "non defini (pas de mention)"))

    print("Cookies            : {}".format(config["fichier_cookies"]), end="")
    try:
        _, cookies = charger_cookies(config["fichier_cookies"])
        print("  [OK - {} cookies]".format(len(cookies)))
        expires = diagnostiquer_cookies(cookies)
        if expires:
            print("  ATTENTION : {} cookie(s) deja expire(s).".format(expires))
            ok = False
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        print("  [ERREUR : {}]".format(e))
        ok = False

    print("\n=> " + ("Tout est pret." if ok else "Configuration incomplete (voir ci-dessus)."))
    return 0 if ok else 1


# ==============================================================================
#  Point d'entree
# ==============================================================================

def main():
    parseur = argparse.ArgumentParser(
        description="Bot de surveillance des votes serveur-prive.net"
    )
    parseur.add_argument("--check", action="store_true", help="verifie la config et les cookies")
    parseur.add_argument("--test-discord", action="store_true", help="envoie une notification de test")
    parseur.add_argument("--once", action="store_true", help="un seul passage puis quitte")
    parseur.add_argument("--inspect", action="store_true", help="dump des selecteurs de la page")
    parseur.add_argument("--recap", action="store_true",
                         help="envoie le recap maintenant, sans attendre l'heure")
    parseur.add_argument("--verbeux", action="store_true", help="logs de debug")
    args = parseur.parse_args()

    configurer_logs(args.verbeux)
    signal.signal(signal.SIGTERM, _demande_arret)
    signal.signal(signal.SIGINT, _demande_arret)

    config = charger_config()
    notif = Notificateur(config)
    etat = Etat(FICHIER_ETAT)

    if args.check:
        return mode_verification(config, notif)

    if args.test_discord:
        # Un message par canal : tu vois immediatement lequel arrive ou.
        essais = (
            ("alertes", "Test - canal ALERTES", "info",
             "C'est ici qu'arrivent les urgences : vote rate, session expiree, "
             "blocage Cloudflare. Ce message doit te mentionner.", True),
            ("journal", "Test - canal JOURNAL", "neutre",
             "C'est ici qu'arrive le flux detaille, un embed par cycle "
             "(~16 par jour). Pas de mention.", False),
            ("recap", "Test - canal RECAP", "recap",
             "C'est ici qu'arrive le bilan quotidien de {}. Pas de mention.".format(
                 config.get("recap_quotidien_heure", "09:00")), False),
        )

        resultats = {}
        for canal, titre, niveau, texte, ping in essais:
            resultats[canal] = notif.envoyer(
                titre, texte, niveau=niveau, url=config["url_cible"],
                mentionner=ping, canal=canal,
            )

        print("Canaux distincts configures : {}".format(notif.nb_canaux))
        for canal in ("alertes", "journal", "recap"):
            print("  {:<8} : {}".format(canal, "OK" if resultats[canal] else "ECHEC"))
        if notif.nb_canaux == 1:
            print("\nNote : un seul webhook configure, les 3 messages arrivent "
                  "dans le meme salon.")
        return 0 if all(resultats.values()) else 1

    if args.recap:
        envoyer_recap(config, notif, etat)
        print("Recap envoye.")
        return 0

    log.info("=" * 60)
    log.info("Demarrage du bot de surveillance des votes")
    log.info("=" * 60)

    etat.incrementer("demarrages")
    if not etat.donnees.get("depuis"):
        etat.definir("depuis", datetime.now().isoformat(timespec="seconds"))

    try:
        storage_state, cookies = charger_cookies(config["fichier_cookies"])
        log.info("%s cookies charges depuis %s", len(cookies), config["fichier_cookies"])
        diagnostiquer_cookies(cookies)
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as e:
        log.error("Cookies inutilisables : %s", e)
        notif.envoyer(
            "Demarrage impossible",
            "Le bot n'a pas pu charger les cookies :\n`{}`".format(e),
            niveau="erreur", mentionner=True,
        )
        return 1

    if args.inspect:
        mode_inspection(config, storage_state)
        return 0

    resultat = surveiller(config, notif, etat, storage_state, une_seule_fois=args.once)
    log.info("Bot termine (etat : %s).", resultat)

    # Session expiree / Cloudflare : on reste en pause au lieu de boucler et
    # de solliciter le site. systemd ne redemarre pas sur ce code de sortie.
    if resultat in ("deconnecte", "cloudflare"):
        log.info("Pause complete. Mets a jour cookies.json puis : sudo systemctl restart bot-vote")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
