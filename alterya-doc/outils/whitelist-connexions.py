#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
whitelist-connexions.py — les comptes whitelistés : qui a joué, quand, à quel niveau.

    python whitelist-connexions.py prod     # lit la VM (ssh root@IP-DU-SERVEUR), lecture seule
    python whitelist-connexions.py local    # lit la réplique locale (docker giny-mysql)

Sortie : alterya-doc/pages/WHITELIST-CONNEXIONS.html (graphiques SVG intégrés, aucune dépendance)

Ce que le serveur enregistre : la date de dernière sélection de chaque personnage
(characters.LastPlayedAt, posé par OneAirLastPlayed depuis le 5 sept. 2026), son expérience,
et la table online_clients (connectés à l'instant). Aucun cumul de temps de jeu n'existe.
"""
import subprocess, sys, html, datetime, os, collections, math

SOURCE = sys.argv[1] if len(sys.argv) > 1 else "local"
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SORTIE = os.path.join(RACINE, "pages", "WHITELIST-CONNEXIONS.html")
MAXNIV = 200
# Le compte qui ajoute à la whitelist s'appelle Squall en base ; à l'affichage, c'est Nykaro.
ALIAS_AJOUTE_PAR = {"squall": "Nykaro"}

SQL_WL = (
    "SELECT u.Username, u.AddedBy, IFNULL(a.Id,0), IFNULL(a.Banned,0),"
    " IFNULL(c.Name,0), IFNULL(c.Experience,0), IFNULL(c.LastPlayedAt,0),"
    " IFNULL((SELECT MAX(e.Level) FROM giny_world.experiences e WHERE e.ExperienceCharacter <= c.Experience),0), u.Equipe"
    " FROM (SELECT w.Username, w.AddedBy, 0 AS Equipe FROM giny_auth.beta_whitelist w"
    "       UNION SELECT s.Username, s.Username, 1 FROM giny_auth.accounts s WHERE s.Role >= 5"
    "         AND LOWER(s.Username) NOT IN (SELECT LOWER(Username) FROM giny_auth.beta_whitelist)) u"
    " LEFT JOIN giny_auth.accounts a ON LOWER(a.Username) = LOWER(u.Username)"
    " LEFT JOIN giny_world.characters c ON c.AccountId = a.Id"
    " ORDER BY u.Username"
)
SQL_SESSIONS = (
    "SELECT AccountId, SUM(Seconds), COUNT(*), MAX(StartedAt), MIN(StartedAt)"
    " FROM giny_world.oneair_sessions GROUP BY AccountId"
)
SQL_SESSIONS_JOUR = (
    "SELECT DATE(FROM_UNIXTIME(StartedAt)), SUM(Seconds) FROM giny_world.oneair_sessions GROUP BY 1 ORDER BY 1"
)
SQL_ONLINE = "SELECT AccountId, Name FROM giny_world.online_clients"

# Compte de jeu -> membre Discord (id), relevé dans le salon pseudos-bêta (1542937986000355419)
# le 28-29 août et le 2 sept. 2026, complété par le nom quand il est identique.
DISCORD = {
    "rngesus": ("mcnito-Marlon", "488768877812252702"), "obscu": ("Squall", "235296668252241921"),
    "sanyu": ("Sanyu", ""), "genpashi": ("VidaLoca", "229644056773263362"),
    "guiggui40": ("Enuton / .laguigzz ?", ""), "zeek": ("zeekerzi", "380408907664719874"),
    "apark": ("Apark", "217606928254107658"), "rhecks": ("Rhecks", "154984700169945088"),
    "dongoro": ("Don Goro", "1251623191235792926"), "alexapin": ("alexapin", "242032357400379395"),
    "liink54": ("Galandriel", "230007769695125505"), "dr0pe": ("DrOpe", "628364810412883969"),
    "babos": ("stimilord", "361560240044507137"), "adelovich": ("Adelovich", "164047432391458816"),
    "gnifts": ("Gnifts", ""), "loxi": ("Lox", "663066816930775041"),
    "saphir47x": ("SSlsaphir47x", "1465776002117537842"), "gueks1": ("Gueks", "1116765953015959625"),
    "nykaro": ("Nykaro", "237049661695852548"), "gestral": ("Gestral", ""),
}
FICHES_BOARD = "C:/MCP/board-beta/fiches.json"


def rapports_par_discord():
    """Nombre de rapports de bug (posts du forum retours-bêta) par id Discord et par nom d'auteur."""
    import json
    try:
        d = json.load(open(FICHES_BOARD, encoding="utf-8"))
    except Exception:
        return {}, {}
    par_id, par_nom = collections.Counter(), collections.Counter()
    for v in d.values():
        if v.get("auteurId"):
            par_id[v["auteurId"]] += 1
        par_nom[(v.get("auteur") or "").lower()] += 1
    return par_id, par_nom

# Activité réelle : altérés capturés (le cœur du jeu à Osatopia) et donjons entamés, par compte.
SQL_ACTIVITE = (
    "SELECT ch.AccountId, COUNT(DISTINCT ca.Id), COUNT(DISTINCT dp.CharacterId, dp.DungeonId)"
    " FROM giny_world.characters ch"
    " LEFT JOIN giny_world.characters_alteres ca ON ca.CharacterId = ch.Id"
    " LEFT JOIN giny_world.dungeon_progress dp ON dp.CharacterId = ch.Id"
    " GROUP BY ch.AccountId"
)


def mysql(sql):
    inner = "mysql -uroot -p\"$MYSQL_ROOT_PASSWORD\" -N -B -e " + '"' + sql + '"'
    if SOURCE == "prod":
        cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "root@IP-DU-SERVEUR",
               "cd /opt/oneair && docker exec giny-mysql sh -c '" + inner + "'"]
    else:
        cmd = ["docker", "exec", "giny-mysql", "sh", "-c", inner]
    out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if out.returncode != 0:
        sys.exit("Erreur MySQL (" + SOURCE + ") : " + out.stderr.strip()[:400])
    return [l.split("\t") for l in out.stdout.splitlines() if l and not l.startswith("mysql:")]


def date(ts):
    return datetime.datetime.fromtimestamp(int(ts)).strftime("%d/%m/%Y %H:%M") if int(ts) > 0 else ""


# ---------------------------------------------------------------- données, par COMPTE
comptes = collections.OrderedDict()
for r in mysql(SQL_WL):
    user, addedby, aid, banned, cname, xp, last, lvl, equipe = (r + [""] * 9)[:9]
    addedby = ALIAS_AJOUTE_PAR.get(addedby.lower(), addedby)
    c = comptes.setdefault(user, {"ajoute_par": addedby, "compte": aid, "banni": banned, "persos": 0,
                                  "xp": 0, "niv": 0, "derniere": 0, "noms": [], "equipe": equipe == "1",
                                  "sec": 0, "sessions": 0, "derniere_session": 0, "premiere_session": 0,
                                  "alteres": 0, "donjons": 0, "discord": "", "rapports": 0})
    if cname and cname != "0":
        c["persos"] += 1
        c["xp"] += int(xp or 0)
        c["niv"] = max(c["niv"], min(MAXNIV, int(lvl or 0)))
        c["derniere"] = max(c["derniere"], int(last or 0))
        c["noms"].append((cname.strip("[]"), min(MAXNIV, int(lvl or 0))))

en_ligne = {r[0] for r in mysql(SQL_ONLINE)}
maintenant = datetime.datetime.now()


def mysql_optionnel(sql):
    try:
        return mysql(sql)
    except SystemExit:
        return None


for r in mysql_optionnel(SQL_ACTIVITE) or []:
    for c in comptes.values():
        if c["compte"] == r[0]:
            c["alteres"] = int(r[1] or 0); c["donjons"] = int(r[2] or 0)

RAPPORTS_ID, RAPPORTS_NOM = rapports_par_discord()
for user, c in comptes.items():
    nom, did = DISCORD.get(user.lower(), ("", ""))
    c["discord"] = nom
    if did:
        c["rapports"] = RAPPORTS_ID.get(did, 0)
    elif nom:
        c["rapports"] = RAPPORTS_NOM.get(nom.lower(), 0)

sessions = mysql_optionnel(SQL_SESSIONS)
sessions_jour = mysql_optionnel(SQL_SESSIONS_JOUR) or []
COMPTEUR_ACTIF = sessions is not None
par_compte = {r[0]: r for r in (sessions or [])}
for c in comptes.values():
    r = par_compte.get(c["compte"])
    if r:
        c["sec"] = int(float(r[1] or 0)); c["sessions"] = int(r[2] or 0)
        c["derniere_session"] = int(r[3] or 0); c["premiere_session"] = int(r[4] or 0)
        c["derniere"] = max(c["derniere"], c["derniere_session"])


def duree(sec):
    sec = int(sec)
    if sec <= 0:
        return "0 min"
    h, m = divmod(sec // 60, 60)
    return ("%dh%02d" % (h, m)) if h else ("%d min" % m)

ETATS = collections.OrderedDict([
    ("enligne", ("En ligne maintenant", "#3fb950")),
    ("date", ("Connecté récemment (daté)", "#7ee787")),
    ("joue", ("A joué, date inconnue", "#f0c674")),
    ("jamais", ("Jamais joué", "#ff7b72")),
    ("sans_compte", ("Compte jamais créé", "#8b949e")),
])
for user, c in comptes.items():
    if c["compte"] in ("", "0"):
        c["etat"] = "sans_compte"
    elif c["compte"] in en_ligne:
        c["etat"] = "enligne"
    elif c["derniere"] > 0:
        c["etat"] = "date"
    elif c["xp"] > 0:
        c["etat"] = "joue"
    else:
        c["etat"] = "jamais"
    c["user"] = user

n_etats = collections.Counter(c["etat"] for c in comptes.values())
n_joue = n_etats["enligne"] + n_etats["date"] + n_etats["joue"]


def libelle(c):
    if c["etat"] == "date":
        j = (maintenant - datetime.datetime.fromtimestamp(c["derniere"])).days
        return "connecté aujourd'hui" if j == 0 else "il y a %d jour%s" % (j, "s" if j > 1 else "")
    return ETATS[c["etat"]][0]


def couleur(c):
    return ETATS[c["etat"]][1]


def fmt(n):
    return "{:,}".format(n).replace(",", " ")


# ---------------------------------------------------------------- graphiques SVG
def anneau():
    total = max(1, len(comptes)); parts = []; angle = -90.0; cx = cy = 90; R = 80; r = 52
    for k, (lib, col) in ETATS.items():
        n = n_etats.get(k, 0)
        if not n:
            continue
        sweep = 360.0 * n / total
        a1 = math.radians(angle); a2 = math.radians(angle + min(sweep, 359.99))
        x1, y1 = cx + R * math.cos(a1), cy + R * math.sin(a1); x2, y2 = cx + R * math.cos(a2), cy + R * math.sin(a2)
        x3, y3 = cx + r * math.cos(a2), cy + r * math.sin(a2); x4, y4 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        big = 1 if sweep > 180 else 0
        parts.append("<path d='M%.1f %.1f A%d %d 0 %d 1 %.1f %.1f L%.1f %.1f A%d %d 0 %d 0 %.1f %.1f Z' fill='%s'><title>%s : %d</title></path>"
                     % (x1, y1, R, R, big, x2, y2, x3, y3, r, r, big, x4, y4, col, lib, n))
        angle += sweep
    legende = "".join("<div class='leg'><i style='background:%s'></i>%s <b>%d</b></div>" % (col, lib, n_etats.get(k, 0))
                      for k, (lib, col) in ETATS.items() if n_etats.get(k, 0))
    return ("<svg viewBox='0 0 180 180' width='180' height='180'>%s"
            "<text x='90' y='84' text-anchor='middle' fill='#e8e8e8' font-size='30' font-weight='bold'>%d</text>"
            "<text x='90' y='104' text-anchor='middle' fill='#9aa' font-size='11'>comptes</text></svg>"
            "<div class='legs'>%s</div>") % ("".join(parts), len(comptes), legende)


def barres(cs, valeur, maxi, col_fn, etiquette):
    h = 22; out = []
    for i, c in enumerate(cs):
        w = 400.0 * valeur(c) / maxi; y = i * h
        out.append("<text x='120' y='%d' text-anchor='end' fill='#c9d1d9' font-size='12'>%s</text>"
                   "<rect x='128' y='%d' width='%.0f' height='16' rx='3' fill='%s'/>"
                   "<text x='%.0f' y='%d' fill='#e8e8e8' font-size='11'>%s</text>"
                   % (y + 13, html.escape(c["user"][:16]), y + 1, w, col_fn(c), 134 + w, y + 13, etiquette(c)))
    return "<svg viewBox='0 0 580 %d' width='100%%' style='max-width:580px'>%s</svg>" % (max(1, len(cs)) * h, "".join(out))


def barres_niveaux():
    cs = sorted(comptes.values(), key=lambda c: (-c["niv"], -c["xp"]))
    return barres(cs, lambda c: c["niv"], MAXNIV, couleur, lambda c: str(c["niv"]))


def barres_xp():
    cs = sorted(comptes.values(), key=lambda c: -c["xp"]); m = max([c["xp"] for c in cs] + [1])
    return (barres(cs, lambda c: c["xp"], m, lambda c: "#58a6ff", lambda c: fmt(c["xp"]))
            + "<div class='sub'>expérience cumulée de tous les personnages du compte : le meilleur indice du temps investi depuis le début</div>")


def barres_heures():
    if not COMPTEUR_ACTIF:
        return "<div class='sub'>le compteur de temps de jeu n'est pas encore en place sur ce serveur (lot temps-de-jeu)</div>"
    cs = sorted([c for c in comptes.values() if c["sec"] > 0], key=lambda c: -c["sec"])
    if not cs:
        return "<div class='sub'>compteur en place, aucune session enregistrée pour l'instant</div>"
    m = max(c["sec"] for c in cs)
    return (barres(cs, lambda c: c["sec"], m, lambda c: "#3fb950", lambda c: duree(c["sec"]))
            + "<div class='sub'>temps réellement passé en jeu, compté depuis la mise en place du compteur</div>")


def barres_alteres():
    cs = sorted([c for c in comptes.values() if c["alteres"] > 0], key=lambda c: -c["alteres"])
    if not cs:
        return "<div class='sub'>aucune capture</div>"
    m = max(c["alteres"] for c in cs)
    return (barres(cs, lambda c: c["alteres"], m, lambda c: "#a371f7", lambda c: str(c["alteres"]))
            + "<div class='sub'>altérés capturés depuis le début : le meilleur indice du temps réellement joué avant le compteur</div>")


def heures_par_jour():
    if not sessions_jour:
        return ""
    jours = [(datetime.date.fromisoformat(r[0]), int(float(r[1] or 0))) for r in sessions_jour if r[0] and r[0] != "NULL"][-30:]
    if not jours:
        return ""
    m = max(v for _, v in jours) or 1; w = max(12, min(40, 560 // len(jours))); out = []
    for i, (d, v) in enumerate(jours):
        hh = 100.0 * v / m; x = 30 + i * (w + 4)
        out.append("<rect x='%d' y='%.0f' width='%d' height='%.0f' rx='3' fill='#58a6ff'><title>%s : %s</title></rect>"
                   % (x, 115 - hh, w, hh, d.strftime("%d/%m"), duree(v)))
        out.append("<text x='%.0f' y='%.0f' text-anchor='middle' fill='#e8e8e8' font-size='10'>%s</text>" % (x + w / 2, 110 - hh, duree(v)))
        if len(jours) <= 15 or i % 5 == 0:
            out.append("<text x='%.0f' y='132' text-anchor='middle' fill='#9aa' font-size='10'>%s</text>" % (x + w / 2, d.strftime("%d/%m")))
    return ("<div class='bloc'><h2>Heures de jeu par jour (tous comptes)</h2><svg viewBox='0 0 620 140' width='100%%' style='max-width:620px'>%s</svg></div>" % "".join(out))


def frise():
    dates = [c["derniere"] for c in comptes.values() if c["derniere"] > 0]
    if not dates:
        return "<div class='sub'>aucune connexion datée pour l'instant</div>"
    jours = collections.Counter(datetime.datetime.fromtimestamp(t).date() for t in dates)
    d0 = min(jours); d1 = maintenant.date(); n = (d1 - d0).days + 1
    seq = [d0 + datetime.timedelta(days=i) for i in range(n)][-30:]
    m = max(jours.values()); w = max(12, min(40, 560 // len(seq))); out = []
    for i, d in enumerate(seq):
        v = jours.get(d, 0); hh = 100.0 * v / m; x = 30 + i * (w + 4)
        out.append("<rect x='%d' y='%.0f' width='%d' height='%.0f' rx='3' fill='#3fb950'><title>%s : %d</title></rect>"
                   % (x, 115 - hh, w, hh, d.strftime("%d/%m"), v))
        if v:
            out.append("<text x='%.0f' y='%.0f' text-anchor='middle' fill='#e8e8e8' font-size='11'>%d</text>" % (x + w / 2, 110 - hh, v))
        if len(seq) <= 15 or i % 5 == 0:
            out.append("<text x='%.0f' y='132' text-anchor='middle' fill='#9aa' font-size='10'>%s</text>" % (x + w / 2, d.strftime("%d/%m")))
    return ("<svg viewBox='0 0 620 140' width='100%%' style='max-width:620px'>%s</svg>"
            "<div class='sub'>comptes dont la dernière connexion tombe ce jour-là (horodatage actif depuis le 5 sept. 2026)</div>" % "".join(out))


# ---------------------------------------------------------------- tableau, une ligne par compte
ordre = {"enligne": 0, "date": 1, "joue": 2, "jamais": 3, "sans_compte": 4}
lignes = []
for c in sorted(comptes.values(), key=lambda c: (-c["sec"], -c["alteres"], ordre[c["etat"]], -c["derniere"])):
    noms = ", ".join("%s <span class='niv'>%d</span>" % (html.escape(n), l) for n, l in sorted(c["noms"], key=lambda t: -t[1])) or "<span class='date'>aucun</span>"
    badge = " <span class='equipe'>ÉQUIPE</span>" if c["equipe"] else ""
    ajoute = "équipe, hors whitelist" if c["equipe"] else "ajouté par " + html.escape(c["ajoute_par"])
    temps = ("<b>%s</b><div class='date'>%d session%s</div>" % (duree(c["sec"]), c["sessions"], "s" if c["sessions"] > 1 else "")
             if c["sessions"] else "<span class='date'>%s</span>" % ("pas encore mesuré" if COMPTEUR_ACTIF else "compteur à venir"))
    lignes.append(
        "<tr><td><span class='pastille' style='background:%s'></span><b>%s</b>%s%s<div class='date'>%s</div></td>"
        "<td style='color:%s'>%s<div class='date'>%s</div></td>"
        "<td>%s</td><td><b style='color:#a371f7'>%d</b></td><td>%d</td><td>%s</td><td><b>%s</b></td>"
        "<td><span class='barre'><i style='width:%.0f%%'></i></span><span class='niv'>%d</span></td>"
        "<td>%s</td><td>%d<div class='date'>%s</div></td></tr>"
        % (couleur(c), html.escape(c["user"]), (" <span class='ban'>BANNI</span>" if str(c["banni"]) not in ("", "0") else ""), badge,
           ajoute, couleur(c), libelle(c), date(c["derniere"]), temps, c["alteres"], c["donjons"],
           html.escape(c["discord"]) or "<span class='date'>inconnu</span>", (str(c["rapports"]) if c["discord"] else "?"),
           100.0 * c["niv"] / MAXNIV, c["niv"], fmt(c["xp"]), c["persos"], noms))
tbody = "\n".join(lignes)

page = """<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Whitelist bêta — connexions</title>
<style>
body{font-family:Segoe UI,Arial,sans-serif;background:#0d1117;color:#e8e8e8;margin:0;padding:24px}
h1{margin:0 0 4px;font-size:26px}h2{font-size:13px;color:#9aa;margin:0 0 10px;text-transform:uppercase;letter-spacing:.5px}
.sub{color:#8b949e;font-size:12px;margin-top:6px}
.grille{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin:18px 0}
.bloc{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:16px}
.anneau{display:flex;gap:18px;align-items:center}.legs{display:flex;flex-direction:column;gap:6px}
.leg{font-size:13px;color:#c9d1d9}.leg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:8px;vertical-align:-1px}.leg b{margin-left:6px}
.chiffres{display:flex;gap:14px;flex-wrap:wrap;margin-top:14px}.chiffre{background:#0d1117;border-radius:10px;padding:10px 16px;min-width:110px}
.chiffre b{display:block;font-size:28px}.chiffre span{color:#8b949e;font-size:12px}
table{border-collapse:collapse;width:100%%}th,td{padding:10px;border-bottom:1px solid #21262d;text-align:left;vertical-align:top}
th{background:#161b22;position:sticky;top:0;color:#9aa;font-size:12px;text-transform:uppercase}
tr:hover td{background:#1c2129}
.pastille{display:inline-block;width:10px;height:10px;border-radius:50%%;margin-right:8px}
.barre{display:inline-block;width:110px;background:#21262d;border-radius:4px;height:8px;overflow:hidden;vertical-align:middle;margin-right:8px}
.barre i{display:block;height:100%%;background:linear-gradient(90deg,#1f6feb,#58a6ff)}
.equipe{background:#1f6feb;color:#fff;font-size:10px;padding:1px 6px;border-radius:8px;margin-left:6px;vertical-align:middle}
.niv{color:#f0c674;font-weight:bold}.date{color:#8b949e;font-size:12px}.ban{color:#ff7b72;font-size:12px;font-weight:bold;margin-left:6px}
.note{background:#2b2416;border-left:4px solid #f0c674;padding:10px 14px;border-radius:6px;margin-top:20px;color:#e8d9a8;font-size:13px}
</style></head><body>
<h1>Whitelist bêta — qui a joué</h1>
<div class="sub">Source : %s · relevé du %s · une ligne par compte (whitelist + équipe)</div>
<div class="grille">
<div class="bloc"><h2>Les comptes</h2><div class="anneau">%s</div>
<div class="chiffres"><div class="chiffre"><b style="color:#7ee787">%d</b><span>ont joué</span></div><div class="chiffre"><b style="color:#ff7b72">%d</b><span>jamais joué</span></div><div class="chiffre"><b>%d</b><span>en ligne à l'instant</span></div></div></div>
<div class="bloc"><h2>Activité : altérés capturés par compte</h2>%s</div>
<div class="bloc"><h2>Temps de jeu par compte</h2>%s</div>
%s
<div class="bloc"><h2>Connexions par jour</h2>%s</div>
<div class="bloc"><h2>Niveau le plus haut par compte</h2>%s</div>
<div class="bloc"><h2>Expérience cumulée par compte</h2>%s</div>
</div>
<div class="bloc"><h2>Le détail par compte</h2>
<table><thead><tr><th>Compte</th><th>État</th><th>Temps de jeu</th><th>Altérés capturés</th><th>Donjons entamés</th><th>Discord</th><th>Rapports de bug</th><th>Niveau max</th><th>Expérience cumulée</th><th>Personnages</th></tr></thead>
<tbody>%s</tbody></table></div>
<div class="note"><b>Temps de jeu :</b> compté par le serveur depuis la mise en place du compteur (sessions de jeu, table oneair_sessions, précision une minute). Rien n'existait avant : le temps passé depuis le début ne peut pas être reconstitué. L'expérience ne dit rien (niveau 200 donné pour la bêta) ; le nombre d'altérés capturés est le meilleur indice du temps réellement joué avant le compteur. Les comptes marqués ÉQUIPE sont les administrateurs hors whitelist. La colonne Discord vient du salon pseudos-bêta (qui a demandé quel compte) ; les rapports de bug sont les posts du forum retours-bêta comptés par le board bêta.</div>
</body></html>""" % (
    "VM de production" if SOURCE == "prod" else "réplique locale", maintenant.strftime("%d/%m/%Y %H:%M"),
    anneau(), n_joue, n_etats["jamais"], len(en_ligne), barres_alteres(), barres_heures(), heures_par_jour(), frise(), barres_niveaux(), barres_xp(), tbody)

os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
with open(SORTIE, "w", encoding="utf-8") as f:
    f.write(page)
print("%d comptes whitelistés, %d ont joué, %d jamais joué, %d sans compte -> %s"
      % (len(comptes), n_joue, n_etats["jamais"], n_etats["sans_compte"], SORTIE))
