#!/usr/bin/env python3
"""Créer des objets (stuff, anneaux, familiers…) et des effets maison sur Alteria.

    python creer-objet.py <fiche.json> [--client D:/OneAir-Local] [--sql] [--base] [--controle]

Une fiche JSON décrit des objets et, au besoin, des effets « inventés »
(un texte de ligne d'effet qui n'existe pas dans le jeu). L'outil fait tout :

  côté CLIENT (dossier du client, D:/OneAir-Local par défaut)
    - Items.d2o   : ajoute l'objet (copie d'un modèle existant + les champs
                    de la fiche), sans toucher aux objets existants.
    - Effects.d2o : ajoute les effets maison.
    - i18n_fr.d2i : ajoute le nom, la description et les textes d'effets.
    - icône       : si `icone_png` est donné, pose le PNG sous l'iconId dans
                    les archives d2p via client/patch-item-icons.py --add.
  côté SERVEUR
    - --sql  : écrit <fiche>.sql (INSERT dans `items` et `effects`).
    - --base : exécute ce SQL dans la réplique locale (docker giny-mysql).
               Ensuite `.items` en jeu recharge les objets sans reboot.
  --controle : ne modifie rien, montre ce qui serait fait.

Sauvegardes datées `.bak-creer-objet-<date>` à côté de chaque fichier client
au premier passage. Idempotent : un objet ou un effet déjà présent est sauté.

Fiche JSON :
{
  "effets_maison": [
    {"id": 3005, "texte": "+#1{~1~2 à }#2 cm de teub", "priorite": 7000}
  ],
  "objets": [
    {"id": 32500, "modele": 2469, "nom": "Gelano", "description": "…",
     "type": 9, "niveau": 60, "pods": 5, "prix": 6000, "icone": 9047,
     "icone_png": "mon-icone.png", "panoplie": -1,
     "effets": [[3005, 20], [128, 1], [111, 1]]}
  ]
}
`effets` : [idEffet, valeur] ou [idEffet, min, max] (fourchette).
`modele` : l'objet vanilla dont on recopie tout ce que la fiche ne précise pas.
Les ids d'objet doivent rester <= 32767 (le serveur route les GID en short).
Texte d'effet : #1 = min, #2 = max, {~1~2 à } = « à » seulement si fourchette.
"""
import datetime
import io as _io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
CLIENT_LIB = os.path.normpath(os.path.join(HERE, "..", "..", "..", "serveur-alteria", "oneair", "client"))
ONEAIR = os.path.normpath(os.path.join(CLIENT_LIB, ".."))
sys.path.insert(0, CLIENT_LIB)
import d2o  # noqa: E402
import d2i  # noqa: E402

I18N_ITEM_BASE = 983000000      # nom = base + 2*id, description = base + 2*id + 1
I18N_EFFECT_BASE = 983500000    # texte d'effet = base + idEffet
I18N_LIBRE = (984000000, 984999999)
I18N_NPC_BASE = 986000000       # nom de PNJ = base + idPnj
I18N_MSG_BASE = 986100000       # texte de message = base + (idMessage - 9000000)
I18N_REP_BASE = 986500000       # texte de réponse = base + (idRéponse - 9000000)
I18N_SPELL_BASE = 988000000     # nom du sort d'invocation = base + idSort ; description = base + 100000 + idSort
I18N_MONSTER_BASE = 987000000   # nom de monstre = base + idMonstre
I18N_SET_BASE = 985000000       # nom de panoplie = base + idPanoplie  # clés neuves quand un texte change (on ne réécrit jamais un texte)


def cle_texte(tr, texts, key, txt):
    """Clé à utiliser pour ce texte : la clé prévue si libre ou identique, sinon une clé neuve."""
    import random
    if tr(key) == txt:
        return key
    if tr(key) is None and key not in texts:
        texts[key] = txt
        return key
    while True:
        k = random.randint(*I18N_LIBRE)
        if tr(k) is None and k not in texts:
            texts[k] = txt
            return k
ITEM_EFFECT_CLASS = 3           # EffectInstanceDice dans Items.d2o
STAMP = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


# --- utilitaires ---------------------------------------------------------------

def backup(path):
    bak = f"{path}.bak-creer-objet-{STAMP}"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    return bak


def write_atomic(path, blob):
    with open(path + ".tmp", "wb") as fh:
        fh.write(blob)
    try:
        os.replace(path + ".tmp", path)
    except PermissionError:
        try:
            os.remove(path + ".tmp")
        except OSError:
            pass
        raise SystemExit(f"!! {os.path.basename(path)} est verrouillé : FERME LE CLIENT DOFUS puis relance. "
                         "Rien n'a été abîmé (l'ancien fichier est intact).")


def _write_value(out, type_id, value, classes):
    if isinstance(type_id, tuple):
        out += struct.pack(">i", len(value))
        for item in value:
            out = _write_value(out, type_id[1], item, classes)
        return out
    if type_id in (-1, -5):
        return out + struct.pack(">i", int(value))
    if type_id == -2:
        return out + bytes([1 if value else 0])
    if type_id == -3:
        raw = value.encode("utf-8")
        return out + struct.pack(">H", len(raw)) + raw
    if type_id == -4:
        return out + struct.pack(">d", float(value))
    if type_id == -6:
        return out + struct.pack(">I", int(value))
    if value is None:
        return out + struct.pack(">i", -1431655766)  # NULL_IDENTIFIER
    cid = value["_cid"]
    _, fields = classes[cid]
    out += struct.pack(">i", cid)
    for name, ftype in fields:
        out = _write_value(out, ftype, value[name], classes)
    return out


def serialize(class_id, fields, values, classes):
    out = struct.pack(">i", class_id)
    for name, ftype in fields:
        out = _write_value(out, ftype, values[name], classes)
    return bytes(out)


def read_with_cids(data, index, classes, key):
    """Lecture qui annote chaque sous-objet de son _cid (nécessaire pour réécrire)."""
    reader = d2o.Reader(data, index[key])
    cid = reader.int()
    _, fields = classes[cid]

    def rv(type_id):
        if isinstance(type_id, tuple):
            n = reader.int()
            return [rv(type_id[1]) for _ in range(n)]
        if type_id in (-1, -5):
            return reader.int()
        if type_id == -2:
            return reader.bool()
        if type_id == -3:
            return reader.utf()
        if type_id == -4:
            return reader.double()
        if type_id == -6:
            return reader.uint()
        sub = reader.int()
        if sub == -1431655766:
            return None
        _, sfields = classes[sub]
        obj = {"_cid": sub}
        for n, t in sfields:
            obj[n] = rv(t)
        return obj

    values = {}
    for name, ftype in fields:
        values[name] = rv(ftype)
    return cid, fields, values


def d2o_append(path, new_objects, classes_hint=None):
    """Ajoute des objets sérialisés en fin de zone objets et étend l'index.
    Une clé déjà présente est REMPLACÉE : son entrée d'index pointe vers la nouvelle
    version (l'ancienne reste dans le fichier, orpheline et inoffensive)."""
    with open(path, "rb") as fh:
        data = fh.read()
    index_offset = struct.unpack(">i", data[3:7])[0]
    r = d2o.Reader(data, index_offset)
    old_len = r.int()
    index_end = index_offset + 4 + old_len

    new_bytes = b""
    entries = {}
    for key, blob in new_objects:
        entries[key] = index_offset + len(new_bytes)
        new_bytes += blob

    old_index = bytearray(data[index_offset + 4:index_end])
    ajoutes = dict(entries)
    for pos in range(0, len(old_index), 8):
        key = struct.unpack(">i", old_index[pos:pos + 4])[0]
        if key in ajoutes:
            struct.pack_into(">i", old_index, pos + 4, ajoutes.pop(key))

    out = bytearray()
    out += b"D2O" + struct.pack(">i", index_offset + len(new_bytes))
    out += data[7:index_offset]
    out += new_bytes
    out += struct.pack(">i", old_len + 8 * len(ajoutes))
    out += old_index
    for key, off in ajoutes.items():
        out += struct.pack(">ii", key, off)
    out += data[index_end:]
    write_atomic(path, out)


def d2i_append(path, texts):
    """Ajoute des clés i18n (clé -> texte). Refuse d'écraser une clé existante."""
    with open(path, "rb") as fh:
        data = fh.read()
    index_ptr = struct.unpack(">i", data[0:4])[0]
    r = d2o.Reader(data, index_ptr)
    index_len = r.int()
    entries_start = r.o
    index_end = r.o + index_len

    new_texts = b""
    new_index = b""
    for key, value in sorted(texts.items()):
        pointer = index_ptr + len(new_texts)
        raw = value.encode("utf-8")
        new_texts += struct.pack(">H", len(raw)) + raw
        if any(ord(c) > 127 for c in value):
            un_ptr = index_ptr + len(new_texts)
            un = unicodedata.normalize("NFD", value.lower()).encode("ascii", "ignore")
            new_texts += struct.pack(">H", len(un)) + un
            new_index += struct.pack(">ib ii", key, 1, pointer, un_ptr)
        else:
            new_index += struct.pack(">ib i", key, 0, pointer)

    r2 = d2o.Reader(data, index_end)
    name_len = r2.int()
    r2.o += name_len
    id_len_pos = r2.o
    id_len = r2.int()
    id_end = r2.o + id_len
    new_ids = b"".join(struct.pack(">i", k) for k in sorted(texts))

    out = bytearray()
    out += struct.pack(">i", index_ptr + len(new_texts))
    out += data[4:index_ptr]
    out += new_texts
    out += struct.pack(">i", index_len + len(new_index))
    out += data[entries_start:index_end]
    out += new_index
    out += data[index_end:id_len_pos]
    out += struct.pack(">i", id_len + len(new_ids))
    out += data[id_len_pos + 4:id_end]
    out += new_ids
    out += data[id_end:]
    write_atomic(path, out)


def varint(n):
    out = b""
    n = int(n)
    if n < 0:
        raise SystemExit(f"!! valeur négative ({n}) : le serveur refuse un effet négatif. "
                         "Mets le signe dans le texte (« -#1 cm ») et une valeur positive.")
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out += bytes([b | 0x80])
        else:
            return out + bytes([b])


def effects_blob(effects):
    """Blob protobuf-net de EffectCollection : liste d'EffectDice {Min, Max}, EffectId.
    Même forme que les objets vivants de la base (Gelano : 0A11 1202 1001 086F …)."""
    blob = b""
    for eff in effects:
        eid, vmin = eff[0], eff[1]
        vmax = eff[2] if len(eff) == 3 else 0
        # Effets « à valeur unique » : la valeur vit dans le champ Value (5) et
        # non dans Min (2). 811 = combats restants d'un familier ; 2875 =
        # « apprendre un sort oubliable », l'effet des certificats d'altéré,
        # dont la valeur est l'id du sort d'invocation (relevé sur l'item
        # 28816 : 1204 28F1CF01 08BB16, soit champ 5 = 26609, effet = 2875).
        if int(eid) in (811, 2875):
            sub = b"\x28" + varint(vmin)
        else:
            sub = b"\x10" + varint(vmin)
            if vmax:
                sub += b"\x18" + varint(vmax)
        body = b"\x12" + varint(len(sub)) + sub + b"\x08" + varint(eid)
        blob += b"\x0a" + varint(len(body)) + body
    return blob


# --- sorts de combat -------------------------------------------------------

ZONE_POINT = "P1"       # une cible seule ; « C2 » = cercle de 2, etc.

# Zones qui ne touchent QUE la case visée. Au-delà, le sort est un sort de
# zone : exiger un combattant sur la case visée le rendrait inutilisable.
ZONES_PONCTUELLES = {"P", "P1"}


def _tag(numero, fil):
    return varint((numero << 3) | fil)


def _pb_entier(numero, valeur):
    return _tag(numero, 0) + varint(valeur)


def _pb_texte(numero, valeur):
    brut = valeur.encode("utf-8")
    return _tag(numero, 2) + varint(len(brut)) + brut


def sort_effet_blob(effet, zone_du_sort):
    """UN effet de sort, encodé comme `spell_levels.Effects` l'attend.

    ⚠️ LE PIÈGE DU FORMAT : Min, Max et Value ne sont PAS à la racine de
    l'effet. protobuf-net encode l'héritage (Effect → EffectInteger →
    EffectDice) en IMBRIQUANT les champs de la sous-classe dans le champ 2.
    Lu à plat, un blob donne « champ 2 de 4 octets » là où on attend un
    entier, et tout le reste se décale.

        champ  1  EffectId
        champ  2  la SOUS-CLASSE : {2 = Min, 3 = Max, 5 = Value}
        champ  6  Order
        champ  8  TargetMask  (« A » = la cible)
        champ  9  Duration
        champ 15  RawTriggers (« I » = immédiat)
        champ 16  Dispellable
        champ 17  RawZone
    """
    zone = effet.get("zone", zone_du_sort)
    if not zone:
        raise SystemExit(
            "!! effet %s sans zone. `ZoneManager.BuildZone` rend null sur une "
            "zone vide et `GetAffectedCells()` la déréférence aussitôt : le "
            "sort part, et NI animation NI dégât n'arrivent, sans la moindre "
            "erreur à l'écran. Mets \"zone\": \"P1\" (cible seule) ou "
            "\"C2\" (cercle de 2)." % effet.get("id"))

    sous = b""
    if effet.get("min") is not None:
        sous += _pb_entier(2, effet["min"])
    if effet.get("max") is not None:
        sous += _pb_entier(3, effet["max"])
    if effet.get("valeur") is not None:
        sous += _pb_entier(5, effet["valeur"])

    corps = _tag(2, 2) + varint(len(sous)) + sous
    corps += _pb_entier(1, int(effet["id"]))
    if effet.get("ordre"):
        corps += _pb_entier(6, int(effet["ordre"]))
    if effet.get("duree"):
        corps += _pb_entier(9, int(effet["duree"]))
    corps += _pb_texte(8, effet.get("cible", "A"))
    corps += _pb_texte(15, effet.get("declencheurs", "I"))
    if effet.get("dissipable", 1):
        corps += _pb_entier(16, 1)
    corps += _pb_texte(17, zone)
    return _tag(1, 2) + varint(len(corps)) + corps


def _effets_client(effets, sort, zone_du_sort, cid_effet):
    """Les effets tels que `SpellLevels.d2o` les decrit, pour l'infobulle.

    `diceNum`/`diceSide` sont le Min et le Max du serveur ; `value` est le
    champ Value. `_cid` est l'identifiant de CLASSE de l'objet imbrique : sans
    lui, `serialize` ne sait pas quoi ecrire -- on le releve sur un effet du
    donneur plutot que de le coder en dur, il depend du fichier.
    """
    sortie = []
    for rang, e in enumerate(effets):
        zone = e.get("zone", zone_du_sort)
        if not zone:
            sort_effet_blob(e, zone_du_sort)   # rend l'explication complète
        sortie.append({
            "_cid": cid_effet, "baseEffectId": 0, "delay": 0,
            "diceNum": int(e.get("min") or 0), "diceSide": int(e.get("max") or 0),
            "dispellable": int(e.get("dissipable", 1)), "duration": int(e.get("duree") or 0),
            "effectElement": -1, "effectId": int(e["id"]),
            "effectUid": 990000000 + sort * 100 + rang,
            "forClientOnly": False, "group": 0, "order": int(e.get("ordre") or 0),
            "random": 0.0, "rawZone": zone, "spellId": sort,
            "targetId": 0, "targetMask": e.get("cible", "A"),
            "triggers": e.get("declencheurs", "I"),
            "value": int(e.get("valeur") or 0),
            "visibleInBuffUi": True, "visibleInFightLog": True,
            "visibleInTooltip": True, "visibleOnTerrain": True})
    return sortie


def sort_effets_blob(effets, zone_du_sort):
    return b"".join(sort_effet_blob(e, zone_du_sort) for e in effets)


# Macula (sort 27198, rang 1), relevé en base : l'étalon de l'encodeur.
_MACULA_NORMAL = "0A171204100F18110886164201417A01498001018A01024332"
_MACULA_CRITIQUE = "0A171202101208861630014201417A01498001018A01024332"


def controler_encodeur_de_sorts():
    """Reproduit un sort d'Ankama à l'octet près, sinon on n'écrit rien.

    Le format n'est documenté nulle part : il a été relevé dans le code de
    Giny puis confirmé ainsi. Si un jour il bouge, ce contrôle le dira AVANT
    qu'on ait écrit des effets illisibles en base.
    """
    normal = sort_effets_blob([{"id": 2822, "min": 15, "max": 17}], "C2")
    crit = sort_effets_blob([{"id": 2822, "min": 18, "ordre": 1}], "C2")
    for nom, produit, attendu in (("normal", normal, _MACULA_NORMAL),
                                  ("critique", crit, _MACULA_CRITIQUE)):
        if produit.hex().upper() != attendu:
            raise SystemExit(os.linesep.join([
                "!! l'encodeur d'effets de sort ne reproduit plus Macula (%s)." % nom,
                "   attendu : " + attendu.lower(),
                "   produit : " + produit.hex(),
                "   Le format a changé : ne rien écrire avant d'avoir compris."]))


def pb_lire(blob):
    """Message protobuf -> liste [numéro de champ, type de fil, valeur, octets bruts]. L'ordre est conservé."""
    out, pos = [], 0
    while pos < len(blob):
        debut = pos
        cle = 0
        dec = 0
        while True:
            b = blob[pos]; pos += 1
            cle |= (b & 0x7F) << dec; dec += 7
            if not b & 0x80:
                break
        champ, fil = cle >> 3, cle & 7
        if fil == 0:
            v = 0; dec = 0
            while True:
                b = blob[pos]; pos += 1
                v |= (b & 0x7F) << dec; dec += 7
                if not b & 0x80:
                    break
        elif fil == 1:
            v = blob[pos:pos + 8]; pos += 8
        elif fil == 2:
            n = 0; dec = 0
            while True:
                b = blob[pos]; pos += 1
                n |= (b & 0x7F) << dec; dec += 7
                if not b & 0x80:
                    break
            v = blob[pos:pos + n]; pos += n
        elif fil == 5:
            v = blob[pos:pos + 4]; pos += 4
        else:
            raise SystemExit(f"!! protobuf : type de fil {fil} inattendu")
        out.append([champ, fil, v, blob[debut:pos]])
    return out


def pb_ecrire(champs):
    """Réécrit un message : un champ dont les octets bruts sont gardés (4e élément) est recopié tel quel."""
    out = b""
    for champ, fil, v, brut in champs:
        if brut is not None:
            out += brut
            continue
        out += varint((champ << 3) | fil)
        if fil == 0:
            out += varint(v)
        elif fil == 2:
            out += varint(len(v)) + v
        else:
            out += v
    return out


COLONNES_MONSTRE = ["Race", "UseSummonSlot", "UseBombSlot", "CanPlay", "CanTackle", "IsBoss", "IsMiniBoss", "CanBePushed",
                    "CanBeCarried", "CanUsePortal", "CanSwitchPosition", "MinDroppedKamas", "MaxDroppedKamas"]


def base_lire(requete):
    """Lit la base locale (docker giny-mysql). Rend les lignes, colonnes séparées par des tabulations."""
    r = subprocess.run(["docker", "exec", "-i", "giny-mysql", "sh", "-c",
                        'mysql -N --default-character-set=utf8mb4 -uroot -p"$MYSQL_ROOT_PASSWORD" -D giny_world'],
                       input=requete.encode("utf-8"), capture_output=True)
    if r.returncode != 0:
        raise SystemExit("!! lecture de la base locale impossible (Docker lancé ?) : "
                         + r.stderr.decode(errors="replace").strip()[-300:])
    return [l.split("\t") for l in r.stdout.decode("utf-8", errors="replace").splitlines() if l.strip()]


def base_monstre(src):
    """Les blobs et colonnes du monstre source, lus en base : évite de les coller à la main dans la fiche."""
    lignes = base_lire("SELECT HEX(Spells), HEX(Drops), HEX(Grades), " + ", ".join(COLONNES_MONSTRE)
                       + f" FROM monsters WHERE Id={int(src)};")
    if not lignes:
        raise SystemExit(f"!! monstre source {src} absent de la base locale")
    v = lignes[0]
    return dict(Spells="" if v[0] == "NULL" else v[0], Drops="" if v[1] == "NULL" else v[1], Grades=v[2],
                **dict(zip(COLONNES_MONSTRE, v[3:])))


def sql_str(s):
    return "'" + str(s).replace("\\", "\\\\").replace("'", "\\'") + "'"


# --- le travail ------------------------------------------------------------------

def main(argv):
    if len(argv) < 2 or argv[1].startswith("--"):
        print(__doc__)
        return 2
    fiche_path = argv[1]
    client = "D:/OneAir-Local"
    if "--client" in argv:
        client = argv[argv.index("--client") + 1]
    controle = "--controle" in argv
    want_sql = "--sql" in argv or "--base" in argv
    want_base = "--base" in argv

    with open(fiche_path, encoding="utf-8") as fh:
        fiche = json.load(fh)
    effets_maison = fiche.get("effets_maison", [])
    objets = fiche.get("objets", [])

    items_path = os.path.join(client, "data", "common", "Items.d2o")
    effects_path = os.path.join(client, "data", "common", "Effects.d2o")
    i18n_path = os.path.join(client, "data", "i18n", "i18n_fr.d2i")
    for p in (items_path, effects_path, i18n_path):
        if not os.path.exists(p):
            raise SystemExit(f"!! introuvable : {p}")

    tr = d2i.load(i18n_path)
    texts = {}
    sql = []

    # --- effets maison -> Effects.d2o + effects (SQL)
    e_data, e_index, e_classes = d2o.load(effects_path)
    e_cid, e_fields, donor_effect = read_with_cids(e_data, e_index, e_classes, 128)  # PM : gabarit
    new_effects = []
    for eff in effets_maison:
        eid = int(eff["id"])
        key = cle_texte(tr, texts, I18N_EFFECT_BASE + eid, eff["texte"])
        malus = eff["texte"].lstrip().startswith("-")     # « -#1 cm » = malus rouge, sinon bonus vert
        actuel = d2o.read(e_data, e_index, e_classes, eid) if eid in e_index else None
        if actuel and actuel["descriptionId"] == key and actuel["bonusType"] == (-1 if malus else 1):
            print(f"    effet {eid} : déjà dans Effects.d2o, sauté.")
        else:
            values = dict(donor_effect)
            values.update({
                "id": eid, "descriptionId": key, "characteristic": -1,
                "category": 0, "operator": "-" if malus else "+", "boost": False,
                "bonusType": -1 if malus else 1,
                "oppositeId": 0, "effectPriority": int(eff.get("priorite", 7000)),
                "effectPowerRate": 0.0, "showInSet": True, "useDice": "#1" in eff["texte"],
                "forceMinMax": "#1" in eff["texte"], "active": True, "showInTooltip": False,
            })
            new_effects.append((eid, serialize(e_cid, e_fields, values, e_classes)))
        sql.append(
            "INSERT INTO effects (Id, Description, Priority, CharacteristicId, UseDice, "
            "ForceMinMax, Boost, Active, OppositeId, EffectPowerRate, ElementId) VALUES "
            f"({eid}, {sql_str(eff['texte'])}, {int(eff.get('priorite', 7000))}, -1, 1, 1, 0, 1, 0, 0, -1) "
            "ON DUPLICATE KEY UPDATE Description=VALUES(Description), Priority=VALUES(Priority);"
        )

    # --- objets -> Items.d2o + items (SQL)
    i_data, i_index, i_classes = d2o.load(items_path)
    new_items = []
    for obj in objets:
        gid = int(obj["id"])
        if gid > 32767:
            raise SystemExit(f"!! id {gid} > 32767 : le serveur route les GID en short.")
        modele = int(obj.get("modele", 2469))
        cid, fields, values = read_with_cids(i_data, i_index, i_classes, modele)
        name_key = cle_texte(tr, texts, I18N_ITEM_BASE + 2 * gid, obj["nom"])
        desc_key = cle_texte(tr, texts, I18N_ITEM_BASE + 2 * gid + 1, obj.get("description", ""))
        effets = obj.get("effets", [])

        tmpl = None
        for pe in values.get("possibleEffects", []):
            if pe and pe.get("_cid") == ITEM_EFFECT_CLASS:
                tmpl = dict(pe)
                break
        if tmpl is None:
            tmpl = {"_cid": ITEM_EFFECT_CLASS}
            for n, _t in i_classes[ITEM_EFFECT_CLASS][1]:
                tmpl[n] = 0
        tmpl.update({
            "_cid": ITEM_EFFECT_CLASS, "targetMask": "", "targetId": 0, "effectElement": -1,
            "effectUid": 0, "dispellable": 1, "triggers": "", "spellId": -1, "duration": 0,
            "random": 0.0, "delay": 0, "value": 0, "visibleInTooltip": True,
            "visibleInBuffUi": True, "visibleInFightLog": True, "visibleOnTerrain": True,
            "forClientOnly": False, "order": 0, "group": 0, "rawZone": "C",
        })
        possible = []
        for eff in effets:
            e = dict(tmpl)
            e.update({"effectId": int(eff[0]), "baseEffectId": int(eff[0]),
                      "diceNum": int(eff[1]), "diceSide": int(eff[2]) if len(eff) == 3 else 0})
            if int(eff[0]) == 811:      # combats restants : la durée vit dans `value` (cf. Goût de Shigekax 9633)
                e.update({"diceNum": 0, "diceSide": 0, "value": int(eff[1])})
            possible.append(e)

        icone = int(obj.get("icone", values["iconId"]))
        values.update({
            "id": gid, "nameId": name_key, "descriptionId": desc_key,
            "typeId": int(obj.get("type", values["typeId"])),
            "iconId": icone,
            "level": int(obj.get("niveau", values["level"])),
            "realWeight": int(obj.get("pods", values["realWeight"])),
            "price": float(obj.get("prix", values["price"])),
            "itemSetId": int(obj.get("panoplie", -1)),
            "possibleEffects": possible,
            "recipeIds": [], "dropMonsterIds": [], "dropTemporisMonsterIds": [],
            "recipeSlots": 0, "secretRecipe": False,
            "usable": bool(obj.get("utilisable", False)),
            "needUseConfirm": False,
            "criteria": obj.get("criteres") or "null",
            "exchangeable": bool(obj.get("echangeable", True)),
        })
        for k, v in obj.get("champs", {}).items():   # surcharges libres de champs d2o
            values[k] = v

        blob_new = serialize(cid, fields, values, i_classes)
        if gid in i_index and i_data[i_index[gid]:i_index[gid] + len(blob_new)] == blob_new:
            print(f"    objet {gid} : déjà dans Items.d2o, identique, sauté.")
        else:
            if gid in i_index:
                print(f"    objet {gid} : déjà présent, REMPLACÉ.")
            new_items.append((gid, blob_new))

        blob = effects_blob(effets)
        sql.append(
            "INSERT INTO items (Id, Name, TypeId, Level, RealWeight, Cursed, Usable, Exchangeable, "
            "Price, Etheral, ItemSetId, Criteria, AppearenceId, DropMonsterIds, RecipeSlots, RecipeIds, "
            "Effects, CraftXpRatio, IsSaleable, Look) VALUES "
            f"({gid}, {sql_str(obj['nom'])}, {values['typeId']}, {values['level']}, {values['realWeight']}, "
            f"'0', '{1 if values['usable'] else 0}', '{1 if values['exchangeable'] else 0}', "
            f"'{int(values['price'])}', '0', {values['itemSetId']}, {sql_str(values['criteria'])}, 0, '', 0, '', "
            f"X'{blob.hex()}', -1, '1', {sql_str(obj.get('look') or '')}) "
            "ON DUPLICATE KEY UPDATE Name=VALUES(Name), TypeId=VALUES(TypeId), Level=VALUES(Level), "
            "RealWeight=VALUES(RealWeight), Price=VALUES(Price), Effects=VALUES(Effects), "
            "Usable=VALUES(Usable), Exchangeable=VALUES(Exchangeable), ItemSetId=VALUES(ItemSetId), Criteria=VALUES(Criteria), Look=VALUES(Look);"
        )

    # --- liens : objets du jeu rattachés à (ou détachés d')une panoplie. Seul itemSetId change :
    #     l'objet est relu, réécrit à l'identique (contrôlé à l'octet), puis ce champ est posé.
    deja = {g for g, _ in new_items}
    for lien in fiche.get("liens", []):
        gid, sid = int(lien["id"]), int(lien["panoplie"])
        if gid in deja:
            continue
        if gid not in i_index:
            raise SystemExit(f"!! lien : objet {gid} absent de Items.d2o")
        cid, fields, values = read_with_cids(i_data, i_index, i_classes, gid)
        avant = serialize(cid, fields, values, i_classes)
        if i_data[i_index[gid]:i_index[gid] + len(avant)] != avant:
            raise SystemExit(f"!! lien : l'objet {gid} ne se réécrit pas à l'identique, on ne le touche pas.")
        if values["itemSetId"] == sid:
            print(f"    lien {gid} -> panoplie {sid} : déjà en place.")
        else:
            print(f"    lien {gid} : panoplie {values['itemSetId']} -> {sid}")
            values["itemSetId"] = sid
            new_items.append((gid, serialize(cid, fields, values, i_classes)))
        sql.append(f"UPDATE items SET ItemSetId={sid} WHERE Id={gid};")

    # --- panoplies -> ItemSets.d2o + item_sets (SQL)
    panoplies = fiche.get("panoplies", [])
    new_sets = []
    if panoplies:
        sets_path = os.path.join(client, "data", "common", "ItemSets.d2o")
        s_data, s_index, s_classes = d2o.load(sets_path)
        set_cid = next(k for k, v in s_classes.items() if v[0] == "ItemSet")
        dice_cid = next(k for k, v in s_classes.items() if v[0] == "EffectInstanceDice")
        _, set_fields = s_classes[set_cid]
        gabarit = {"_cid": dice_cid}
        for n, _t in s_classes[dice_cid][1]:
            gabarit[n] = 0
        gabarit.update({"targetMask": "", "targetId": 0, "effectElement": -1, "effectUid": 0, "dispellable": 1,
                        "triggers": "", "spellId": -1, "duration": 0, "random": 0.0, "delay": 0, "value": 0,
                        "visibleInTooltip": True, "visibleInBuffUi": False, "visibleInFightLog": False,
                        "visibleOnTerrain": True, "forClientOnly": False, "order": 0, "group": 0, "rawZone": "C"})
        for pano in panoplies:
            sid = int(pano["id"])
            name_key = cle_texte(tr, texts, I18N_SET_BASE + sid, pano["nom"])
            membres = [int(x) for x in pano["objets"]]
            # bonus[k] = effets quand k+1 objets portés ; l'entrée 1 objet est toujours vide
            bonus = pano.get("bonus") or []
            effets_par_nb = [[None]]
            for k in range(1, len(membres)):
                lignes = bonus[k - 1] if k - 1 < len(bonus) else []
                col = []
                for eff in lignes:
                    e = dict(gabarit)
                    e.update({"effectId": int(eff[0]), "baseEffectId": int(eff[0]), "diceNum": int(eff[1]),
                              "diceSide": int(eff[2]) if len(eff) == 3 else 0})
                    col.append(e)
                effets_par_nb.append(col if col else [None])
            values = {"id": sid, "items": membres, "nameId": name_key, "bonusIsSecret": False, "effects": effets_par_nb}
            blob_new = serialize(set_cid, set_fields, values, s_classes)
            if sid in s_index and s_data[s_index[sid]:s_index[sid] + len(blob_new)] == blob_new:
                print(f"    panoplie {sid} : déjà dans ItemSets.d2o, identique, sautée.")
            else:
                if sid in s_index:
                    print(f"    panoplie {sid} : déjà présente, REMPLACÉE.")
                new_sets.append((sid, blob_new))
            items_blob = b"".join(b"\x08" + varint(m) for m in membres)
            eff_blob = b""
            for k in range(len(membres)):
                lignes = [] if k == 0 else (bonus[k - 1] if k - 1 < len(bonus) else [])
                col = effects_blob(lignes)
                eff_blob += b"\x0a" + varint(len(col)) + col
            sql.append(
                "INSERT INTO item_sets (Id, Name, Items, Effects) VALUES "
                f"({sid}, {sql_str(pano['nom'])}, X'{items_blob.hex()}', X'{eff_blob.hex()}') "
                "ON DUPLICATE KEY UPDATE Name=VALUES(Name), Items=VALUES(Items), Effects=VALUES(Effects);"
            )

    # --- PNJ -> Npcs.d2o + NpcMessages.d2o (client), npcs / npc_spawns / npc_actions / npc_replies (SQL)
    #     Un PNJ n'est cliquable et nommé que s'il existe dans les Npcs.d2o du CLIENT : on l'y ajoute.
    pnjs = fiche.get("pnjs", [])
    new_npcs, new_msgs = [], []
    if pnjs:
        npcs_path = os.path.join(client, "data", "common", "Npcs.d2o")
        msgs_path = os.path.join(client, "data", "common", "NpcMessages.d2o")
        n_data, n_index, n_classes = d2o.load(npcs_path)
        m_data, m_index, m_classes = d2o.load(msgs_path)
        npc_cid = next(k for k, v in n_classes.items() if v[0] == "Npc")
        msg_cid = next(k for k, v in m_classes.items() if v[0] == "NpcMessage")
        for pnj in pnjs:
            nid = int(pnj["id"])
            if nid > 32767:
                raise SystemExit("!! id de PNJ > 32767 (TemplateId est un smallint)")
            name_key = cle_texte(tr, texts, I18N_NPC_BASE + nid, pnj["nom"])
            dialog_messages, dialog_replies = [], []
            for msg in pnj.get("messages", []):
                mid = int(msg["id"])
                mkey = cle_texte(tr, texts, I18N_MSG_BASE + (mid - 9000000), msg["texte"])
                dialog_messages.append([mid, mkey])
                mvals = {"id": mid, "messageId": mkey, "messageParams": []}
                mblob = serialize(msg_cid, m_classes[msg_cid][1], mvals, m_classes)
                if not (mid in m_index and m_data[m_index[mid]:m_index[mid] + len(mblob)] == mblob):
                    new_msgs.append((mid, mblob))
                for r in msg.get("reponses", []):
                    rid = int(r["id"])
                    dialog_replies.append([rid, cle_texte(tr, texts, I18N_REP_BASE + (rid - 9000000), r["texte"])])
            actions = ([3] if pnj.get("messages") else []) + ([1] if pnj.get("boutique") else [])
            nvals = {"id": nid, "nameId": name_key, "dialogMessages": dialog_messages, "dialogReplies": dialog_replies,
                     "actions": actions, "gender": int(pnj.get("sexe", 0)), "look": pnj["look_client"],
                     "animFunList": [], "fastAnimsFun": False, "tooltipVisible": True}
            nblob = serialize(npc_cid, n_classes[npc_cid][1], nvals, n_classes)
            if nid in n_index and n_data[n_index[nid]:n_index[nid] + len(nblob)] == nblob:
                print(f"    PNJ {nid} : déjà dans Npcs.d2o, identique, sauté.")
            else:
                if nid in n_index:
                    print(f"    PNJ {nid} : déjà présent, REMPLACÉ.")
                new_npcs.append((nid, nblob))
            # --- base
            sql.append(
                "INSERT INTO npcs (Id, Name, Actions, Sex, Look) VALUES "
                f"({nid}, {sql_str(pnj['nom'])}, {sql_str(','.join(map(str, actions)))}, '{int(pnj.get('sexe', 0))}', "
                f"{sql_str(pnj['look_serveur'])}) ON DUPLICATE KEY UPDATE Name=VALUES(Name), Actions=VALUES(Actions), "
                "Sex=VALUES(Sex), Look=VALUES(Look);")
            for pose in pnj.get("poses", []):
                sp = int(pose["spawn"])
                # une pose déjà présente garde sa place (elle a pu être déplacée en jeu par .mvnpc)
                sql.append(
                    "INSERT INTO npc_spawns (Id, TemplateId, MapId, CellId, Direction) VALUES "
                    f"({sp}, {nid}, {int(pose['map'])}, {int(pose['cell'])}, {sql_str(pose.get('direction') or 'DIRECTION_SOUTH_EAST')}) "
                    + ("ON DUPLICATE KEY UPDATE MapId=VALUES(MapId), CellId=VALUES(CellId), Direction=VALUES(Direction);"
                       if pose.get("deplacer") else "ON DUPLICATE KEY UPDATE TemplateId=VALUES(TemplateId);"))
                # actions et réponses de cette pose : on repart de zéro dans NOS plages d'identifiants
                sql.append(f"DELETE FROM npc_actions WHERE NpcSpawnId={sp} AND Id>=9000000;")
                sql.append(f"DELETE FROM npc_replies WHERE NpcSpawnId={sp} AND Id>=9000000;")
                aid = sp * 10
                if pnj.get("messages"):
                    sql.append("INSERT INTO npc_actions (Id, NpcSpawnId, Action, Param1, Param2, Param3, Criteria) VALUES "
                               f"({aid}, {sp}, 'TALK', '{int(pnj['messages'][0]['id'])}', '', '', '');")
                if pnj.get("boutique"):
                    liste = ",".join(str(int(x)) for x in pnj["boutique"])
                    sql.append("INSERT INTO npc_actions (Id, NpcSpawnId, Action, Param1, Param2, Param3, Criteria) VALUES "
                               f"({aid + 1}, {sp}, 'BUYSELL', '{liste}', '{int(pnj.get('jeton', 0))}', '', '');")
                n = 0
                for msg in pnj.get("messages", []):
                    for r in msg.get("reponses", []):
                        n += 1
                        sql.append(
                            "INSERT INTO npc_replies (Id, ReplyId, NpcSpawnId, MessageId, ActionIdentifier, Param1, Param2, Param3, Criteria) VALUES "
                            f"({sp * 100 + n}, {int(r['id'])}, {sp}, {int(msg['id'])}, {sql_str(r.get('action') or 'None')}, "
                            f"{sql_str(r.get('p1') or '')}, {sql_str(r.get('p2') or '')}, '', '');")

    # --- monstres : clone d'un monstre du jeu -> Monsters.d2o (client) + monsters / monster_spawns (SQL)
    #     La fiche porte les blobs du monstre source lus en base (hex) : Spells recopié, Grades mis à
    #     l'échelle, Drops gardés ou non et complétés.
    monstres = fiche.get("monstres", [])
    new_monsters = []
    if monstres:
        mon_path = os.path.join(client, "data", "common", "Monsters.d2o")
        mo_data, mo_index, mo_classes = d2o.load(mon_path)
        drop_cid = next(k for k, v in mo_classes.items() if v[0] == "MonsterDrop")
        for mon in monstres:
            mid, src = int(mon["id"]), int(mon["source"])
            if mid > 32767:
                raise SystemExit("!! id de monstre > 32767 (monster_spawns.MonsterId est un smallint)")
            if src not in mo_index:
                raise SystemExit(f"!! monstre source {src} absent de Monsters.d2o")
            cid, fields, values = read_with_cids(mo_data, mo_index, mo_classes, src)
            vie, carac, xp = (int(mon.get(k) or 100) / 100 for k in ("vie_pct", "carac_pct", "xp_pct"))
            name_key = cle_texte(tr, texts, I18N_MONSTER_BASE + mid, mon["nom"])
            for g in values["grades"]:
                g["monsterId"] = mid
                g["lifePoints"] = max(1, round(g["lifePoints"] * vie))
                for k in ("strength", "intelligence", "chance", "agility"):
                    g[k] = round(g[k] * carac)
                g["gradeXp"] = round(g["gradeXp"] * xp)
            drops = [dict(dr, monsterId=mid) for dr in values["drops"]] if mon.get("garder_butin", True) else []
            n = 0
            for b in mon.get("butins", []):
                n += 1
                taux = float(b.get("taux") or 0)
                dr = {"_cid": drop_cid, "dropId": 9000000 + mid * 100 + n, "monsterId": mid, "objectId": int(b["objet"]),
                      "count": int(b.get("limite") or 1), "criteria": "null", "hasCriteria": False,
                      "hiddenIfInvalidCriteria": False, "specificDropCoefficient": []}
                for k in range(1, 6):
                    dr[f"percentDropForGrade{k}"] = taux
                drops.append(dr)
            zones = [int(z) for z in mon.get("zones", [])]
            values.update({"id": mid, "nameId": name_key, "look": mon["look"], "drops": drops, "temporisDrops": [],
                           "subareas": zones, "favoriteSubareaId": zones[0] if zones else 0,
                           "correspondingMiniBossId": 0, "isQuestMonster": False})
            blob_new = serialize(cid, fields, values, mo_classes)
            if mid in mo_index and mo_data[mo_index[mid]:mo_index[mid] + len(blob_new)] == blob_new:
                print(f"    monstre {mid} : déjà dans Monsters.d2o, identique, sauté.")
            else:
                if mid in mo_index:
                    print(f"    monstre {mid} : déjà présent, REMPLACÉ.")
                new_monsters.append((mid, blob_new))
            # --- base : Grades mis à l'échelle champ par champ, le reste recopié à l'octet
            base = mon.get("base") or base_monstre(src)
            manquants = [c for c in COLONNES_MONSTRE + ["Spells", "Drops", "Grades"] if c not in base]
            if manquants:
                raise SystemExit(f"!! monstre {mid} : `base` incomplet, il manque {manquants}. "
                                 "Retire `base` de la fiche : l'outil le lira en base.")
            grades = pb_lire(bytes.fromhex(base["Grades"]))
            for entree in grades:
                if entree[0] != 1 or entree[1] != 2:
                    continue
                g = pb_lire(entree[2])
                for ch in g:
                    if ch[1] != 0 or ch[2] >= 1 << 62:          # négatifs (10 octets) : laissés tels quels
                        continue
                    if ch[0] == 13:
                        ch[2], ch[3] = max(1, round(ch[2] * vie)), None
                    elif ch[0] in (18, 19, 20, 21):
                        ch[2], ch[3] = round(ch[2] * carac), None
                    elif ch[0] == 12:
                        ch[2], ch[3] = round(ch[2] * xp), None
                entree[2], entree[3] = pb_ecrire(g), None
            drops_blob = bytes.fromhex(base["Drops"]) if mon.get("garder_butin", True) else b""
            for b in mon.get("butins", []):
                taux = struct.pack("<d", float(b.get("taux") or 0))
                corps = b"\x08" + varint(int(b["objet"]))
                for k in range(2, 7):
                    corps += bytes([(k << 3) | 1]) + taux
                corps += b"\x38" + varint(int(b.get("limite") or 1))
                drops_blob += b"\x0a" + varint(len(corps)) + corps
            kmin = int(mon.get("kamas_min") if mon.get("kamas_min") not in (None, "") else base["MinDroppedKamas"])
            kmax = int(mon.get("kamas_max") if mon.get("kamas_max") not in (None, "") else base["MaxDroppedKamas"])
            colonnes = ["Race", "UseSummonSlot", "UseBombSlot", "CanPlay", "CanTackle", "IsBoss", "IsMiniBoss",
                        "CanBePushed", "CanBeCarried", "CanUsePortal", "CanSwitchPosition"]
            sql.append(
                "INSERT INTO monsters (Id, Name, Look, Spells, Drops, Grades, MinDroppedKamas, MaxDroppedKamas, "
                "IsQuestMonster, CorrespondingMiniBossId, " + ", ".join(colonnes) + ") VALUES "
                f"({mid}, {sql_str(mon['nom'])}, {sql_str(mon['look'])}, X'{base['Spells']}', X'{drops_blob.hex()}', "
                f"X'{pb_ecrire(grades).hex()}', {kmin}, {max(kmin, kmax)}, '0', 0, "
                + ", ".join(sql_str(base[c]) for c in colonnes) + ") ON DUPLICATE KEY UPDATE Name=VALUES(Name), "
                "Look=VALUES(Look), Spells=VALUES(Spells), Drops=VALUES(Drops), Grades=VALUES(Grades), "
                "MinDroppedKamas=VALUES(MinDroppedKamas), MaxDroppedKamas=VALUES(MaxDroppedKamas);")
            sql.append(f"DELETE FROM monster_spawns WHERE MonsterId={mid} AND Id>=9000000;")
            for n, z in enumerate(zones):
                sql.append("INSERT INTO monster_spawns (Id, MonsterId, SubareaId, Probability) VALUES "
                           f"({9000000 + mid * 100 + n}, {mid}, {z}, '{mon.get('probabilite') or 1}');")

    # --- altérés : ce qui fait d'un monstre un ALTÉRÉ. Le monstre et le certificat (objet type 293, effet 2875)
    #     se déclarent dans `monstres` et `objets` ; cette section ajoute le reste :
    #       client : Spells.d2o + SpellLevels.d2o (sort d'invocation), Modsters.d2o (indexé par le SORT),
    #                content/gfx/modsters/<monstre>.swf (illustration, symboles Normal et Chroma)
    #       base   : spells, spell_levels, alteres_templates, alteres_zones
    alteres = fiche.get("alteres", [])
    sorts_maison = fiche.get("sorts", [])
    new_spells, new_levels, new_modsters, illustrations = [], [], [], []
    new_forgettables, icones_sorts = [], []
    new_forgettables_paires = []
    if alteres or sorts_maison:
        controler_encodeur_de_sorts()        # avant toute écriture d'effets
        sp_path = os.path.join(client, "data", "common", "Spells.d2o")
        sl_path = os.path.join(client, "data", "common", "SpellLevels.d2o")
        md_path = os.path.join(client, "data", "common", "Modsters.d2o")
        fg_path = os.path.join(client, "data", "common", "ForgettableSpells.d2o")
        sp_data, sp_index, sp_classes = d2o.load(sp_path)
        sl_data, sl_index, sl_classes = d2o.load(sl_path)
        md_data, md_index, md_classes = d2o.load(md_path)
        fg_data, fg_index, fg_classes = d2o.load(fg_path)
        mo2_data, mo2_index, mo2_classes = d2o.load(os.path.join(client, "data", "common", "Monsters.d2o"))
        ordre = max((d2o.read(md_data, md_index, md_classes, k)["order"] for k in md_index), default=0)
        for alt in alteres:
            if alt.get("kroma"):
                raise SystemExit("!! altéré avec Kroma : pas encore géré par l'outil (second sort, second certificat à +150, "
                                 "seconde illustration). Mets \"kroma\": false.")
            tid, monstre, certif, sort = (int(alt[k]) for k in ("id", "monstre", "certificat", "sort_invocation"))
            d_sort = int(alt.get("sort_donneur") or 26609)
            d_mod = int(alt.get("modster_donneur") or 26493)
            if certif > 32767 or sort > 32767:
                raise SystemExit("!! certificat et sort d'invocation doivent tenir sur 32767")
            if 27450 <= sort <= 27999:
                raise SystemExit("!! la plage de sorts 27450-27999 est déjà occupée par 366 sorts : choisis ailleurs")
            for cle, idx, quoi in ((d_sort, sp_index, "sort donneur"), (d_mod, md_index, "entrée Modsters donneuse")):
                if cle not in idx:
                    raise SystemExit(f"!! {quoi} {cle} absent du client")
            nom = alt["nom"]
            # -- le sort d'invocation et ses niveaux (mêmes fichiers : les ids de classe restent valables)
            scid, sfields, sp = read_with_cids(sp_data, sp_index, sp_classes, d_sort)
            niveaux_d = list(sp["spellLevels"])
            niveaux = [int(x) for x in (alt.get("niveaux_sort") or [21000000 + sort * 10 + g for g in range(1, len(niveaux_d) + 1)])]
            if len(niveaux) != len(niveaux_d):
                raise SystemExit(f"!! niveaux_sort : {len(niveaux_d)} niveaux attendus (ceux du sort donneur {d_sort})")
            monstre_donneur = None
            for neuf, vieux in zip(niveaux, niveaux_d):
                lcid, lfields, lv = read_with_cids(sl_data, sl_index, sl_classes, vieux)
                for e in lv["effects"]:
                    if e and e.get("effectId") == 181:          # invocation : diceNum = le monstre invoqué
                        monstre_donneur = monstre_donneur or e["diceNum"]
                        if e["diceNum"] == monstre_donneur:
                            e["diceNum"] = monstre
                lv.update({"id": neuf, "spellId": sort})
                lblob = serialize(lcid, lfields, lv, sl_classes)
                if not (neuf in sl_index and sl_data[sl_index[neuf]:sl_index[neuf] + len(lblob)] == lblob):
                    new_levels.append((neuf, lblob))
            if monstre_donneur is None:
                raise SystemExit(f"!! le sort donneur {d_sort} n'invoque rien (aucun effet 181) : ce n'est pas un sort d'altéré")
            sp.update({"id": sort, "spellLevels": niveaux,
                       "nameId": cle_texte(tr, texts, I18N_SPELL_BASE + sort, nom),
                       "descriptionId": cle_texte(tr, texts, I18N_SPELL_BASE + 100000 + sort,
                                                  alt.get("description_sort") or f"Invoque l'Altéré {nom}.")})
            sblob = serialize(scid, sfields, sp, sp_classes)
            if not (sort in sp_index and sp_data[sp_index[sort]:sp_index[sort] + len(sblob)] == sblob):
                new_spells.append((sort, sblob))
            # -- Modsters.d2o : INDEXÉ PAR LE SORT D'INVOCATION
            mcid, mfields, md = read_with_cids(md_data, md_index, md_classes, d_mod)
            actifs = [int(x) for x in alt.get("sorts_actifs") or []]
            if not actifs and monstre in mo2_index:
                actifs = list(d2o.read(mo2_data, mo2_index, mo2_classes, monstre)["spells"])
            zones = [int(z) for z in alt.get("zones") or []]
            ordre += 1
            md.update({"id": sort, "itemId": certif, "modsterId": monstre, "spellIdKroma": 0, "itemIdKroma": 0,
                       "modsterActiveSpells": actifs, "modsterPassiveSpells": [int(x) for x in alt.get("sorts_passifs") or []],
                       "modsterHiddenAchievements": [], "modsterAchievements": [],
                       "kromaHiddenAchievements": [7949],      # sentinelle qui ne se finit jamais : Kroma verrouillé
                       "kromaAchievements": [], "parentsModsterId": [monstre] if zones else []})
            if sort in md_index:
                md["order"] = d2o.read(md_data, md_index, md_classes, sort)["order"]
                ordre -= 1
            else:
                md["order"] = ordre
            mblob = serialize(mcid, mfields, md, md_classes)
            if not (sort in md_index and md_data[md_index[sort]:md_index[sort] + len(mblob)] == mblob):
                new_modsters.append((sort, mblob))
            # -- ForgettableSpells.d2o : ce qui RANGE l'altéré dans le bon onglet
            #
            # Cette table appaire un sort OUBLIABLE avec l'objet qui l'enseigne.
            # C'est elle que l'interface lit pour savoir qu'un sort est un
            # altéré et non un sort de classe. Sans entrée, le sort s'apprend,
            # apparaît dans la barre, et l'interface ne le range NULLE PART —
            # constaté en jeu sur Nyx, sans une erreur ni client ni serveur.
            if sort not in fg_index:
                fcid, ffields, fg = read_with_cids(fg_data, fg_index, fg_classes,
                                                   next(iter(fg_index)))
                paires = {d2o.read(fg_data, fg_index, fg_classes, k)["pairId"]
                          for k in fg_index}
                paires |= {v for _, v in new_forgettables_paires}
                paire = max(paires) + 1          # `pairId` est unique sur la table
                fg.update({"id": sort, "pairId": paire, "itemId": certif})
                new_forgettables.append((sort, serialize(fcid, ffields, fg, fg_classes)))
                new_forgettables_paires.append((sort, paire))

            # -- illustration
            if alt.get("illustration_png"):
                src_png = alt["illustration_png"]
                if not os.path.isabs(src_png):
                    src_png = os.path.join(os.path.dirname(os.path.abspath(fiche_path)), src_png)
                if not os.path.exists(src_png):
                    raise SystemExit(f"!! illustration introuvable : {src_png}")
                illustrations.append((monstre, src_png, int(alt.get("rotation_kroma") or 180)))
            # -- base : sort, niveaux (l'effet 181 repointé sur NOTRE monstre), gabarit, zones
            col_sp = [l[0] for l in base_lire("SHOW COLUMNS FROM spells;")]
            col_sl = [l[0] for l in base_lire("SHOW COLUMNS FROM spell_levels;")]
            niv_blob = b"".join(b"\x08" + varint(n) for n in niveaux)
            desc_sort = alt.get("description_sort") or f"Invoque l'Altéré {nom}."
            choix = {"Id": str(sort), "Name": sql_str(nom), "Description": sql_str(desc_sort), "SpellLevels": f"X'{niv_blob.hex()}'"}
            sql.append("INSERT INTO spells (" + ", ".join("`" + c + "`" for c in col_sp) + ") SELECT " + ", ".join(choix.get(c, "`" + c + "`") for c in col_sp)
                       + f" FROM spells WHERE Id={d_sort} ON DUPLICATE KEY UPDATE Name=VALUES(Name), "
                       "Description=VALUES(Description), SpellLevels=VALUES(SpellLevels);")
            lignes = {int(l[0]): l[1] for l in base_lire(
                "SELECT Id, HEX(Effects) FROM spell_levels WHERE Id IN (" + ",".join(map(str, niveaux_d)) + ");")}
            for neuf, vieux in zip(niveaux, niveaux_d):
                if vieux not in lignes:
                    raise SystemExit(f"!! niveau de sort donneur {vieux} absent de la base locale")
                effets = pb_lire(bytes.fromhex(lignes[vieux]))
                for entree in effets:
                    if entree[0] != 1 or entree[1] != 2:
                        continue
                    eff = pb_lire(entree[2])
                    if next((c[2] for c in eff if c[0] == 1 and c[1] == 0), None) != 181:
                        continue
                    for c in eff:                               # sous-message EffectDice : champ 2 = Min = le monstre
                        if c[1] == 2 and c[0] in (2, 3):
                            sous = pb_lire(c[2])
                            for x in sous:
                                if x[0] == 2 and x[1] == 0 and x[2] == monstre_donneur:
                                    x[2], x[3] = monstre, None
                            c[2], c[3] = pb_ecrire(sous), None
                    entree[2], entree[3] = pb_ecrire(eff), None
                choix = {"Id": str(neuf), "SpellId": str(sort), "Effects": f"X'{pb_ecrire(effets).hex()}'"}
                sql.append("INSERT INTO spell_levels (" + ", ".join("`" + c + "`" for c in col_sl) + ") SELECT "
                           + ", ".join(choix.get(c, "`" + c + "`") for c in col_sl)
                           + f" FROM spell_levels WHERE Id={vieux} ON DUPLICATE KEY UPDATE SpellId=VALUES(SpellId), Effects=VALUES(Effects);")
            # l'ordre des colonnes suit le record : Giny.ORM lit positionnellement
            sql.append(
                "INSERT INTO alteres_templates (Id, MonsterId, Name, Rarity, Tier, EvolvesToId, XpToEvolve, ZoneLevel, SubAreaId, "
                "SpawnChance, CaptureRate, KromaChance, KromaAlterationId, ScrollItemId, SummonSpellId, KromaSummonSpellId) VALUES "
                f"({tid}, {monstre}, {sql_str(nom)}, {int(alt.get('rarete', 0))}, {int(alt.get('palier', 0))}, 0, 0, "
                f"{int(alt.get('niveau_zone', 0))}, {zones[0] if zones else 0}, {int(alt.get('chance_apparition', 100 if zones else 0))}, "
                f"{int(alt.get('taux_capture', 0))}, 0, 0, {certif}, {sort}, 0) ON DUPLICATE KEY UPDATE MonsterId=VALUES(MonsterId), "
                "Name=VALUES(Name), Rarity=VALUES(Rarity), Tier=VALUES(Tier), ZoneLevel=VALUES(ZoneLevel), SubAreaId=VALUES(SubAreaId), "
                "SpawnChance=VALUES(SpawnChance), CaptureRate=VALUES(CaptureRate), ScrollItemId=VALUES(ScrollItemId), "
                "SummonSpellId=VALUES(SummonSpellId);")
            sql.append(f"DELETE FROM alteres_zones WHERE TemplateId={tid};")
            for z in zones:
                sql.append(f"INSERT INTO alteres_zones (Id, TemplateId, SubAreaId) VALUES ({tid * 100000 + z}, {tid}, {z});")

    # --- sorts de combat maison -------------------------------------------
    #
    # Un sort maison se decrit UNE fois dans la fiche ; la base et le client en
    # decoulent tous les deux. Les decrire deux fois, c'est se condamner a un
    # sort qui inflige 22 degats et en annonce 24 dans son infobulle -- un bug
    # qu'on ne voit qu'en jouant.
    if sorts_maison:
        col_sp = [l[0] for l in base_lire("SHOW COLUMNS FROM spells;")]
        col_sl = [l[0] for l in base_lire("SHOW COLUMNS FROM spell_levels;")]

        for sc in sorts_maison:
            sid = int(sc["id"])
            if sid > 32767:
                raise SystemExit("!! sort %d : les ids de sort tiennent sur 32767" % sid)
            donneur = int(sc.get("donneur") or 27198)   # Macula, sort de zone bien forme
            if donneur not in sp_index:
                raise SystemExit("!! sort donneur %d absent du client" % donneur)
            cache = bool(sc.get("cache"))
            zone = sc.get("zone") or ZONE_POINT
            mini, maxi = (int(x) for x in (sc.get("portee") or [1, 1]))

            # GARDE-FOU : un sort de ZONE se lance sur le SOL.
            # `NeedTakenCell` exige un combattant sur la case visee ; sur un
            # sort de zone, viser une case vide a cote d'un monstre est alors
            # refuse -- et l'apercu de la zone s'affiche QUAND MEME, parce
            # qu'il est dessine par le client sans rien demander au serveur.
            # Un refus qui montre son apercu ressemble exactement a un sort qui
            # part sans faire de degats, et il n'y a AUCUNE trace serveur.
            cible_obl = sc.get("cible_obligatoire")
            if cible_obl is None:
                cible_obl = zone in ZONES_PONCTUELLES
            cible_obl = bool(cible_obl) and not cache
            if cible_obl and zone not in ZONES_PONCTUELLES:
                raise SystemExit(
                    "!! sort %d : zone " % sid + repr(zone) + " et cible_obligatoire=true. "
                    "Un sort de zone se lance sur le sol : avec cette option, viser une "
                    "case vide est refuse en silence (l'apercu s'affiche quand meme). "
                    "Mets \"cible_obligatoire\": false.")

            rangs = [int(x) for x in (sc.get("rangs") or [21100000 + sid * 10 + 1])]
            jeux = sc.get("rangs_effets")
            if jeux is None:
                jeux = [{"effets": sc.get("effets") or [],
                         "critiques": sc.get("effets_critiques") or sc.get("effets") or []}]
            if len(jeux) != len(rangs):
                raise SystemExit("!! sort %d : %d rang(s) mais %d jeu(x) d'effets"
                                 % (sid, len(rangs), len(jeux)))

            nom = sc["nom"]
            desc = sc.get("description", "")
            cle_nom = cle_texte(tr, texts, I18N_SPELL_BASE + sid, nom)
            cle_desc = cle_texte(tr, texts, I18N_SPELL_BASE + 100000 + sid, desc)

            # -- cote CLIENT : Spells.d2o
            scid, sfields, sp = read_with_cids(sp_data, sp_index, sp_classes, donneur)
            params = "animId:%d,targetGfxId:%d" % (int(sc.get("anim_lanceur") or 0),
                                                   int(sc.get("effet_visuel") or 0))
            sp.update({"id": sid, "nameId": cle_nom, "descriptionId": cle_desc,
                       "spellLevels": rangs, "verboseCast": not cache,
                       "defaultPreviewZone": "null",
                       "scriptParams": params, "scriptParamsCritical": params})
            if sc.get("icone"):
                sp["iconId"] = int(sc["icone"])
            sblob = serialize(scid, sfields, sp, sp_classes)
            if not (sid in sp_index and sp_data[sp_index[sid]:sp_index[sid] + len(sblob)] == sblob):
                new_spells.append((sid, sblob))

            # -- cote CLIENT : SpellLevels.d2o
            _, _, brut_donneur = read_with_cids(sp_data, sp_index, sp_classes, donneur)
            rang_donneur = list(brut_donneur["spellLevels"])[0]
            lcid, lfields, modele = read_with_cids(sl_data, sl_index, sl_classes, rang_donneur)
            cid_effet = modele["effects"][0]["_cid"]     # la classe d'un effet imbrique
            zones_donneur = modele["previewZones"]

            for grade, (rang, jeu) in enumerate(zip(rangs, jeux), start=1):
                _, _, lv = read_with_cids(sl_data, sl_index, sl_classes, rang_donneur)
                lv.update({
                    "id": rang, "spellId": sid, "grade": grade, "spellBreed": 0,
                    "apCost": int(sc.get("pa", 3)), "minRange": mini, "range": maxi,
                    "rangeCanBeBoosted": bool(sc.get("portee_boostable", True)),
                    "criticalHitProbability": int(sc.get("critique", 0)),
                    "maxCastPerTurn": int(sc.get("par_tour", 0)),
                    "maxCastPerTarget": int(sc.get("par_cible", 0)),
                    "minPlayerLevel": 1, "hidden": cache,
                    "needTakenCell": cible_obl,
                    # VIDE par defaut, expres : un `statesCriterion` non
                    # satisfait grise le sort cote CLIENT, sans une seule ligne
                    # cote serveur.
                    "statesCriterion": sc.get("etat_requis", ""),
                    "effects": _effets_client(jeu["effets"], sid, zone, cid_effet),
                    "criticalEffect": _effets_client(jeu.get("critiques") or jeu["effets"],
                                                     sid, zone, cid_effet),
                    "previewZones": zones_donneur if zone not in ZONES_PONCTUELLES else [],
                })
                lblob = serialize(lcid, lfields, lv, sl_classes)
                if not (rang in sl_index and sl_data[sl_index[rang]:sl_index[rang] + len(lblob)] == lblob):
                    new_levels.append((rang, lblob))

            # -- cote SERVEUR : on CLONE le donneur puis on impose nos colonnes.
            # `Category` est forcee a None, et c'est voulu : elle appartient au
            # moteur. `OneAirSpellCategorizer` remplit au boot toute categorie
            # restee a None en la DERIVANT des effets, puis la reecrit en base.
            # Une valeur posee ici serait defaite au demarrage suivant -- un
            # script qui a l'air de marcher et qui ne tient pas.
            niv_blob = b"".join(b"\x08" + varint(n) for n in rangs)
            choix = {"Id": str(sid), "Name": sql_str(nom), "Description": sql_str(desc),
                     "SpellLevels": "X'" + niv_blob.hex() + "'",
                     "Category": sql_str("None")}
            sql.append("INSERT INTO spells (" + ", ".join("`" + c + "`" for c in col_sp)
                       + ") SELECT " + ", ".join(choix.get(c, "`" + c + "`") for c in col_sp)
                       + " FROM spells WHERE Id=%d ON DUPLICATE KEY UPDATE " % donneur
                       + "Name=VALUES(Name), Description=VALUES(Description), "
                       "SpellLevels=VALUES(SpellLevels);")

            for grade, (rang, jeu) in enumerate(zip(rangs, jeux), start=1):
                eff = sort_effets_blob(jeu["effets"], zone)
                crit = sort_effets_blob(jeu.get("critiques") or jeu["effets"], zone)
                choix = {
                    "Id": str(rang), "SpellId": str(sid), "Grade": str(grade),
                    "SpellBreed": "0", "ApCost": str(int(sc.get("pa", 3))),
                    "MinRange": str(mini), "MaxRange": str(maxi),
                    "CriticalHitProbability": str(int(sc.get("critique", 0))),
                    "MaxCastPerTurn": str(int(sc.get("par_tour", 0))),
                    "MaxCastPerTarget": str(int(sc.get("par_cible", 0))),
                    "MinPlayerLevel": "1",
                    "NeedTakenCell": sql_str("1" if cible_obl else "0"),
                    "RangeCanBeBoosted": sql_str("1" if sc.get("portee_boostable", True) else "0"),
                    "Hidden": sql_str("1" if cache else "0"),
                    "StatesCriterion": sql_str(sc.get("etat_requis", "")),
                    "Effects": "X'" + eff.hex() + "'",
                    "CriticalEffects": "X'" + crit.hex() + "'",
                }
                maj = ", ".join(c + "=VALUES(" + c + ")" for c in choix if c != "Id")
                sql.append("INSERT INTO spell_levels (" + ", ".join("`" + c + "`" for c in col_sl)
                           + ") SELECT " + ", ".join(choix.get(c, "`" + c + "`") for c in col_sl)
                           + " FROM spell_levels WHERE Id=%d " % rang_donneur
                           + "ON DUPLICATE KEY UPDATE " + maj + ";")

            if sc.get("icone_png"):
                icones_sorts.append((int(sc["icone"]), sc["icone_png"]))

    # --- icônes
    icones = [(int(o["icone"]), o["icone_png"]) for o in objets if o.get("icone_png")]

    print(f"==> {len(new_items)} objet(s), {len(new_effects)} effet(s) maison, {len(new_sets)} panoplie(s), "
          f"{len(texts)} texte(s), {len(icones)} icône(s) à poser dans {client}")
    if controle:
        print("\n".join(sql))
        print("    (--controle : rien n'a été écrit)")
        return 0

    if new_items:
        backup(items_path)
        d2o_append(items_path, new_items)
        d2, i2, c2 = d2o.load(items_path)
        for gid, _ in new_items:
            o = d2o.read(d2, i2, c2, gid)
            assert o["id"] == gid, gid
        print(f"    Items.d2o : {len(new_items)} ajouté(s), relecture OK.")
    if new_effects:
        backup(effects_path)
        d2o_append(effects_path, new_effects)
        d2, i2, c2 = d2o.load(effects_path)
        for eid, _ in new_effects:
            assert d2o.read(d2, i2, c2, eid)["id"] == eid, eid
        print("    (effet nouveau ou modifié : redémarrage du World nécessaire)")
        print(f"    Effects.d2o : {len(new_effects)} ajouté(s), relecture OK.")
    _avec_sorts = bool(alteres or sorts_maison)
    for chemin, neufs, quoi in (
            (sl_path, new_levels, "rang(s) de sort") if _avec_sorts else (None, [], ""),
            (sp_path, new_spells, "sort(s)") if _avec_sorts else (None, [], ""),
            (md_path, new_modsters, "altéré(s) dans Modsters.d2o") if alteres else (None, [], ""),
            # Sans cette table, l'altéré s'invoque mais l'interface ne le range
            # nulle part — cf. le commentaire de la boucle `alteres`.
            (fg_path, new_forgettables, "appairage(s) dans ForgettableSpells.d2o") if alteres else (None, [], "")):
        if neufs and not controle:
            backup(chemin)
            d2o_append(chemin, neufs)
            d2, i2, c2 = d2o.load(chemin)
            for cle, _ in neufs:
                assert d2o.read(d2, i2, c2, cle)["id"] == cle, cle
            print(f"    {os.path.basename(chemin)} : {len(neufs)} {quoi}, relecture OK (redémarrage du World nécessaire).")
    if illustrations and not controle:
        import importlib.util
        from PIL import Image
        spec = importlib.util.spec_from_file_location("mma", os.path.join(CLIENT_LIB, "make-modster-art.py"))
        mma = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mma)
        dossier = os.path.join(client, "content", "gfx", "modsters")
        donneur = mma.swf_tags(os.path.join(dossier, f"{mma.DONOR_MONSTER}.swf"))
        for monstre_id, png, rotation in illustrations:
            image = mma.fit_image(Image.open(png).convert("RGBA"))
            write_atomic(os.path.join(dossier, f"{monstre_id}.swf"),
                         mma.build_artwork(donneur, (image, mma.hue_rotate(image, rotation))))
            print(f"    illustration : content/gfx/modsters/{monstre_id}.swf (symboles Normal et Chroma).")
    if new_monsters:
        backup(mon_path)
        d2o_append(mon_path, new_monsters)
        d2, i2, c2 = d2o.load(mon_path)
        for mid, _ in new_monsters:
            assert d2o.read(d2, i2, c2, mid)["id"] == mid, mid
        print(f"    Monsters.d2o : {len(new_monsters)} monstre(s), relecture OK (redémarrage du World nécessaire).")
    if new_msgs:
        backup(msgs_path)
        d2o_append(msgs_path, new_msgs)
        d2, i2, c2 = d2o.load(msgs_path)
        for mid, _ in new_msgs:
            assert d2o.read(d2, i2, c2, mid)["id"] == mid, mid
        print(f"    NpcMessages.d2o : {len(new_msgs)} message(s), relecture OK.")
    if new_npcs:
        backup(npcs_path)
        d2o_append(npcs_path, new_npcs)
        d2, i2, c2 = d2o.load(npcs_path)
        for nid, _ in new_npcs:
            assert d2o.read(d2, i2, c2, nid)["id"] == nid, nid
        print(f"    Npcs.d2o : {len(new_npcs)} PNJ, relecture OK (redémarrage du World nécessaire).")
    if new_sets:
        backup(sets_path)
        d2o_append(sets_path, new_sets)
        d2, i2, c2 = d2o.load(sets_path)
        for sid, _ in new_sets:
            assert d2o.read(d2, i2, c2, sid)["id"] == sid, sid
        print(f"    ItemSets.d2o : {len(new_sets)} panoplie(s), relecture OK (redémarrage du World nécessaire).")
    if texts:
        backup(i18n_path)
        d2i_append(i18n_path, texts)
        tr2 = d2i.load(i18n_path)
        for k, v in texts.items():
            assert tr2(k) == v, k
        print(f"    i18n_fr.d2i : {len(texts)} texte(s) ajouté(s), relecture OK.")
    if icones_sorts:
        # Une icône de sort, c'est UN fichier `sort_<iconId>.png` en 128x128
        # RGBA dans `content/gfx/spells/`. Ces archives sont CHAÎNÉES par une
        # propriété `link` ; on réécrit la DERNIÈRE de la chaîne (celle qui ne
        # pointe sur rien) en lui ajoutant nos fichiers : aucun maillon à
        # créer, aucun lien à retoucher ailleurs.
        import importlib.util
        from PIL import Image
        spec = importlib.util.spec_from_file_location(
            "d2p_ecrire", os.path.join(CLIENT_LIB, "d2p_ecrire.py"))
        d2pw = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(d2pw)
        import d2p as _d2p

        dossier = os.path.join(client, "content", "gfx", "spells")
        derniere = None
        for nom_arch in sorted(os.listdir(dossier)):
            if not nom_arch.endswith(".d2p"):
                continue
            arch = _d2p.D2P(os.path.join(dossier, nom_arch))
            if not arch.properties:            # bout de chaîne : rien à lier
                derniere = os.path.join(dossier, nom_arch)
        if derniere is None:
            raise SystemExit("!! aucune archive de bout de chaîne dans content/gfx/spells")

        arch = _d2p.D2P(derniere)
        fichiers = {n: arch.read(n) for n in arch.files}
        poses = 0
        for icon_id, png in icones_sorts:
            cible = "sort_%d.png" % icon_id
            if cible in fichiers:
                print("    icône de sort %d : déjà présente, sautée." % icon_id)
                continue
            src = png if os.path.isabs(png) else os.path.join(
                os.path.dirname(os.path.abspath(fiche_path)), png)
            if not os.path.exists(src):
                raise SystemExit("!! icône de sort introuvable : " + src)
            img = Image.open(src).convert("RGBA").resize((128, 128), Image.LANCZOS)
            tampon = _io.BytesIO()
            img.save(tampon, "PNG", optimize=True)
            fichiers[cible] = tampon.getvalue()
            poses += 1
        if poses:
            sauvegarde = derniere + ".oneair-bak"
            if not os.path.exists(sauvegarde):
                shutil.copy2(derniere, sauvegarde)
            write_atomic(derniere, d2pw.graver(fichiers, arch.properties))
            # Un index faux ne casse pas le client : il fait DISPARAÎTRE des
            # icônes au hasard, sans une ligne d'erreur. On relit tout.
            relu = _d2p.D2P(derniere)
            if len(relu.files) != len(fichiers):
                raise SystemExit("!! relecture : %d fichiers au lieu de %d"
                                 % (len(relu.files), len(fichiers)))
            for n, contenu in fichiers.items():
                if relu.read(n) != contenu:
                    raise SystemExit("!! relecture : " + n + " diverge")
            print("    icônes de sort : %d posée(s) dans %s, %d fichiers relus à "
                  "l'identique (jeu fermé obligatoire)."
                  % (poses, os.path.basename(derniere), len(relu.files)))

    if icones:
        # Deux fichiers par icône, comme les objets vanilla : <id>.png 60x60 (inventaire,
        # bitmap*.d2p) et <id>.swf 256x256 (aperçu de l'infobulle, vector*.d2p).
        import importlib.util
        from PIL import Image
        spec = importlib.util.spec_from_file_location(
            "mvs", os.path.join(CLIENT_LIB, "art-dofus", "make-vector-swf.py"))
        mvs = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mvs)
        tmp = tempfile.mkdtemp(prefix="icones-")
        for icon_id, png in icones:
            src = png if os.path.isabs(png) else os.path.join(os.path.dirname(os.path.abspath(fiche_path)), png)
            img = Image.open(src).convert("RGBA")
            w, h = img.size
            c = min(w, h)
            img = img.crop(((w - c) // 2, (h - c) // 2, (w - c) // 2 + c, (h - c) // 2 + c))
            img.resize((60, 60), Image.LANCZOS).save(os.path.join(tmp, f"{icon_id}.png"), "PNG", optimize=True)
            big = os.path.join(tmp, f"{icon_id}-256.png")
            img.resize((256, 256), Image.LANCZOS).save(big, "PNG", optimize=True)
            with open(big, "rb") as fh:
                swf = mvs.build_swf(fh.read())
            os.remove(big)
            with open(os.path.join(tmp, f"{icon_id}.swf"), "wb") as fh:
                fh.write(swf)
        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        rc = subprocess.call([sys.executable, os.path.join(CLIENT_LIB, "patch-item-icons.py"),
                              client, tmp, "--add"], env=env)
        print(f"    icônes : png 60x60 + swf 256x256 posés par patch-item-icons.py --add, code {rc} (jeu fermé obligatoire).")

    if want_sql:
        sql_path = os.path.splitext(fiche_path)[0] + ".sql"
        with open(sql_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(sql) + "\n")
        print(f"    SQL écrit : {sql_path}")
        if want_base:
            with open(sql_path, "rb") as fh:
                rc = subprocess.run(
                    ["docker", "exec", "-i", "giny-mysql", "sh", "-c",
                     'mysql --default-character-set=utf8mb4 -uroot -p"$MYSQL_ROOT_PASSWORD" -D giny_world'],
                    stdin=fh, capture_output=True)
            err = rc.stderr.decode(errors="replace").replace(
                "mysql: [Warning] Using a password on the command line interface can be insecure.\n", "")
            print(f"    base locale : code {rc.returncode} {err.strip()}")
            if rc.returncode == 0:
                print("    -> en jeu : `.items` recharge les objets (l'effet maison demande un reboot du World).")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except PermissionError as ex:
        # Le client Dofus tient ses fichiers ouverts : lecture ou remplacement refusés.
        # L'écriture est atomique, donc rien n'est abîmé — il suffit de fermer le jeu.
        raise SystemExit(f"!! fichier du client verrouillé ({getattr(ex, 'filename', '') or ex}) : "
                         "FERME COMPLÈTEMENT LE CLIENT DOFUS puis relance. Rien n'a été abîmé.")
