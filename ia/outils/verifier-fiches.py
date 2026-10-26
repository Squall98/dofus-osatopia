#!/usr/bin/env python3
"""Verifie les fiches de module generees par l'IA locale :
 - chaque fichier .cs cite existe-t-il dans les sources ?
 - chaque nom de table cite existe-t-il dans la base locale (liste passee en argument) ?
Rapporte par fiche ce qui est douteux. Ne modifie rien.

  python verifier-fiches.py <fichier-liste-tables.txt>
"""
import re, sys, pathlib

RACINE = pathlib.Path(r"D:\Dofus Osatopia\serveur-alteria\oneair\server\giny\Sources")
FICHES = pathlib.Path(r"D:\Dofus Osatopia\ia\connaissance\modules")

tables = set()
if len(sys.argv) > 1:
    tables = set(l.strip() for l in pathlib.Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines() if l.strip())

# index des fichiers .cs par nom de base
index = {}
for f in RACINE.rglob("*.cs"):
    if ".bak" in f.name or "/obj/" in f.as_posix():
        continue
    index.setdefault(f.name, []).append(f.relative_to(RACINE).as_posix())

total_doute = 0
for fiche in sorted(FICHES.glob("*.md")):
    t = fiche.read_text(encoding="utf-8", errors="replace")
    doutes = []
    for m in set(re.findall(r"`([A-Za-z0-9_/.\\-]+\.cs)`", t)):
        nom = m.replace("\\", "/").split("/")[-1]
        if nom not in index:
            doutes.append(f"fichier inconnu : {m}")
    if tables:
        for m in set(re.findall(r"`([a-z][a-z0-9_]{3,})`", t)):
            if "_" in m and m not in tables and not m.startswith("oneair_") and m.upper() != m:
                # ressemble a un nom de table (minuscules + underscore) mais n'existe pas
                if not any(m in ln for ln in index):
                    doutes.append(f"table inconnue ? {m}")
    mots = len(t.split())
    etat = "OK" if not doutes else f"{len(doutes)} doute(s)"
    print(f"{fiche.name:45s} {mots:5d} mots  {etat}")
    for d in doutes:
        print("    - " + d)
    total_doute += len(doutes)
print(f"\n{total_doute} doute(s) au total sur {len(list(FICHES.glob('*.md')))} fiches")
