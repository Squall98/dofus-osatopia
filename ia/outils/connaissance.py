#!/usr/bin/env python3
"""Base de connaissances cherchable de l'IA locale Alteria.

Indexe des documents Markdown/HTML en morceaux (par titre, ~1400 caracteres), les vectorise avec
`nomic-embed-text` via Ollama, et repond a une question par les morceaux les plus proches
(cosinus + bonus lexical). Bibliotheque standard uniquement : utilisable depuis le MCP.

  python connaissance.py indexer            # (re)construit connaissance/index/index.json, incrementiel
  python connaissance.py chercher "question" [k]
  python connaissance.py lister
"""
import sys, re, json, math, hashlib, pathlib, time, html, urllib.request, unicodedata

RACINE_IA = pathlib.Path(r"D:\Dofus Osatopia\ia")
RACINE_PROJET = pathlib.Path(r"D:\Dofus Osatopia")
INDEX = RACINE_IA / "connaissance" / "index" / "index.json"
OLLAMA = "http://127.0.0.1:11434"
MODELE_EMB = "nomic-embed-text"
TAILLE_MORCEAU = 1400
MIN_MORCEAU = 80

# (racine, motif glob, etiquette de source)
SOURCES = [
    (RACINE_IA / "connaissance", "recettes/*.md", "recette"),
    (RACINE_IA / "connaissance", "modules/*.md", "module"),
    (RACINE_IA / "connaissance", "*.md", "carte"),
    (RACINE_IA / "archives" / "ia-locale" / "docs", "15-*.md", "plan"),
    (RACINE_IA / "archives" / "ia-locale" / "docs", "16-*.md", "profil"),
    (RACINE_PROJET / "alterya-doc", "CLAUDE.md", "guide-alteria"),
    (RACINE_PROJET / "alterya-doc", "REPRENDRE.md", "etat"),
    (RACINE_PROJET / "alterya-doc" / "suivi", "BUGS.md", "fiche-bug"),
    (RACINE_PROJET / "alterya-doc" / "journal", "*.html", "journal"),
    (RACINE_PROJET / "alterya-doc" / "journal", "*.md", "journal"),
    (RACINE_PROJET / "alterya-doc" / "outils" / "sniffeur", "PASSATION-IA.md", "sniffeur"),
    (RACINE_PROJET / "alterya-doc" / "outils" / "sniffeur", "GUIDE-BRANCHER-UN-SERVEUR.md", "sniffeur"),
    (RACINE_PROJET / "alterya-doc" / "transfert", "LISEZ-MOI.md", "deploiement"),
    (RACINE_PROJET / "serveur-alteria" / "oneair", "CLAUDE.md", "guide-gueks"),
]
# Dossiers dont on peut lire un document en entier (outil lire_document)
RACINES_LISIBLES = [RACINE_IA / "connaissance", RACINE_IA / "archives", RACINE_PROJET / "alterya-doc", RACINE_PROJET / "serveur-alteria" / "oneair" / "CLAUDE.md"]


# ------------------------------------------------------------------ texte

def _sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def _texte_de(chemin):
    t = chemin.read_text(encoding="utf-8", errors="replace")
    if chemin.suffix.lower() == ".html":
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
        t = re.sub(r"<h([1-4])[^>]*>(.*?)</h\1>", lambda m: "\n" + "#" * int(m.group(1)) + " " + m.group(2) + "\n", t, flags=re.S | re.I)
        t = re.sub(r"</(p|li|tr|div|br)>", "\n", t, flags=re.I)
        t = re.sub(r"<[^>]+>", " ", t)
        t = html.unescape(t)
        t = re.sub(r"[ \t]+", " ", t)
        t = re.sub(r"\n\s*\n+", "\n\n", t)
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    return t


def _morceaux(texte, source, etiquette):
    """Decoupe par titres puis par paragraphes, en gardant le chemin des titres."""
    lignes = texte.splitlines()
    sections, titres, courant = [], [], []
    for l in lignes:
        m = re.match(r"^(#{1,4})\s+(.*)$", l)
        if m:
            if courant:
                sections.append((" › ".join(titres), "\n".join(courant)))
            niveau = len(m.group(1))
            titres = titres[: niveau - 1] + [m.group(2).strip()]
            courant = []
        else:
            courant.append(l)
    if courant:
        sections.append((" › ".join(titres), "\n".join(courant)))
    out = []
    for titre, corps in sections:
        corps = corps.strip()
        if len(corps) < MIN_MORCEAU:
            continue
        paras = re.split(r"\n\s*\n", corps)
        bloc = ""
        for p in paras:
            if len(bloc) + len(p) + 2 > TAILLE_MORCEAU and bloc:
                out.append({"source": source, "type": etiquette, "titre": titre, "texte": bloc.strip()})
                bloc = ""
            if len(p) > TAILLE_MORCEAU:  # paragraphe geant (tableau) : coupe brute
                for i in range(0, len(p), TAILLE_MORCEAU):
                    out.append({"source": source, "type": etiquette, "titre": titre, "texte": p[i:i + TAILLE_MORCEAU].strip()})
                continue
            bloc += p + "\n\n"
        if bloc.strip():
            out.append({"source": source, "type": etiquette, "titre": titre, "texte": bloc.strip()})
    return [m for m in out if len(m["texte"]) >= MIN_MORCEAU]


# ------------------------------------------------------------------ vecteurs

def _embed(textes, prefixe):
    corps = json.dumps({"model": MODELE_EMB, "input": [prefixe + t for t in textes]}).encode()
    req = urllib.request.Request(OLLAMA + "/api/embed", data=corps, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["embeddings"]


def _cos(a, b):
    num = sum(x * y for x, y in zip(a, b))
    da = math.sqrt(sum(x * x for x in a)) or 1.0
    db = math.sqrt(sum(y * y for y in b)) or 1.0
    return num / (da * db)


# ------------------------------------------------------------------ index

def _charger():
    if not INDEX.exists():
        return {"docs": {}, "morceaux": []}
    return json.loads(INDEX.read_text(encoding="utf-8"))


def indexer(verbeux=True):
    ancien = _charger()
    anciens_par_doc = {}
    for m in ancien.get("morceaux", []):
        anciens_par_doc.setdefault(m["source"], []).append(m)
    docs, morceaux, a_vectoriser = {}, [], []
    for racine, motif, etiquette in SOURCES:
        for f in sorted(racine.glob(motif)):
            if not f.is_file():
                continue
            source = str(f)
            h = hashlib.sha1(f.read_bytes()).hexdigest()
            docs[source] = {"hash": h, "type": etiquette}
            if ancien.get("docs", {}).get(source, {}).get("hash") == h and source in anciens_par_doc:
                morceaux.extend(anciens_par_doc[source])
                continue
            nouveaux = _morceaux(_texte_de(f), source, etiquette)
            for n in nouveaux:
                a_vectoriser.append(n)
            morceaux.extend(nouveaux)
            if verbeux:
                print(f"  {etiquette:14s} {f.name:45s} {len(nouveaux):4d} morceaux", flush=True)
    if a_vectoriser:
        t0 = time.time()
        for i in range(0, len(a_vectoriser), 32):
            lot = a_vectoriser[i:i + 32]
            vecs = _embed([m["titre"] + "\n" + m["texte"] for m in lot], "search_document: ")
            for m, v in zip(lot, vecs):
                m["vec"] = [round(x, 5) for x in v]
            if verbeux:
                print(f"  vectorisation {min(i + 32, len(a_vectoriser))}/{len(a_vectoriser)}", flush=True)
        if verbeux:
            print(f"  {len(a_vectoriser)} morceaux vectorises en {time.time() - t0:.0f} s")
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(json.dumps({"docs": docs, "morceaux": morceaux, "modele": MODELE_EMB, "date": time.strftime("%Y-%m-%d %H:%M")}, ensure_ascii=False), encoding="utf-8")
    if verbeux:
        print(f"index : {len(docs)} documents, {len(morceaux)} morceaux -> {INDEX}")
    return len(docs), len(morceaux)


_cache = {"mtime": None, "index": None}


def _index():
    mt = INDEX.stat().st_mtime if INDEX.exists() else None
    if _cache["index"] is None or _cache["mtime"] != mt:
        _cache["index"] = _charger()
        _cache["mtime"] = mt
    return _cache["index"]


def _mots(q):
    return [w for w in re.findall(r"[a-z0-9_]{4,}", _sans_accents(q.lower()))]


def chercher(question, k=6, type_filtre=""):
    """Retourne les k morceaux les plus proches : liste de dicts (score, source, type, titre, texte)."""
    idx = _index()
    morceaux = [m for m in idx.get("morceaux", []) if "vec" in m and (not type_filtre or m["type"] == type_filtre)]
    if not morceaux:
        return []
    qv = _embed([question], "search_query: ")[0]
    mots = _mots(question)
    res = []
    for m in morceaux:
        s = _cos(qv, m["vec"])
        if mots:
            corps = _sans_accents((m["titre"] + " " + m["texte"]).lower())
            hits = sum(1 for w in mots if w in corps)
            s += min(0.12, 0.03 * hits)
        res.append((s, m))
    res.sort(key=lambda x: -x[0])
    return [{"score": round(s, 3), "source": m["source"], "type": m["type"], "titre": m["titre"], "texte": m["texte"]} for s, m in res[:k]]


def formater(resultats, longueur=900):
    if not resultats:
        return "Aucun resultat (index vide ? lancer : python outils/connaissance.py indexer)."
    blocs = []
    for i, r in enumerate(resultats, 1):
        src = r["source"].replace(str(RACINE_PROJET), "[projet]").replace(str(RACINE_IA), "[ia]")
        t = r["texte"] if len(r["texte"]) <= longueur else r["texte"][:longueur] + " […]"
        blocs.append(f"### {i}. {r['titre'] or '(sans titre)'}  — {r['type']} · {src} · score {r['score']}\n{t}")
    return "\n\n".join(blocs)


def lister():
    lignes = ["Recettes (connaissance/recettes) :"]
    for f in sorted((RACINE_IA / "connaissance" / "recettes").glob("*.md")):
        t = f.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"^# (.*)$", t, flags=re.M)
        lignes.append(f"  - {f.name} : {m.group(1) if m else ''}")
    lignes.append("Fiches de module (connaissance/modules) :")
    for f in sorted((RACINE_IA / "connaissance" / "modules").glob("*.md")):
        t = f.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"## R[oô]le en une phrase\s*\n+(.+)", t)
        lignes.append(f"  - {f.stem} : {(m.group(1).strip()[:140] if m else '')}")
    lignes.append("Autres : connaissance/CARTE-DES-MODULES.md, COMMANDES.md, TABLES-ET-RECORDS.md ; alterya-doc/suivi/BUGS.md ; serveur-alteria/oneair/CLAUDE.md (guide de Gueks)")
    return "\n".join(lignes)


def lire(chemin, debut=0, longueur=6000):
    """Lit un document de la base (chemin absolu ou relatif a connaissance/)."""
    p = pathlib.Path(chemin)
    if not p.is_absolute():
        p = RACINE_IA / "connaissance" / chemin
    p = p.resolve()
    if not any(str(p).startswith(str(r.resolve())) for r in RACINES_LISIBLES):
        return f"Refus : {p} n'est pas dans la base de connaissances."
    if not p.is_file():
        return f"Introuvable : {p}"
    t = _texte_de(p)
    fin = min(len(t), debut + longueur)
    suite = f"\n\n[... {len(t) - fin} caracteres restants : relancer avec debut={fin}]" if fin < len(t) else ""
    return t[debut:fin] + suite


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if len(sys.argv) < 2:
        print(__doc__)
    elif sys.argv[1] == "indexer":
        indexer()
    elif sys.argv[1] == "chercher":
        k = int(sys.argv[3]) if len(sys.argv) > 3 else 6
        print(formater(chercher(sys.argv[2], k)))
    elif sys.argv[1] == "lister":
        print(lister())
