#!/usr/bin/env python3
"""Exporte les recettes de la base de connaissances en competences Antigravity / Codex
(.agents/skills/<nom>/SKILL.md dans D:\\Dofus Osatopia), plus une competence « base de connaissances ».
Relancable : reecrit les fichiers a chaque fois (source de verite = connaissance/recettes/*.md).
"""
import re, pathlib, shutil

RECETTES = pathlib.Path(r"D:\Dofus Osatopia\ia\connaissance\recettes")
CIBLE = pathlib.Path(r"D:\Dofus Osatopia\.agents\skills")



def description_de(texte):
    """Prend les symptomes reconnaissables (les puces) comme description d'activation."""
    m = re.search(r"## Sympt[oô]mes reconnaissables\s*\n(.*?)(?=\n## )", texte, flags=re.S)
    puces = []
    if m:
        for l in m.group(1).splitlines():
            l = l.strip().lstrip("-• ").strip()
            if l:
                puces.append(re.sub(r"[*`]", "", l))
    d = " ; ".join(puces)[:600]
    return d


def main():
    CIBLE.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(RECETTES.glob("*.md")):
        t = f.read_text(encoding="utf-8")
        titre = re.search(r"^# (.*)$", t, flags=re.M).group(1)
        num = f.name[:2]
        nom = "recette-" + num + "-" + f.stem[3:]
        nom = re.sub(r"[^a-z0-9-]", "-", nom.lower())
        d = CIBLE / nom
        d.mkdir(parents=True, exist_ok=True)
        desc = ("Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes : "
                + description_de(t) + " Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.")
        front = "---\nname: " + nom + "\ndescription: >-\n  " + desc.replace("\n", " ") + "\n---\n\n"
        corps = t.replace("# " + titre, "# " + titre + "\n\n> Source : `" + str(f) + "` (base de connaissances de l'IA locale, D:\\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).", 1)
        (d / "SKILL.md").write_text(front + corps, encoding="utf-8")
        n += 1
        print(f"  {nom}")
    # competence transversale : la base de connaissances
    d = CIBLE / "base-de-connaissances-alteria"
    d.mkdir(parents=True, exist_ok=True)
    (d / "SKILL.md").write_text("""---
name: base-de-connaissances-alteria
description: >-
  A utiliser au debut de tout ticket ou question sur le serveur Alteria (Dofus 2.69, emulateur Giny + OneAir) :
  explique ou chercher avant de lire du code (recettes, fiches de module, fiches de bug ALT/DOF, journaux, guides),
  et comment se servir des outils MCP ia-osatopia (chercher_connaissance, lister_connaissance, lire_document,
  analyser_fichier) et des fichiers de D:\\Ia Local Osatopia\\connaissance.
---

# La base de connaissances d'Alteria

## Dans quel ordre chercher
1. `chercher_connaissance(question)` (MCP `ia-osatopia`) avec les mots du ticket : renvoie les passages les plus proches parmi les recettes, les 31 fiches de module, les 48 fiches `ALT-xxx` et 87 `DOF-xxx`, les journaux de journee, le guide du projet et celui de Gueks. Filtre possible : `type_filtre` = `recette`, `module`, `fiche-bug`, `journal`, `guide-gueks`, `guide-alteria`.
2. `lire_document("recettes/0N-….md")` pour lire la recette entiere ; `lire_document("modules/<fiche>.md")` pour un module.
3. `D:\\Ia Local Osatopia\\connaissance\\CARTE-DES-MODULES.md` : quel dossier, quelles tables, quelle recette pour chaque module. `COMMANDES.md` : les 220 commandes de chat (role, signature, fichier). `TABLES-ET-RECORDS.md` : table -> record -> fichier.
4. `D:\\Dofus Osatopia\\alteria\\suivi\\BUGS.md` : l'exemple resolu le plus proche, avec sa preuve.

## Deleguer la lecture des gros fichiers
`analyser_fichier(chemin, question)` et `analyser_plusieurs(question, chemins)` font lire les fichiers par le modele local (Qwen3.8 sur la RTX 5090) et ne renvoient qu'une reponse courte : a preferer a la lecture directe d'un fichier de plus de 300 lignes.

## Regles a retenir
- Le journal `unhandled_log` raconte l'histoire, pas le present : relire le code actuel avant de conclure.
- Chercher le mot du code (`modster`, `[ChatCommand("nom"`), pas celui du joueur.
- Rien n'est corrige sans preuve en jeu ; « je ne sais pas » vaut mieux qu'une regle inventee.

## Regenerer l'index apres une modification de la base
`python "D:\\Ia Local Osatopia\\outils\\connaissance.py" indexer` (incrementiel, ~20 s).
""", encoding="utf-8")
    print(f"  base-de-connaissances-alteria\n{n + 1} competences -> {CIBLE}")


if __name__ == "__main__":
    main()
