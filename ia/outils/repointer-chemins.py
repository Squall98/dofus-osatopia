#!/usr/bin/env python3
"""Repointe les chemins apres le rangement du 5 septembre 2026 :
   alteria -> alterya-doc, ancien-2.68 -> archive-NE-PAS-USE/ancien-2.68, D:\\Ia Local Osatopia -> D:\\Dofus Osatopia\\ia.
Relancable sans danger (idempotent)."""
import pathlib, re

racine = pathlib.Path(r"D:\Dofus Osatopia")
ext_ok = (".md", ".py", ".ps1", ".sh", ".bat", ".html", ".json", ".txt")
cibles = list((racine / "ia").rglob("*")) + list((racine / ".agents").rglob("*"))
cibles += [racine / "AGENTS.md", racine / "CLAUDE.md", racine / "README.md"]
cibles += list((racine / "alterya-doc").rglob("*"))

remps = [
    ("D:\\Ia Local Osatopia\\connaissance", "D:\\Dofus Osatopia\\ia\\connaissance"),
    ("D:\\Ia Local Osatopia\\outils", "D:\\Dofus Osatopia\\ia\\outils"),
    ("D:/Dofus Osatopia/ia/connaissance", "D:/Dofus Osatopia/ia/connaissance"),
    ("D:/Dofus Osatopia/ia/outils", "D:/Dofus Osatopia/ia/outils"),
    ("D:\\Ia Local Osatopia", "D:\\Dofus Osatopia\\ia\\archives\\ia-locale"),
    ("D:/Dofus Osatopia/ia/archives/ia-locale", "D:/Dofus Osatopia/ia/archives/ia-locale"),
    ("D:\\Dofus Osatopia\\alteria\\", "D:\\Dofus Osatopia\\alterya-doc\\"),
    ("D:/Dofus Osatopia/alterya-doc/", "D:/Dofus Osatopia/alterya-doc/"),
    ("D:\\Dofus Osatopia\\ancien-2.68", "D:\\Dofus Osatopia\\archive-NE-PAS-USE\\ancien-2.68"),
    ("/d/Dofus Osatopia/alterya-doc/", "/d/Dofus Osatopia/alterya-doc/"),
]
re_rel = re.compile(r"(?<![\w/\\.-])alteria([/\\])(CLAUDE\.md|suivi|journal|outils|transfert|pages|gueks|communication|REPRENDRE|TABLEAU|docs|README)")
re_old = re.compile(r"(?<![\w/\\.-])ancien-2\.68([/\\])")

n_f = 0
for p in cibles:
    if not p.is_file() or p.suffix.lower() not in ext_ok or p.name == "index.json":
        continue
    try:
        s = p.read_text(encoding="utf-8")
    except Exception:
        continue
    o = s
    for a, b in remps:
        s = s.replace(a, b)
    s = re_rel.sub(r"alterya-doc\1\2", s)
    s = re_old.sub(r"archive-NE-PAS-USE/ancien-2.68\1", s)
    if s != o:
        p.write_text(s, encoding="utf-8")
        n_f += 1
print(f"{n_f} fichiers repointes")

# connaissance.py : ses racines
c = racine / "ia" / "outils" / "connaissance.py"
s = c.read_text(encoding="utf-8")
s = s.replace('RACINE_IA = pathlib.Path(r"D:\\Dofus Osatopia\\ia\\archives\\ia-locale")', 'RACINE_IA = pathlib.Path(r"D:\\Dofus Osatopia\\ia")')
s = s.replace('(RACINE_IA / "docs", "15-*.md", "plan"),', '(RACINE_IA / "archives" / "ia-locale" / "docs", "15-*.md", "plan"),')
s = s.replace('(RACINE_IA / "docs", "16-*.md", "profil"),', '(RACINE_IA / "archives" / "ia-locale" / "docs", "16-*.md", "profil"),')
s = s.replace('RACINES_LISIBLES = [RACINE_IA / "connaissance", RACINE_IA / "docs",', 'RACINES_LISIBLES = [RACINE_IA / "connaissance", RACINE_IA / "archives",')
c.write_text(s, encoding="utf-8")
print("connaissance.py :", "RACINE_IA = pathlib.Path(r\"D:\\Dofus Osatopia\\ia\")" in s, "alterya-doc" in s)
