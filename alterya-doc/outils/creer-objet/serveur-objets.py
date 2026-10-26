#!/usr/bin/env python3
"""Interface HTML pour créer des objets Alteria : http://127.0.0.1:7820

    python serveur-objets.py          (ou Creer-un-objet-HTML.bat)

Mini serveur local : sert index.html et fait ce que le navigateur ne peut pas
faire seul (écrire dans D:/OneAir-Local, lancer creer-objet.py, relancer le
World local). La page est un seul fichier, index.html, facile à améliorer.

API (JSON) :
  GET  /api/donnees                 effets (groupés façon HDV), types, objets créés, état du jeu
  GET  /api/catalogue?q=&types=&effet=&page=   catalogue de tous les objets du client (icônes, filtres)
  GET  /api/objet/<id>              un objet tel que la page l'édite (fiche si créé ici, sinon client)
  POST /api/image                   {nom, data(base64)} -> image carrée convertie
  POST /api/creer                   la fiche de la page -> création ou modification
  POST /api/supprimer               {id} -> retire un objet créé ici de la base (et sa fiche)
  POST /api/prod                    {id} -> prépare un lot transfert/ (rien n'est déployé)
  GET  /api/journal                 avancement de la création en cours
  GET  /icones/<fichier>            images converties ; /icone-jeu/<iconId>.png : icônes du client
"""
import base64
import datetime
import glob
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
CLIENT_LIB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "serveur-alteria", "oneair", "client"))
ONEAIR = os.path.normpath(os.path.join(CLIENT_LIB, ".."))
TRANSFERT = os.path.normpath(os.path.join(HERE, "..", "..", "transfert"))
sys.path.insert(0, CLIENT_LIB)
import d2o  # noqa: E402
import d2i  # noqa: E402

CLIENT = "D:/OneAir-Local"
PORT = 7820
ICONES = os.path.join(HERE, "icones")
FICHES = os.path.join(HERE, "fiches")
LOCK = threading.Lock()
JOURNAL = {"lignes": [], "en_cours": False, "fini": False, "gid": None}
D = {}

# Groupes de caractéristiques, comme le tri de l'hôtel de vente.
GROUPES = [
    ("Primaires", [125, 124, 118, 126, 123, 119, 111, 128, 117]),
    ("Secondaires", [138, 112, 178, 115, 174, 176, 158, 182, 753, 752, 410, 412, 160, 161, 220, 225, 226, 418, 414,
                     2800, 2804, 2808, 2812]),
    ("Dommages", [422, 424, 426, 428, 430]),
    ("Résistances", [240, 243, 241, 242, 244, 210, 213, 211, 212, 214, 416, 420]),
]


USAGES = [
    # (id d'effet, libellé, liste de choix ou None, unité affichée)
    (110, "Rend des points de vie", None, "PV"), (605, "Donne de l'expérience", None, "XP"),
    (194, "Donne des kamas", None, "kamas"),
    (610, "+ Vitalité permanente", None, ""), (606, "+ Sagesse permanente", None, ""),
    (607, "+ Force permanente", None, ""), (611, "+ Intelligence permanente", None, ""),
    (608, "+ Chance permanente", None, ""), (609, "+ Agilité permanente", None, ""),
    (600, "Téléporte au point de sauvegarde", "aucun", ""),
    (724, "Donne un titre", "titres", ""), (10, "Apprend une émote", "emotes", ""),
]


def charger_module(nom, chemin):
    spec = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def label_effet(tr, e):
    t = tr(e["descriptionId"]) or ""
    t = re.sub(r"\{[^}]*\}", "", t).replace("#1", "").replace("#2", "").replace("#3", "").strip()
    return re.sub(r"\s+", " ", t)


def charger():
    tr = d2i.load(os.path.join(CLIENT, "data/i18n/i18n_fr.d2i"))
    # effets
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Effects.d2o"))
    curated = [eid for _, ids in GROUPES for eid in ids]
    effets, groupes = [], []
    for nom, ids in GROUPES:
        membres = []
        for eid in ids:
            if eid in i:
                lbl = label_effet(tr, d2o.read(d, i, c, eid))
                effets.append({"id": eid, "nom": lbl, "groupe": nom})
                membres.append({"id": eid, "nom": lbl})
        groupes.append({"nom": nom, "effets": membres})
    autres = []
    for k in sorted(i):
        if k in curated:
            continue
        e = d2o.read(d, i, c, k)
        if e["characteristic"] > 0 and e["boost"] and e["active"]:
            lbl = label_effet(tr, e)
            if lbl:
                autres.append({"id": k, "nom": lbl, "groupe": "Autres"})
    autres.sort(key=lambda x: x["nom"].lower())
    effets += autres
    groupes.append({"nom": "Autres", "effets": [{"id": a["id"], "nom": a["nom"]} for a in autres]})
    usages = [{"id": eid, "nom": lbl, "choix": choix, "unite": unite} for eid, lbl, choix, unite in USAGES if eid in i]
    D["labels"] = {k: label_effet(tr, d2o.read(d, i, c, k)) for k in i}
    D.update(effets=effets, groupes=groupes, effets_ids=set(i), bonus={e["id"] for e in effets} | {u["id"] for u in usages},
             usages=usages)
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/ItemSets.d2o"))
    D["sets_ids"] = set(i)
    D["sets"] = []
    for k in i:
        st = d2o.read(d, i, c, k)
        nom = tr(st["nameId"]) or f"panoplie {k}"
        D["sets"].append({"id": k, "nom": nom, "cle": nom.lower(), "nb": len(st["items"]), "items": list(st["items"])})
    D["sets"].sort(key=lambda x: x["cle"])
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Titles.d2o"))
    D["titres"] = sorted(({"id": k, "nom": tr(d2o.read(d, i, c, k)["nameMaleId"]) or f"titre {k}"} for k in i),
                         key=lambda x: x["nom"].lower())
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Emoticons.d2o"))
    D["emotes"] = sorted(({"id": k, "nom": tr(d2o.read(d, i, c, k)["nameId"]) or f"émote {k}"} for k in i),
                         key=lambda x: x["nom"].lower())
    # types
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/ItemTypes.d2o"))
    D["types"] = {k: (tr(d2o.read(d, i, c, k)["nameId"]) or str(k)) for k in i}
    # catalogue complet
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Items.d2o"))
    catalogue, icones, modeles = [], set(), {}
    for k in i:
        it = d2o.read(d, i, c, k)
        icones.add(it["iconId"])
        nom = tr(it["nameId"]) or f"objet {k}"
        eff = sorted({pe["effectId"] for pe in (it.get("possibleEffects") or []) if pe})
        catalogue.append({"id": k, "nom": nom, "type": it["typeId"], "niveau": it["level"], "icone": it["iconId"],
                          "effets": eff, "cle": nom.lower(), "panoplie": it["itemSetId"]})
        if it["typeId"] not in modeles and eff and k < 30000:
            modeles[it["typeId"]] = (k, it["iconId"])
    catalogue.sort(key=lambda o: (o["cle"], o["id"]))
    apparences = []
    dm, im, cm = d2o.load(os.path.join(CLIENT, "data/common/Monsters.d2o"))
    for k in im:
        m = d2o.read(dm, im, cm, k)
        look = (m.get("look") or "").strip()
        if not look.startswith("{"):
            continue
        nom = tr(m["nameId"]) or f"monstre {k}"
        niveaux = [g["level"] for g in (m.get("grades") or []) if g]
        apparences.append({"source": "monstre", "id": k, "nom": nom, "look": look, "cle": nom.lower(),
                           "niveau": max(niveaux) if niveaux else 0, "boss": bool(m.get("isBoss"))})
    try:
        lignes = mysql("SELECT Id, TypeId, Name, Look FROM items WHERE Look IS NOT NULL AND Look<>'' AND TypeId IN (18,121);")
        for ligne in lignes.splitlines()[1:]:
            gid, tid, nom, look = ligne.split("\t")
            apparences.append({"source": "montilier" if tid == "121" else "familier", "id": int(gid), "nom": nom,
                               "look": look, "cle": nom.lower(), "niveau": 0, "boss": False})
    except Exception as ex:
        print("apparences des objets non lues (base locale arrêtée ?) :", ex)
    apparences.sort(key=lambda a: a["cle"])
    D["apparences"] = apparences
    D["monstres_ids"] = set(im)
    da, ia, ca = d2o.load(os.path.join(CLIENT, "data/common/Areas.d2o"))
    zones_nom = {k: (tr(d2o.read(da, ia, ca, k)["nameId"]) or "") for k in ia}
    ds, isz, cs = d2o.load(os.path.join(CLIENT, "data/common/SubAreas.d2o"))
    D["sous_zones"] = []
    for k in isz:
        sz = d2o.read(ds, isz, cs, k)
        nom = tr(sz["nameId"]) or f"sous-zone {k}"
        D["sous_zones"].append({"id": k, "nom": nom, "zone": zones_nom.get(sz.get("areaId"), ""), "niveau": sz.get("level", 0),
                                "cle": (nom + " " + zones_nom.get(sz.get("areaId"), "")).lower()})
    D["sous_zones"].sort(key=lambda z: z["cle"])
    looks_serveur = {}
    try:
        for ligne in mysql("SELECT Id, Look FROM npcs WHERE Look IS NOT NULL AND Look<>'';").splitlines()[1:]:
            nid, lk = ligne.split("\t")
            looks_serveur[int(nid)] = lk
    except Exception as ex:
        print("looks des PNJ non lus (base locale arrêtée ?) :", ex)
    dn, inn, cn = d2o.load(os.path.join(CLIENT, "data/common/Npcs.d2o"))
    D["npcs_ids"] = set(inn)
    app_pnj = []
    for k in inn:
        n = d2o.read(dn, inn, cn, k)
        if k not in looks_serveur or not (n.get("look") or "").startswith("{"):
            continue
        nom = tr(n["nameId"]) or f"PNJ {k}"
        app_pnj.append({"source": "PNJ", "id": k, "nom": nom, "cle": nom.lower(), "sexe": n.get("gender", 0),
                        "look_client": n["look"], "look_serveur": looks_serveur[k]})
    for a in apparences:
        if a["source"] == "monstre":
            app_pnj.append({"source": "monstre", "id": a["id"], "nom": a["nom"], "cle": a["cle"], "sexe": 0,
                            "look_client": a["look"], "look_serveur": a["look"]})
    app_pnj.sort(key=lambda a: (a["source"] != "PNJ", a["cle"]))
    D["apparences_pnj"] = app_pnj
    D.update(catalogue=catalogue, items_ids=set(i), icones=icones, modeles=modeles, tr=tr,
             par_id={o["id"]: o for o in catalogue})


ICONES_JEU = {}


def icones_jeu():
    if not ICONES_JEU:
        pii = charger_module("pii", os.path.join(CLIENT_LIB, "patch-item-icons.py"))
        for arch in sorted(glob.glob(os.path.join(CLIENT, "content", "gfx", "items", "bitmap*.d2p"))):
            try:
                for name, blob in pii.read_container(arch)[0]:
                    if name.endswith(".png"):
                        ICONES_JEU[name[:-4]] = blob
            except Exception:
                pass
    return ICONES_JEU


def id_libre(occupes, lo, hi):
    import random
    while True:
        n = random.randint(lo, hi)
        if n not in occupes:
            return n


def jeu_ouvert():
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Dofus.exe"], capture_output=True, text=True).stdout
        return "Dofus.exe" in out
    except Exception:
        return False


def fiche_de(gid):
    if not os.path.isdir(FICHES):
        return None
    for f in os.listdir(FICHES):
        if f.endswith(f"-{gid}.json") and not f.startswith(("panoplie-", "_detache-")):
            try:
                return json.load(open(os.path.join(FICHES, f), encoding="utf-8")), f
            except Exception:
                return None
    return None


def objets_crees():
    res = []
    if not os.path.isdir(FICHES):
        return res
    for f in sorted(os.listdir(FICHES), key=lambda n: os.path.getmtime(os.path.join(FICHES, n)), reverse=True):
        if not f.endswith(".json") or f.startswith(("panoplie-", "_detache-")):
            continue
        try:
            for o in json.load(open(os.path.join(FICHES, f), encoding="utf-8")).get("objets", []):
                if o.get("cache"):
                    continue
                res.append({"id": o["id"], "nom": o["nom"], "niveau": o.get("niveau"), "type": o.get("type"),
                            "icone": o.get("icone"), "utilisable": bool(o.get("utilisable")), "panoplie": o.get("panoplie", -1),
                            "bonbon": bool(o.get("bonbon")), "look": o.get("look") or "",
                            "icone_png": os.path.basename(o["icone_png"]) if o.get("icone_png") else None})
        except Exception:
            pass
    return res


def lire_objet(gid):
    tr = D["tr"]
    trouve = fiche_de(gid)
    if trouve:
        fiche, f = trouve
        o = fiche["objets"][0]
        maison = {e["id"]: e for e in fiche.get("effets_maison", [])}
        stats = []
        bonbon = o.get("bonbon")
        source = fiche["objets"][1] if bonbon and len(fiche["objets"]) > 1 else o
        combats = 0
        for e in source.get("effets", []):
            if e[0] == 811:
                combats = e[1]
        for e in [x for x in source.get("effets", []) if x[0] != 811]:
            eid, a = e[0], e[1]
            b = e[2] if len(e) == 3 else 0
            if eid in maison:
                stats.append({"libre": True, "effet": eid, "texte": maison[eid]["texte"].replace("#1{~1~2 à }#2", "#1"),
                              "min": a, "max": b})
            else:
                stats.append({"libre": False, "effet": eid, "min": a, "max": b})
        m = re.match(r"^PL>(\d+)$", o.get("criteres") or "")
        return {"id": gid, "cree": True, "fiche": f, "modele": o.get("modele"), "nom": o["nom"],
                "bonbon": bool(bonbon), "combats": combats, "look": o.get("look") or "", "look_nom": o.get("look_nom") or "",
                "compagnon": "montilier" if o.get("look") and o["type"] == 121 else ("familier" if o.get("look") else ""),
                "niveau_min": int(m.group(1)) + 1 if m else 0,
                "utilisable": bool(o.get("utilisable")), "panoplie": o.get("panoplie", -1),
                "description": o.get("description", ""), "type": o["type"], "niveau": o["niveau"], "pods": o["pods"],
                "prix": o["prix"], "icone": o.get("icone"),
                "icone_png": os.path.basename(o["icone_png"]) if o.get("icone_png") else None, "stats": stats}
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/Items.d2o"))
    if gid not in i:
        raise ValueError(f"objet {gid} inconnu")
    it = d2o.read(d, i, c, gid)
    stats, ignores = [], []
    for pe in it.get("possibleEffects") or []:
        if not pe:
            continue
        a, b = pe.get("diceNum", 0), pe.get("diceSide", 0)
        if pe.get("effectId") in D["bonus"]:
            stats.append({"libre": False, "effet": pe["effectId"], "min": a, "max": b if b > a else 0})
        else:
            ignores.append(pe["effectId"])
    return {"id": gid, "cree": False, "modele": gid, "utilisable": bool(it["usable"]), "panoplie": -1,
            "nom": tr(it["nameId"]) or "", "description": tr(it["descriptionId"]) or "",
            "type": it["typeId"], "niveau": it["level"], "pods": it["realWeight"], "prix": int(it["price"] or 0),
            "icone": it["iconId"], "icone_png": None, "stats": stats, "effets_ignores": ignores}


def log(txt):
    JOURNAL["lignes"].append(txt)


ORIGINAUX = os.path.join(FICHES, "originaux")


def sauver_original(gid):
    """Garde une copie de l'objet du jeu avant sa première modification, pour pouvoir le remettre."""
    os.makedirs(ORIGINAUX, exist_ok=True)
    dest = os.path.join(ORIGINAUX, f"{gid}.json")
    if os.path.exists(dest):
        return
    json.dump(lire_objet(gid), open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    log(f"==> original de l'objet {gid} sauvegardé : {dest}")


def creer(page):
    from PIL import Image  # noqa: F401
    nom = (page.get("nom") or "").strip()
    if not nom:
        raise ValueError("Donne un nom à l'objet.")
    if jeu_ouvert():
        raise ValueError("Ferme complètement le jeu avant de créer l'objet.")
    type_id = int(page.get("type") or 9)
    modele, icone_modele = D["modeles"].get(type_id, (2469, 9047))
    if page.get("modele") and int(page["modele"]) in D["items_ids"]:
        modele = int(page["modele"])
    gid_existant = int(page.get("id") or 0)
    ancien = None
    if gid_existant:
        trouve = fiche_de(gid_existant)
        if trouve:
            ancien = trouve[0]["objets"][0]
            modele = ancien.get("modele", modele)
        elif gid_existant in D["items_ids"]:
            # objet du jeu modifié en place : on garde son id et on s'en sert de gabarit
            modele = gid_existant
            sauver_original(gid_existant)
        else:
            raise ValueError("Objet inconnu : ni créé par cet outil, ni présent dans le client.")
    fiche = {"effets_maison": [], "objets": []}
    effets, occupes = [], set(D["effets_ids"])
    for s in page.get("stats", []):
        a, b = int(s.get("min") or 0), int(s.get("max") or 0)
        if a < 0 or b < 0:
            raise ValueError("Pas de valeur négative : mets le signe dans le texte (« -#1 cm »).")
        if s.get("libre"):
            libre = (s.get("texte") or "").strip()
            if not libre:
                continue
            if "#1" not in libre:
                a, b = 0, 0          # texte seul, sans chiffre : la valeur ne sert pas
            eid = int(s.get("effet") or 0)
            if not (3100 <= eid <= 3999 and ancien):
                eid = id_libre(occupes, 3100, 3999)
            occupes.add(eid)
            fiche["effets_maison"].append({"id": eid, "texte": libre.replace("#1", "#1{~1~2 à }#2"),
                                           "priorite": 7000 + len(fiche["effets_maison"])})
        else:
            eid = int(s.get("effet") or 0)
            if eid <= 0:
                continue
        effets.append([eid, a, b] if b > a else [eid, a])
    gid = gid_existant or id_libre(D["items_ids"], 32200, 32671)
    obj = {"id": gid, "modele": modele, "nom": nom, "description": (page.get("description") or "").strip(),
           "type": type_id, "niveau": int(page.get("niveau") or 1), "pods": int(page.get("pods") or 1),
           "prix": int(page.get("prix") or 0), "panoplie": int((ancien or {}).get("panoplie", -1)),
           "effets": effets, "utilisable": bool(page.get("utilisable"))}
    nmin = int(page.get("niveau_min") or 0)
    if nmin > 1:
        obj["criteres"] = f"PL>{nmin - 1}"
    compagnon = page.get("compagnon") or ""
    if compagnon:
        look = (page.get("look") or "").strip()
        if not (look.startswith("{") and look.endswith("}")):
            raise ValueError("Choisis une apparence dans la liste.")
        morceaux = look[1:-1].split("|")
        echelle = int(page.get("echelle") or 0)
        if echelle:
            if not 20 <= echelle <= 400:
                raise ValueError("Taille entre 20 et 400 %.")
            morceaux += [""] * (4 - len(morceaux))
            morceaux[3] = str(echelle)
        obj["look"] = "{" + "|".join(morceaux) + "}"
        obj["look_nom"] = page.get("look_nom") or ""
        obj["type"] = 121 if compagnon == "montilier" else 18
        obj["utilisable"] = False
        if not gid_existant:
            obj["modele"] = D["modeles"].get(obj["type"], (modele, 0))[0]
    combats = int(page.get("combats") or 0)
    est_bonbon = bool(page.get("bonbon"))
    if est_bonbon:
        if combats < 1 or combats > 1000:
            raise ValueError("Bonbon : donne un nombre de combats entre 1 et 1000.")
        if not effets:
            raise ValueError("Bonbon : ajoute au moins un bonus.")
    png = page.get("icone_png")
    if png and ancien and ancien.get("icone_png") and os.path.basename(ancien["icone_png"]) == os.path.basename(png):
        obj["icone"], obj["icone_png"] = ancien["icone"], ancien["icone_png"]
    elif png:
        obj["icone"] = ancien["icone"] if (ancien and ancien.get("icone_png")) else id_libre(D["icones"], 90100, 99999)
        obj["icone_png"] = os.path.join(ICONES, os.path.basename(png))
    elif page.get("icone"):
        obj["icone"] = int(page["icone"])
    else:
        obj["icone"] = icone_modele
    fiche["objets"].append(obj)
    if est_bonbon:
        # Même schéma que les Shigekax : la friandise (type 42, utilisable) désigne par son critère
        # « PO!id » un « goût » (type 28) qui porte les bonus et la durée en combats (effet 811).
        gout_id = int(((ancien or {}).get("bonbon") or {}).get("gout") or 0) or id_libre(D["items_ids"] | {gid}, 32200, 32671)
        gout = dict(obj, id=gout_id, modele=9633, type=28, nom="Goût de " + nom, utilisable=False,
                    effets=effets + [[811, combats]], cache=True, panoplie=-1)
        gout.pop("criteres", None)
        gout.pop("icone_png", None)
        obj.update(modele=9642, type=42, utilisable=True, effets=[], criteres=f"PO!{gout_id}",
                   bonbon={"gout": gout_id, "combats": combats})
        lignes = ", ".join(f"{e[1]}{' à ' + str(e[2]) if len(e) == 3 else ''} {D['labels'].get(e[0], '')}".strip() for e in effets
                           if e[0] in D["labels"] and not (3100 <= e[0] <= 3999))
        suffixe = f"(Ce bonbon donne {lignes} pendant {combats} combats.)" if lignes else f"(Effet pendant {combats} combats.)"
        propre = re.sub(r"\n?\((Ce bonbon donne|Effet pendant)[^)]*\)\s*$", "", obj["description"]).strip()
        obj["description"] = (propre + "\n" + suffixe).strip()
        fiche["objets"].append(gout)
        D["items_ids"].add(gout_id)
    os.makedirs(FICHES, exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-") or "objet"
    path = os.path.join(FICHES, f"{slug}-{gid}.json")
    for f in os.listdir(FICHES):
        if f.endswith(f"-{gid}.json") and f != os.path.basename(path):
            os.remove(os.path.join(FICHES, f))
    json.dump(fiche, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    JOURNAL.update(lignes=[], en_cours=True, fini=False, gid=gid)
    log(f"==> fiche : {path}")
    threading.Thread(target=_lancer, args=(path, gid, bool(fiche["effets_maison"]), occupes, obj["icone"]), daemon=True).start()
    return gid


def run(cmd, cwd=None):
    p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    for line in p.stdout:
        log(line.rstrip())
    return p.wait()


def _lancer(path, gid, reboot, occupes, icone):
    try:
        rc = run([sys.executable, os.path.join(HERE, "creer-objet.py"), path, "--base"])
        if rc != 0:
            log(f"!! creer-objet.py a échoué (code {rc})")
            return
        if reboot:
            log("==> ce changement demande un redémarrage : relance du World local (2 à 4 min)…")
            run(["docker", "compose", "up", "-d", "--no-deps", "--force-recreate", "world"], cwd=ONEAIR)
            for _ in range(60):
                time.sleep(5)
                try:
                    urllib.request.urlopen("http://127.0.0.1:19000/OneAirAudit/resume", timeout=3)
                    log("==> World local ONLINE.")
                    break
                except Exception:
                    pass
            else:
                log("!! le World ne répond pas encore : vérifier docker logs giny-world")
        else:
            log("==> en jeu : tape .items pour recharger les objets.")
        if not os.path.basename(path).startswith(("pnj-", "panoplie-", "_detache-", "monstre-")):
            log(f"==> Objet enregistré : id {gid}. En jeu : .item {gid} 1  (fermer et rouvrir le jeu pour voir le client à jour)")
        D["items_ids"].add(gid)
        D["effets_ids"] |= occupes
        if icone:
            D["icones"].add(icone)
        if os.path.basename(path).startswith("_detache-"):
            os.remove(path)
    finally:
        JOURNAL["en_cours"] = False
        JOURNAL["fini"] = True


def panoplies_creees():
    res = []
    if not os.path.isdir(FICHES):
        return res
    for f in sorted(os.listdir(FICHES)):
        if not (f.startswith("panoplie-") and f.endswith(".json")):
            continue
        try:
            for p in json.load(open(os.path.join(FICHES, f), encoding="utf-8")).get("panoplies", []):
                res.append({"id": p["id"], "nom": p["nom"], "objets": p["objets"], "bonus": p.get("bonus", []),
                            "fiche": f, "du_jeu": int(p["id"]) < 900})
        except Exception:
            pass
    return res


def fiche_panoplie(sid):
    for p in panoplies_creees():
        if int(p["id"]) == int(sid):
            return p
    return None


def membre_info(gid):
    """Nom, icône, niveau d'un membre : fiche si créé ici, sinon catalogue du client."""
    gid = int(gid)
    trouve = fiche_de(gid)
    if trouve:
        o = trouve[0]["objets"][0]
        return {"id": gid, "nom": o["nom"], "niveau": o.get("niveau"), "icone": o.get("icone"), "cree": True,
                "icone_png": os.path.basename(o["icone_png"]) if o.get("icone_png") else None,
                "panoplie": o.get("panoplie", -1)}
    o = D["par_id"].get(gid)
    if not o:
        return {"id": gid, "nom": f"objet {gid}", "niveau": 0, "icone": 0, "cree": False, "icone_png": None, "panoplie": -1}
    return {"id": gid, "nom": o["nom"], "niveau": o["niveau"], "icone": o["icone"], "cree": False, "icone_png": None,
            "panoplie": o.get("panoplie", -1)}


def lire_panoplie(sid):
    """Une panoplie telle que la page l'édite : fiche si déjà passée par l'outil, sinon ItemSets.d2o."""
    sid = int(sid)
    p = fiche_panoplie(sid)
    if p:
        return {"id": sid, "nom": p["nom"], "du_jeu": sid < 900, "deja_modifiee": True,
                "objets": [membre_info(g) for g in p["objets"]],
                "bonus": [[{"effet": e[0], "min": e[1], "max": e[2] if len(e) == 3 else 0,
                            "label": D["labels"].get(e[0], f"effet {e[0]}")} for e in col] for col in p["bonus"]]}
    d, i, c = d2o.load(os.path.join(CLIENT, "data/common/ItemSets.d2o"))
    if sid not in i:
        raise ValueError(f"panoplie {sid} inconnue")
    st = d2o.read(d, i, c, sid)
    bonus = []
    for col in st["effects"][1:]:
        lignes = []
        for e in col or []:
            if not e:
                continue
            a, b = e.get("diceNum", 0), e.get("diceSide", 0)
            lignes.append({"effet": e["effectId"], "min": a, "max": b if b > a else 0,
                           "label": D["labels"].get(e["effectId"], f"effet {e['effectId']}")})
        bonus.append(lignes)
    return {"id": sid, "nom": D["tr"](st["nameId"]) or "", "du_jeu": True, "deja_modifiee": False,
            "objets": [membre_info(g) for g in st["items"]], "bonus": bonus}


def creer_panoplie(page):
    nom = (page.get("nom") or "").strip()
    membres = []
    for x in page.get("objets", []):
        if int(x) not in membres:
            membres.append(int(x))
    if not nom:
        raise ValueError("Donne un nom à la panoplie.")
    if len(membres) < 2:
        raise ValueError("Une panoplie demande au moins deux objets.")
    if len(membres) > 12:
        raise ValueError("Douze objets au maximum.")
    inconnus = [g for g in membres if g not in D["items_ids"] and not fiche_de(g)]
    if inconnus:
        raise ValueError(f"Objet(s) inconnu(s) : {inconnus}")
    if jeu_ouvert():
        raise ValueError("Ferme complètement le jeu avant.")
    sid = int(page.get("id") or 0)
    if sid and not (fiche_panoplie(sid) or sid in D["sets_ids"]):
        raise ValueError("Panoplie inconnue.")
    ancienne = None
    if sid:
        ancienne = lire_panoplie(sid)
        if sid < 900 and not ancienne["deja_modifiee"]:
            os.makedirs(ORIGINAUX, exist_ok=True)
            dest = os.path.join(ORIGINAUX, f"panoplie-{sid}.json")
            if not os.path.exists(dest):
                json.dump(ancienne, open(dest, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    else:
        sid = id_libre(D["sets_ids"] | {p["id"] for p in panoplies_creees()}, 900, 999)
    bonus = []
    for col in page.get("bonus", []):
        lignes = []
        for st in col:
            eid, a, b = int(st.get("effet") or 0), int(st.get("min") or 0), int(st.get("max") or 0)
            if eid <= 0:
                continue
            if a < 0 or b < 0:
                raise ValueError("Pas de valeur négative dans une panoplie : choisis le malus (« - Force »).")
            lignes.append([eid, a, b] if b > a else [eid, a])
        bonus.append(lignes)
    bonus = bonus[:max(0, len(membres) - 1)]
    fiche = {"effets_maison": [], "objets": [], "liens": [],
             "panoplies": [{"id": sid, "nom": nom, "objets": membres, "bonus": bonus}]}
    sortis = [m["id"] for m in (ancienne["objets"] if ancienne else []) if m["id"] not in membres]
    for gid in membres + sortis:
        cible = sid if gid in membres else -1
        trouve = fiche_de(gid)
        if trouve:                                   # objet passé par l'outil : réécrit en entier
            fm, f = trouve
            o = fm["objets"][0]
            o["panoplie"] = cible
            json.dump(fm, open(os.path.join(FICHES, f), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            fiche["effets_maison"] += fm.get("effets_maison", [])
            fiche["objets"].append(o)
        else:                                        # objet du jeu : seul son champ panoplie change
            fiche["liens"].append({"id": gid, "panoplie": cible})
            if gid in D["par_id"]:
                D["par_id"][gid]["panoplie"] = cible
    os.makedirs(FICHES, exist_ok=True)
    vieille = fiche_panoplie(sid)
    if vieille:
        os.remove(os.path.join(FICHES, vieille["fiche"]))
    slug = re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-") or "panoplie"
    path = os.path.join(FICHES, f"panoplie-{slug}-{sid}.json")
    json.dump(fiche, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    JOURNAL.update(lignes=[], en_cours=True, fini=False, gid=sid)
    log(f"==> fiche : {path}")
    threading.Thread(target=_lancer, args=(path, sid, True, set(), None), daemon=True).start()
    D["sets_ids"].add(sid)
    for st in D["sets"]:
        if st["id"] == sid:
            st.update(nom=nom, cle=nom.lower(), nb=len(membres))
            break
    else:
        D["sets"].append({"id": sid, "nom": nom, "cle": nom.lower(), "nb": len(membres)})
    return sid


def supprimer_panoplie(sid):
    sid = int(sid)
    p = fiche_panoplie(sid)
    if not p or sid < 900:
        raise ValueError("Seules les panoplies créées par cet outil peuvent être supprimées "
                         "(une panoplie du jeu modifiée se remet d'après fiches/originaux/).")
    if jeu_ouvert():
        raise ValueError("Ferme le jeu avant.")
    mysql(f"DELETE FROM item_sets WHERE Id={sid} AND Id>=900;\n")
    os.remove(os.path.join(FICHES, p["fiche"]))
    D["sets"] = [st for st in D["sets"] if st["id"] != sid]
    fiche = {"effets_maison": [], "objets": [], "liens": []}
    for gid in p["objets"]:
        trouve = fiche_de(gid)
        if trouve:
            fm, f = trouve
            fm["objets"][0]["panoplie"] = -1
            json.dump(fm, open(os.path.join(FICHES, f), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            fiche["effets_maison"] += fm.get("effets_maison", [])
            fiche["objets"].append(fm["objets"][0])
        else:
            fiche["liens"].append({"id": gid, "panoplie": -1})
            if gid in D["par_id"]:
                D["par_id"][gid]["panoplie"] = -1
    if fiche["objets"] or fiche["liens"]:
        path = os.path.join(FICHES, f"_detache-{sid}.json")
        json.dump(fiche, open(path, "w", encoding="utf-8"), ensure_ascii=False)
        JOURNAL.update(lignes=[], en_cours=True, fini=False, gid=sid)
        threading.Thread(target=_lancer, args=(path, sid, True, set(), None), daemon=True).start()
    return {"ok": True}


COLONNES_MONSTRE = ["Race", "UseSummonSlot", "UseBombSlot", "CanPlay", "CanTackle", "IsBoss", "IsMiniBoss", "CanBePushed",
                    "CanBeCarried", "CanUsePortal", "CanSwitchPosition", "MinDroppedKamas", "MaxDroppedKamas"]


def monstres_crees():
    res = []
    if not os.path.isdir(FICHES):
        return res
    for f in sorted(os.listdir(FICHES)):
        if f.startswith("monstre-") and f.endswith(".json"):
            try:
                for m in json.load(open(os.path.join(FICHES, f), encoding="utf-8")).get("monstres", []):
                    res.append(dict(m, fiche=f))
            except Exception:
                pass
    return res


def lire_monstre(mid):
    for m in monstres_crees():
        if int(m["id"]) == int(mid):
            out = {k: v for k, v in m.items() if k not in ("base", "fiche")}
            out["butins_infos"] = [membre_info(b["objet"]) for b in m.get("butins", [])]
            out["zones_infos"] = [z for z in D["sous_zones"] if z["id"] in m.get("zones", [])]
            src = next((a for a in D["apparences"] if a["source"] == "monstre" and a["id"] == m["source"]), None)
            out["source_nom"] = src["nom"] if src else f"monstre {m['source']}"
            return out
    raise ValueError("Monstre inconnu de l'outil.")


def creer_monstre(page):
    nom = (page.get("nom") or "").strip()
    src = int(page.get("source") or 0)
    if not nom:
        raise ValueError("Donne un nom au monstre.")
    if src not in D["monstres_ids"]:
        raise ValueError("Choisis le monstre du jeu à cloner.")
    look = (page.get("look") or "").strip()
    if not (look.startswith("{") and look.endswith("}")):
        raise ValueError("Apparence invalide.")
    echelle = int(page.get("echelle") or 0)
    if echelle:
        if not 20 <= echelle <= 400:
            raise ValueError("Taille entre 20 et 400 %.")
        morceaux = look[1:-1].split("|")
        morceaux += [""] * (4 - len(morceaux))
        morceaux[3] = str(echelle)
        look = "{" + "|".join(morceaux) + "}"
    for k in ("vie_pct", "carac_pct", "xp_pct"):
        if not 1 <= int(page.get(k) or 100) <= 10000:
            raise ValueError("Les pourcentages vont de 1 à 10000.")
    if jeu_ouvert():
        raise ValueError("Ferme complètement le jeu avant.")
    existants = monstres_crees()
    ancien = next((x for x in existants if int(x["id"]) == int(page.get("id") or 0)), None)
    if page.get("id") and not ancien:
        raise ValueError("Monstre inconnu de l'outil.")
    mid = int(ancien["id"]) if ancien else id_libre(D["monstres_ids"] | {int(x["id"]) for x in existants}, 20000, 20999)
    ligne = mysql("SELECT HEX(Spells), HEX(Drops), HEX(Grades), " + ", ".join(COLONNES_MONSTRE)
                  + f" FROM monsters WHERE Id={src};").splitlines()
    if len(ligne) < 2:
        raise ValueError(f"Le monstre {src} n'existe pas dans la base du serveur.")
    v = ligne[1].split("\t")
    base = dict(Spells=v[0] if v[0] != "NULL" else "", Drops=v[1] if v[1] != "NULL" else "", Grades=v[2],
                **dict(zip(COLONNES_MONSTRE, v[3:])))
    butins = []
    for b in page.get("butins", []):
        gid = int(b.get("objet") or 0)
        if gid not in D["items_ids"] and not fiche_de(gid):
            raise ValueError(f"Butin : objet {gid} inconnu.")
        taux = float(b.get("taux") or 0)
        if not 0 < taux <= 100:
            raise ValueError("Butin : le taux va de 0,001 à 100 %.")
        butins.append({"objet": gid, "taux": taux, "limite": max(1, int(b.get("limite") or 1))})
    zones = [int(z) for z in page.get("zones", [])]
    mon = {"id": mid, "source": src, "nom": nom, "look": look, "look_nom": page.get("look_nom") or "",
           "vie_pct": int(page.get("vie_pct") or 100), "carac_pct": int(page.get("carac_pct") or 100),
           "xp_pct": int(page.get("xp_pct") or 100), "kamas_min": page.get("kamas_min"), "kamas_max": page.get("kamas_max"),
           "garder_butin": bool(page.get("garder_butin", True)), "butins": butins, "zones": zones, "base": base}
    os.makedirs(FICHES, exist_ok=True)
    if ancien:
        os.remove(os.path.join(FICHES, ancien["fiche"]))
    slug = re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-") or "monstre"
    path = os.path.join(FICHES, f"monstre-{slug}-{mid}.json")
    json.dump({"effets_maison": [], "objets": [], "monstres": [mon]}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    JOURNAL.update(lignes=[], en_cours=True, fini=False, gid=mid)
    log(f"==> fiche : {path}")
    log(f"==> Monstre {mid}. Une fois le World revenu, pour le faire apparaître sur ta case : .monsters {mid}")
    threading.Thread(target=_lancer, args=(path, mid, True, set(), None), daemon=True).start()
    D["monstres_ids"].add(mid)
    return mid


# --- sorts de combat maison ------------------------------------------------

# Plage verifiee libre des DEUX cotes (base `spells` et `Spells.d2o` du
# client) le 18 septembre 2026, rangs derives compris (21100000+id*10+grade).
#
# ⚠️ ELLE DOIT RESTER DANS 26000-28999. C'est la plage qu'`OneAirSpellCategorizer`
# balaie au demarrage pour remplir `spells.Category` en la DERIVANT des effets.
# Hors de cette plage la categorie reste `None`, et comme c'est le SEUL critere
# de l'IA de Giny, un monstre non joue par un humain ne lancerait jamais le
# sort. 28606-28649 est laisse au travail a la main (les sorts de Nyx y sont).
SORTS_LO, SORTS_HI = 28650, 28999

# Les zones d'un sort. « P1 » ne touche que la case visee ; tout le reste est
# un sort de ZONE, qui se lance sur le SOL.
ZONES_SORT = {
    "P1": "La cible seule",
    "C2": "Cercle de 2 cases",
    "C3": "Cercle de 3 cases",
    "X2": "Croix de 2 cases",
    "L3": "Ligne de 3 cases",
}


def sorts_crees():
    """Les sorts fabriques par l'outil, lus dans les fiches."""
    sortie = []
    if not os.path.isdir(FICHES):
        return sortie
    for nom in sorted(os.listdir(FICHES)):
        if not (nom.startswith("sort-") and nom.endswith(".json")):
            continue
        try:
            fiche = json.load(open(os.path.join(FICHES, nom), encoding="utf-8"))
        except Exception:
            continue
        for sc in fiche.get("sorts", []):
            sortie.append({"id": int(sc["id"]), "nom": sc.get("nom", ""),
                           "fiche": nom})
    return sortie


def creer_sort(page):
    """Cree un sort de combat depuis la page, par une fiche `sorts`."""
    nom = (page.get("nom") or "").strip()
    if not nom:
        raise ValueError("Donne un nom au sort.")
    if jeu_ouvert():
        raise ValueError("Ferme completement le jeu avant.")

    zone = (page.get("zone") or "P1").strip()
    if zone not in ZONES_SORT:
        raise ValueError("Zone inconnue : " + zone)

    pa = int(page.get("pa") or 0)
    if not 0 <= pa <= 12:
        raise ValueError("Le cout en PA va de 0 a 12.")
    pmin = int(page.get("portee_min") or 0)
    pmax = int(page.get("portee_max") or 0)
    if pmin > pmax:
        raise ValueError("La portee minimale depasse la maximale.")
    if not 0 <= pmax <= 63:
        raise ValueError("La portee maximale va de 0 a 63.")
    crit = int(page.get("critique") or 0)
    if not 0 <= crit <= 100:
        raise ValueError("Le taux de critique va de 0 a 100 %.")

    effets = []
    for e in page.get("effets", []):
        eid = int(e.get("id") or 0)
        if eid <= 0:
            raise ValueError("Un effet sans identifiant.")
        ligne = {"id": eid}
        for cle, dest in (("min", "min"), ("max", "max"), ("valeur", "valeur"),
                          ("duree", "duree"), ("ordre", "ordre")):
            v = e.get(cle)
            if v not in (None, "", 0, "0"):
                ligne[dest] = int(v)
        effets.append(ligne)
    if not effets:
        raise ValueError("Un sort sans effet ne ferait rien : ajoute au moins un effet.")

    crits = []
    for e in page.get("effets_critiques", []):
        eid = int(e.get("id") or 0)
        if eid <= 0:
            continue
        ligne = {"id": eid}
        for cle in ("min", "max", "valeur", "duree", "ordre"):
            v = e.get(cle)
            if v not in (None, "", 0, "0"):
                ligne[cle] = int(v)
        crits.append(ligne)

    existants = sorts_crees()
    ancien = next((x for x in existants if int(x["id"]) == int(page.get("id") or 0)), None)
    if page.get("id") and not ancien:
        raise ValueError("Sort inconnu de l'outil.")
    occupes = {int(x["id"]) for x in existants}
    sid = int(ancien["id"]) if ancien else id_libre(occupes, SORTS_LO, SORTS_HI)

    sc = {
        "id": sid, "nom": nom, "description": (page.get("description") or "").strip(),
        "donneur": int(page.get("donneur") or 27198),
        "pa": pa, "portee": [pmin, pmax],
        "portee_boostable": bool(page.get("portee_boostable", True)),
        "critique": crit, "par_tour": int(page.get("par_tour") or 0),
        "par_cible": int(page.get("par_cible") or 0),
        "zone": zone,
        # Un sort de ZONE se lance sur le sol : exiger un combattant sur la
        # case visee le rendrait inutilisable a cote d'un monstre, et le refus
        # serait MUET (l'apercu de zone s'affiche sans rien demander au
        # serveur). L'outil le deduit de la zone ; on ne l'expose pas.
        "cible_obligatoire": zone == "P1",
        "effet_visuel": int(page.get("effet_visuel") or 0),
        "anim_lanceur": 0,
        "effets": effets,
    }
    if crits:
        sc["effets_critiques"] = crits
    if page.get("icone_png"):
        sc["icone"] = int(page.get("icone") or (12400 + (sid - SORTS_LO)))
        sc["icone_png"] = page["icone_png"]

    os.makedirs(FICHES, exist_ok=True)
    if ancien:
        os.remove(os.path.join(FICHES, ancien["fiche"]))
    slug = re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-") or "sort"
    path = os.path.join(FICHES, f"sort-{slug}-{sid}.json")
    json.dump({"effets_maison": [], "objets": [], "sorts": [sc]},
              open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    JOURNAL.update(lignes=[], en_cours=True, fini=False, gid=sid)
    log(f"==> fiche : {path}")
    log(f"==> Sort {sid} « {nom} ». Les sorts sont lus au DEMARRAGE du World : "
        "le rechargement est automatique ci-dessous.")
    log("==> pour le donner a un altere : ajoute-le a ses sorts (monsters.Spells) "
        "et a modsterActiveSpells.")
    threading.Thread(target=_lancer, args=(path, sid, True, set(), None), daemon=True).start()
    return sid


def supprimer_monstre(mid):
    mid = int(mid)
    m = next((x for x in monstres_crees() if int(x["id"]) == mid), None)
    if not m or not 20000 <= mid <= 20999:
        raise ValueError("Seuls les monstres créés par cet outil peuvent être supprimés.")
    sql = (f"DELETE FROM monster_spawns WHERE MonsterId={mid} AND Id>=9000000;\n"
           f"DELETE FROM monsters WHERE Id={mid} AND Id BETWEEN 20000 AND 20999;\n")
    mysql(sql)
    os.remove(os.path.join(FICHES, m["fiche"]))
    return {"ok": True, "sql": sql}


ACTIONS_REPONSE = {"fermer": "None", "suite": "ContinueDialog", "objet": "AddItem", "kamas": "AddKamas",
                   "teleport": "Teleport", "banque": "OpenBank"}


def pnjs_crees():
    res = []
    if not os.path.isdir(FICHES):
        return res
    for f in sorted(os.listdir(FICHES)):
        if f.startswith("pnj-") and f.endswith(".json"):
            try:
                d = json.load(open(os.path.join(FICHES, f), encoding="utf-8"))
                for pj in d.get("pnjs", []):
                    res.append(dict(pj, fiche=f))
            except Exception:
                pass
    return res


def lire_pnj(nid):
    for pj in pnjs_crees():
        if int(pj["id"]) == int(nid):
            page = dict(pj.get("page") or {})
            page.update(id=pj["id"], poses=pj.get("poses", []))
            page["boutique_infos"] = [membre_info(g) for g in page.get("boutique", [])]
            return page
    raise ValueError("PNJ inconnu de l'outil.")


def creer_pnj(page):
    nom = (page.get("nom") or "").strip()
    if not nom:
        raise ValueError("Donne un nom au PNJ.")
    if not (page.get("look_client") or "").startswith("{"):
        raise ValueError("Choisis une apparence.")
    parle, vend = bool(page.get("parle")), bool(page.get("boutique"))
    if not parle and not vend:
        raise ValueError("Le PNJ doit parler, vendre, ou les deux.")
    if parle and not (page.get("accueil") or "").strip():
        raise ValueError("Écris le message d'accueil.")
    if jeu_ouvert():
        raise ValueError("Ferme complètement le jeu avant.")
    existants = pnjs_crees()
    ancien = next((x for x in existants if int(x["id"]) == int(page.get("id") or 0)), None)
    if page.get("id") and not ancien:
        raise ValueError("PNJ inconnu de l'outil.")
    nid = int(ancien["id"]) if ancien else id_libre(D["npcs_ids"] | {int(x["id"]) for x in existants}, 8000, 8999)
    # identifiants de messages / réponses / poses : on reprend ceux du PNJ, puis on en alloue des neufs
    pris = set()
    for x in existants:
        for m in x.get("messages", []):
            pris.add(int(m["id"]))
            pris.update(int(r["id"]) for r in m.get("reponses", []))
        pris.update(int(po["spawn"]) for po in x.get("poses", []))
    reserve_msg = [int(m["id"]) for m in (ancien or {}).get("messages", [])]
    reserve_rep = [int(r["id"]) for m in (ancien or {}).get("messages", []) for r in m.get("reponses", [])]

    def neuf(reserve):
        if reserve:
            return reserve.pop(0)
        n = 9000001
        while n in pris:
            n += 1
        pris.add(n)
        return n

    messages = []
    if parle:
        premier = {"id": neuf(reserve_msg), "texte": page["accueil"].strip(), "reponses": []}
        messages.append(premier)
        for r in page.get("reponses", []):
            texte = (r.get("texte") or "").strip()
            if not texte:
                continue
            genre = r.get("action") or "fermer"
            if genre not in ACTIONS_REPONSE:
                raise ValueError(f"Action de réponse inconnue : {genre}")
            rep_ = {"id": neuf(reserve_rep), "texte": texte, "action": ACTIONS_REPONSE[genre], "p1": "", "p2": ""}
            if genre == "suite":
                suite = (r.get("suite") or "").strip()
                if not suite:
                    raise ValueError(f"Réponse « {texte} » : écris le message qui suit.")
                m2 = {"id": neuf(reserve_msg), "texte": suite,
                      "reponses": [{"id": neuf(reserve_rep), "texte": (r.get("fin") or "Au revoir.").strip(), "action": "None"}]}
                messages.append(m2)
                rep_["p1"] = str(m2["id"])
            elif genre == "objet":
                gid = int(r.get("p1") or 0)
                if gid not in D["items_ids"] and not fiche_de(gid):
                    raise ValueError(f"Réponse « {texte} » : objet {gid} inconnu.")
                rep_["p1"], rep_["p2"] = str(gid), str(max(1, int(r.get("p2") or 1)))
            elif genre == "kamas":
                rep_["p1"] = str(max(1, int(r.get("p1") or 0)))
            elif genre == "teleport":
                rep_["p1"], rep_["p2"] = str(int(r.get("p1") or 0)), str(int(r.get("p2") or 0))
                if int(rep_["p1"]) <= 0:
                    raise ValueError(f"Réponse « {texte} » : donne l'identifiant de la carte.")
            premier["reponses"].append(rep_)
        if not premier["reponses"]:
            premier["reponses"].append({"id": neuf(reserve_rep), "texte": "Au revoir.", "action": "None"})
    boutique = []
    for g in page.get("boutique", []) if vend else []:
        if int(g) not in boutique:
            boutique.append(int(g))
    # pose
    pose_page = page.get("pose") or {}
    carte, cellule = int(pose_page.get("map") or 0), int(pose_page.get("cell") or 0)
    if carte <= 0 or not 0 <= cellule <= 559:
        raise ValueError("Pose : donne la carte et la cellule (0 à 559). En jeu : .map et .cell, ou choisis un personnage.")
    vieille = ((ancien or {}).get("poses") or [None])[0]
    pose = {"spawn": vieille["spawn"] if vieille else neuf([]), "map": carte, "cell": cellule,
            "direction": pose_page.get("direction") or "DIRECTION_SOUTH_EAST"}
    pose["deplacer"] = not vieille or (vieille["map"], vieille["cell"], vieille.get("direction")) != (carte, cellule, pose["direction"])
    pj = {"id": nid, "nom": nom, "sexe": int(page.get("sexe") or 0), "look_client": page["look_client"],
          "look_serveur": page.get("look_serveur") or page["look_client"], "messages": messages, "boutique": boutique,
          "jeton": 0, "poses": [pose],
          "page": {k: page.get(k) for k in ("nom", "sexe", "look_client", "look_serveur", "look_nom", "parle", "accueil",
                                           "reponses", "boutique", "pose")}}
    fiche = {"effets_maison": [], "objets": [], "pnjs": [pj]}
    os.makedirs(FICHES, exist_ok=True)
    if ancien:
        os.remove(os.path.join(FICHES, ancien["fiche"]))
    slug = re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-") or "pnj"
    path = os.path.join(FICHES, f"pnj-{slug}-{nid}.json")
    json.dump(fiche, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    JOURNAL.update(lignes=[], en_cours=True, fini=False, gid=nid)
    log(f"==> fiche : {path}")
    threading.Thread(target=_lancer_pnj, args=(path, nid, pose), daemon=True).start()
    D["npcs_ids"].add(nid)
    return nid


def _lancer_pnj(path, nid, pose):
    log(f"==> PNJ {nid} : carte {pose['map']}, cellule {pose['cell']}. Une fois le World revenu : .gotomap {pose['map']}")
    log(f"    Pour le déplacer là où tu te tiens : .mvnpc {pose['spawn']}")
    _lancer(path, nid, True, set(), None)


def supprimer_pnj(nid):
    nid = int(nid)
    pj = next((x for x in pnjs_crees() if int(x["id"]) == nid), None)
    if not pj or not 8000 <= nid <= 8999:
        raise ValueError("Seuls les PNJ créés par cet outil peuvent être supprimés.")
    spawns = [int(po["spawn"]) for po in pj.get("poses", []) if int(po["spawn"]) >= 9000000]
    sql = ""
    if spawns:
        liste = ",".join(map(str, spawns))
        sql += f"DELETE FROM npc_replies WHERE NpcSpawnId IN ({liste}) AND Id>=9000000;\n"
        sql += f"DELETE FROM npc_actions WHERE NpcSpawnId IN ({liste}) AND Id>=9000000;\n"
        sql += f"DELETE FROM npc_spawns WHERE Id IN ({liste}) AND Id>=9000000;\n"
    sql += f"DELETE FROM npcs WHERE Id={nid} AND Id BETWEEN 8000 AND 8999;\n"
    mysql(sql)
    os.remove(os.path.join(FICHES, pj["fiche"]))
    return {"ok": True, "sql": sql}


def personnages():
    out = []
    for ligne in mysql("SELECT Name, MapId, CellId, Direction FROM characters ORDER BY Name;").splitlines()[1:]:
        nom, carte, cellule, direction = ligne.split("\t")
        out.append({"nom": nom, "map": int(carte), "cell": int(cellule), "direction": direction})
    return out


def mysql(sql):
    r = subprocess.run(["docker", "exec", "-i", "giny-mysql", "sh", "-c",
                        'mysql --default-character-set=utf8mb4 -uroot -p"$MYSQL_ROOT_PASSWORD" -D giny_world'],
                       input=sql.encode("utf-8"), capture_output=True)
    err = r.stderr.decode(errors="replace").replace(
        "mysql: [Warning] Using a password on the command line interface can be insecure.\n", "").strip()
    if r.returncode != 0:
        raise ValueError(err or "erreur MySQL")
    return r.stdout.decode(errors="replace")


def supprimer(gid):
    """Retire de la base un objet créé ici (id >= 32200, fiche présente). Le client garde
    l'entrée d2o, inoffensive : elle sera écrasée si l'id est réutilisé."""
    gid = int(gid)
    trouve = fiche_de(gid)
    if not trouve or gid < 32200:
        raise ValueError("Seuls les objets créés par cet outil peuvent être supprimés.")
    if jeu_ouvert():
        raise ValueError("Ferme le jeu avant (l'objet doit d'abord être retiré des inventaires : .videinv).")
    fiche, f = trouve
    ids_maison = [int(e["id"]) for e in fiche.get("effets_maison", []) if 3100 <= int(e["id"]) <= 3999]
    sql = f"DELETE FROM items WHERE Id={gid} AND Id>=32200;\n"
    gout = int(((fiche["objets"][0].get("bonbon")) or {}).get("gout") or 0)
    if gout >= 32200:
        sql += f"DELETE FROM items WHERE Id={gout} AND Id>=32200;\n"
    if ids_maison:
        sql += f"DELETE FROM effects WHERE Id IN ({','.join(map(str, ids_maison))}) AND Id BETWEEN 3100 AND 3999;\n"
    mysql(sql)
    os.remove(os.path.join(FICHES, f))
    return {"ok": True, "sql": sql}


def preparer_prod(gid):
    """Copie fiche + SQL + icône dans un dossier transfert/, avec un LISEZ-MOI. Rien n'est déployé."""
    gid = int(gid)
    trouve = fiche_de(gid)
    if not trouve:
        raise ValueError("Objet inconnu de l'outil.")
    fiche, f = trouve
    o = fiche["objets"][0]
    slug = os.path.splitext(f)[0]
    lot = os.path.join(TRANSFERT, f"objet-custom-{slug}-{datetime.datetime.now():%Y%m%d}")
    os.makedirs(lot, exist_ok=True)
    fiche2 = json.loads(json.dumps(fiche))
    if o.get("icone_png"):
        shutil.copy2(o["icone_png"], os.path.join(lot, os.path.basename(o["icone_png"])))
        fiche2["objets"][0]["icone_png"] = os.path.basename(o["icone_png"])
    json.dump(fiche2, open(os.path.join(lot, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    sqlp = os.path.join(FICHES, slug + ".sql")
    if os.path.exists(sqlp):
        shutil.copy2(sqlp, os.path.join(lot, "objet.sql"))
    reboot = "oui, reboot du World nécessaire (geste de Nykaro, avec annonce et sauvegarde)" if fiche.get("effets_maison") else "non, `.items` suffit après le SQL"
    open(os.path.join(lot, "LISEZ-MOI.md"), "w", encoding="utf-8").write(
        f"# Objet custom « {o['nom']} » (id {gid}) — lot préparé le {datetime.datetime.now():%d/%m/%Y}\n\n"
        "Préparé par l'outil creer-objet (alterya-doc/outils/creer-objet). **Rien n'est déployé** : ce dossier\n"
        "contient ce qu'il faut pour rejouer la création sur la production.\n\n"
        "- `fiche.json` : la fiche (client). À appliquer sur le client de la VM avec creer-objet.py\n"
        "  (`--client <dossier client VM>`), puis republier le client signé (Items.d2o, Effects.d2o, i18n_fr.d2i,\n"
        "  bitmap0_1.d2p, vector0_1.d2p).\n"
        "- `objet.sql` : les lignes `items` / `effects` pour la base giny_world de la VM.\n"
        f"- Effet maison présent : {reboot}.\n\n"
        "Procédure complète : compétence procedure-ticket-de-bout-en-bout ; un lot de greffe `deployer.sh` reste à écrire.\n")
    return {"ok": True, "dossier": lot}


SQUELETTES = os.path.join(HERE, "squelettes")
BONES_PRIS = {}


def bones_pris():
    """Tous les numéros de squelettes déjà présents dans le client (lu une fois)."""
    if not BONES_PRIS:
        pps = charger_module("pps", os.path.join(CLIENT_LIB, "patch-pet-sprites.py"))
        for nom in pps.existing_bones(os.path.join(CLIENT, "content", "gfx", "sprites")):
            BONES_PRIS[int(nom[:-4])] = True
    return BONES_PRIS


def installer_squelette(nom, data_b64, bones=0):
    """Pose un .swl (squelette animé fabriqué ailleurs) dans le client, sous un numéro libre ou imposé."""
    blob = base64.b64decode(data_b64)
    if blob[0:1] != b"L":
        raise ValueError("Ce fichier n'est pas un squelette .swl (marqueur « L » absent).")
    if jeu_ouvert():
        raise ValueError("Ferme complètement le jeu : les archives de squelettes sont verrouillées.")
    pris = bones_pris()
    bones = int(bones or 0)
    os.makedirs(SQUELETTES, exist_ok=True)
    deja_a_nous = {int(f[:-4]) for f in os.listdir(SQUELETTES) if f.endswith(".swl") and f[:-4].isdigit()}
    if bones:
        if bones in pris and bones not in deja_a_nous:
            raise ValueError(f"Le squelette {bones} existe déjà dans le jeu : choisis un autre numéro.")
    else:
        bones = id_libre(set(pris) | deja_a_nous, 40000, 49999)
    open(os.path.join(SQUELETTES, f"{bones}.swl"), "wb").write(blob)
    tmp = os.path.join(SQUELETTES, "_pose")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    shutil.copy2(os.path.join(SQUELETTES, f"{bones}.swl"), os.path.join(tmp, f"{bones}.swl"))
    r = subprocess.run([sys.executable, os.path.join(CLIENT_LIB, "patch-pet-sprites.py"), CLIENT, tmp],
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0:
        raise ValueError((r.stdout + r.stderr).strip()[-400:])
    pris[bones] = True
    return {"bones": bones, "look": "{%d|||100}" % bones, "nom": os.path.splitext(nom)[0], "journal": r.stdout.strip()}


def convertir_image(nom, data_b64):
    from PIL import Image
    img = Image.open(io.BytesIO(base64.b64decode(data_b64))).convert("RGBA")
    w, h = img.size
    c = min(w, h)
    img = img.crop(((w - c) // 2, (h - c) // 2, (w - c) // 2 + c, (h - c) // 2 + c))
    if c > 512:
        img = img.resize((512, 512), Image.LANCZOS)
    os.makedirs(ICONES, exist_ok=True)
    base = re.sub(r"[^a-z0-9]+", "-", os.path.splitext(nom)[0].lower()).strip("-") or "icone"
    out = f"{base}-{int(time.time())}.png"
    img.save(os.path.join(ICONES, out), "PNG", optimize=True)
    return out


def catalogue(qs):
    q = (qs.get("q") or [""])[0].strip().lower()
    types = [int(t) for t in (qs.get("types") or [""])[0].split(",") if t.strip().isdigit()]
    effets = [int(x) for x in (qs.get("effet") or [""])[0].split(",") if x.strip().isdigit()]
    page = int((qs.get("page") or ["0"])[0] or 0)
    hits = [o for o in D["catalogue"]
            if (not q or q in o["cle"]) and (not types or o["type"] in types) and all(e in o["effets"] for e in effets)]
    if q:
        hits.sort(key=lambda o: (not o["cle"].startswith(q), o["cle"]))
    n = 60
    return {"total": len(hits), "page": page,
            "objets": [{k: o[k] for k in ("id", "nom", "type", "niveau", "icone", "panoplie")} for o in hits[page * n:(page + 1) * n]]}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _bytes(self, data, ctype, cache="no-store"):
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.end_headers()
        self.wfile.write(data)

    def _file(self, path, ctype):
        if not os.path.isfile(path):
            self.send_response(404); self.end_headers(); return
        self._bytes(open(path, "rb").read(), ctype)

    def do_GET(self):
        p = self.path.split("?")[0]
        qs = parse_qs(self.path.split("?")[1]) if "?" in self.path else {}
        if p in ("/", "/index.html"):
            return self._file(os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
        if p == "/categories.js":
            return self._file(os.path.join(HERE, "categories.js"), "text/javascript; charset=utf-8")
        if p.startswith("/icones/"):
            return self._file(os.path.join(ICONES, os.path.basename(p)), "image/png")
        if p.startswith("/icone-jeu/"):
            png = icones_jeu().get(os.path.basename(p).replace(".png", ""))
            if not png:
                self.send_response(404); self.end_headers(); return
            return self._bytes(png, "image/png", "max-age=86400")
        if p == "/api/donnees":
            return self._json(200, {"effets": D["effets"], "groupes": D["groupes"], "usages": D["usages"],
                                    "titres": D["titres"], "emotes": D["emotes"],
                                    "monstres": [{"id": x["id"], "nom": x["nom"], "source": x["source"], "zones": len(x.get("zones", [])),
                                                  "vie_pct": x.get("vie_pct", 100)} for x in monstres_crees()],
                                    "pnjs": [{"id": x["id"], "nom": x["nom"], "parle": bool(x.get("messages")),
                                              "vend": len(x.get("boutique", [])), "poses": x.get("poses", [])} for x in pnjs_crees()],
                                    "panoplies": panoplies_creees(),
                                    "types": [{"id": k, "nom": v} for k, v in sorted(D["types"].items(), key=lambda x: x[1])],
                                    "objets": objets_crees(), "jeu_ouvert": jeu_ouvert(), "en_cours": JOURNAL["en_cours"]})
        if p == "/api/catalogue":
            return self._json(200, catalogue(qs))
        if p == "/api/journal":
            return self._json(200, JOURNAL)
        if p == "/api/sous-zones":
            q = (qs.get("q") or [""])[0].strip().lower()
            hits = [z for z in D["sous_zones"] if not q or q in z["cle"]]
            return self._json(200, [{k: z[k] for k in ("id", "nom", "zone", "niveau")} for z in hits[:50]])
        if p == "/api/sorts":
            return self._json(200, {"sorts": sorts_crees(),
                                    "zones": ZONES_SORT})
        if p.startswith("/api/monstre/"):
            try:
                return self._json(200, lire_monstre(int(p.rsplit("/", 1)[1])))
            except Exception as ex:
                return self._json(400, {"erreur": str(ex)})
        if p == "/api/apparences-pnj":
            q = (qs.get("q") or [""])[0].strip().lower()
            hits = [a for a in D["apparences_pnj"] if not q or q in a["cle"]]
            if q:
                hits.sort(key=lambda a: (not a["cle"].startswith(q), a["source"] != "PNJ", a["cle"]))
            return self._json(200, {"total": len(hits), "apparences": [{k: a[k] for k in a if k != "cle"} for a in hits[:60]]})
        if p == "/api/personnages":
            try:
                return self._json(200, personnages())
            except Exception as ex:
                return self._json(400, {"erreur": str(ex)})
        if p.startswith("/api/pnj/"):
            try:
                return self._json(200, lire_pnj(int(p.rsplit("/", 1)[1])))
            except Exception as ex:
                return self._json(400, {"erreur": str(ex)})
        if p == "/api/apparences":
            q = (qs.get("q") or [""])[0].strip().lower()
            genre = (qs.get("genre") or ["familier"])[0]
            # un montilier doit être un squelette fait pour être monté : on ne propose que les montiliers existants
            sources = ("montilier",) if genre == "montilier" else ("monstre", "familier")
            hits = [a for a in D["apparences"] if a["source"] in sources and (not q or q in a["cle"])]
            if q:
                hits.sort(key=lambda a: (not a["cle"].startswith(q), a["cle"]))
            return self._json(200, {"total": len(hits), "apparences": [{k: a[k] for k in ("source", "id", "nom", "look", "niveau", "boss")} for a in hits[:60]]})
        if p == "/api/panoplies-jeu":
            q = (qs.get("q") or [""])[0].strip().lower()
            hits = [st for st in D["sets"] if not q or q in st["cle"]]
            if q:
                hits.sort(key=lambda st: (not st["cle"].startswith(q), st["cle"]))
            page = int((qs.get("page") or ["0"])[0] or 0)
            out = []
            for st in hits[page * 40:(page + 1) * 40]:
                pieces = [D["par_id"].get(g) for g in st.get("items", [])]
                pieces = [x for x in pieces if x]
                out.append({"id": st["id"], "nom": st["nom"], "nb": st["nb"],
                            "niveau": max([x["niveau"] for x in pieces] or [0]),
                            "icones": [x["icone"] for x in pieces[:8]]})
            return self._json(200, {"total": len(hits), "page": page, "panoplies": out})
        if p.startswith("/api/panoplie/"):
            try:
                return self._json(200, lire_panoplie(int(p.rsplit("/", 1)[1])))
            except Exception as ex:
                return self._json(400, {"erreur": str(ex)})
        if p.startswith("/api/membre/"):
            return self._json(200, membre_info(int(p.rsplit("/", 1)[1])))
        if p.startswith("/api/objet/"):
            try:
                return self._json(200, lire_objet(int(p.rsplit("/", 1)[1])))
            except Exception as ex:
                return self._json(400, {"erreur": str(ex)})
        self.send_response(404); self.end_headers()

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
            if self.path == "/api/image":
                out = convertir_image(body.get("nom") or "icone.png", body["data"])
                return self._json(200, {"fichier": out, "url": f"/icones/{out}"})
            if self.path == "/api/monstre":
                with LOCK:
                    if JOURNAL["en_cours"]:
                        raise ValueError("Une création est déjà en cours.")
                    return self._json(200, {"mid": creer_monstre(body)})
            if self.path == "/api/sort":
                with LOCK:
                    if JOURNAL["en_cours"]:
                        raise ValueError("Une création est déjà en cours.")
                    return self._json(200, {"sid": creer_sort(body)})
            if self.path == "/api/supprimer-monstre":
                return self._json(200, supprimer_monstre(body["id"]))
            if self.path == "/api/pnj":
                with LOCK:
                    if JOURNAL["en_cours"]:
                        raise ValueError("Une création est déjà en cours.")
                    return self._json(200, {"nid": creer_pnj(body)})
            if self.path == "/api/supprimer-pnj":
                return self._json(200, supprimer_pnj(body["id"]))
            if self.path == "/api/squelette":
                return self._json(200, installer_squelette(body.get("nom") or "squelette.swl", body["data"], body.get("bones")))
            if self.path == "/api/creer":
                with LOCK:
                    if JOURNAL["en_cours"]:
                        raise ValueError("Une création est déjà en cours.")
                    return self._json(200, {"gid": creer(body)})
            if self.path == "/api/supprimer":
                return self._json(200, supprimer(body["id"]))
            if self.path == "/api/panoplie":
                with LOCK:
                    if JOURNAL["en_cours"]:
                        raise ValueError("Une création est déjà en cours.")
                    return self._json(200, {"sid": creer_panoplie(body)})
            if self.path == "/api/supprimer-panoplie":
                with LOCK:
                    if JOURNAL["en_cours"]:
                        raise ValueError("Une création est déjà en cours.")
                    return self._json(200, supprimer_panoplie(body["id"]))
            if self.path == "/api/prod":
                return self._json(200, preparer_prod(body["id"]))
            self.send_response(404); self.end_headers()
        except Exception as ex:
            return self._json(400, {"erreur": str(ex)})


def main():
    print("Chargement des données du client…")
    charger()
    print(f"==> http://127.0.0.1:{PORT}  ({len(D['effets'])} effets, {len(D['catalogue'])} objets)")
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Timer(0.7, lambda: webbrowser.open(f"http://127.0.0.1:{PORT}")).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
