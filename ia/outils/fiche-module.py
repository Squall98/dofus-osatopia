#!/usr/bin/env python3
"""Fait rediger par l'IA locale (Ollama, osatopia-coder) une fiche de module a partir du
squelette du code : fichiers, classes, attributs, signatures publiques. Pas de corps de methode.

  python fiche-module.py <dossier[,dossier2,...]> <nom-de-fiche> [--think low|medium]
                         [--max 60000] [--tables "..."] [--fiches "..."] [--note "..."] [--dry]

Ecrit connaissance/modules/<nom-de-fiche>.md et affiche le temps.
"""
import sys, re, json, time, pathlib, urllib.request, argparse

RACINE_GINY = pathlib.Path(r"D:\Dofus Osatopia\serveur-alteria\oneair\server\giny\Sources")
SORTIE = pathlib.Path(r"D:\Dofus Osatopia\ia\connaissance\modules")
OLLAMA = "http://127.0.0.1:11434/api/chat"
MODELE = "osatopia-coder"

RE_GARDE = re.compile(
    r"^\s*(namespace\s+\S+"
    r"|(public|internal|protected|private)?\s*(static\s+|abstract\s+|sealed\s+|partial\s+)*(class|interface|enum|record)\s+\w+[^{]*"
    r"|\[[A-Z]\w*(\([^\]]*\))?\]\s*$"
    r"|(public|internal|protected)\s+[^=;{]*\([^;{]*\)\s*(\{|=>|$))"
)


def squelette(dossier, plafond):
    """Retourne (texte, nombre de fichiers) : pour chaque .cs, les lignes de structure."""
    blocs, total, n = [], 0, 0
    for f in sorted(dossier.rglob("*.cs")):
        chemin = f.as_posix()
        if ".bak" in f.name or "/obj/" in chemin or "/bin/" in chemin:
            continue
        n += 1
        lignes = []
        for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if RE_GARDE.match(l):
                lignes.append(l.strip()[:160])
        rel = f.relative_to(RACINE_GINY).as_posix()
        bloc = "### " + rel + "\n" + "\n".join(lignes[:80])
        if total + len(bloc) > plafond:
            blocs.append("### " + rel + "\n(coupe : plafond atteint)")
            continue
        blocs.append(bloc)
        total += len(bloc)
    return "\n\n".join(blocs), n


SYSTEME = ("Tu es l'assistant technique du serveur Dofus 2.69 Alteria (emulateur C# Giny + couche OneAir/Osatopia). "
           "Tu rediges en francais, precis, sans invention : cite uniquement les classes, methodes, tables et fichiers "
           "presents dans le squelette fourni ou dans la liste des tables connues. Si une information n'est pas la, "
           "ecris 'a verifier'.")

GABARIT = """Redige une FICHE DE MODULE en Markdown, en francais, a partir du squelette de code ci-dessous.
Structure obligatoire (garde exactement ces titres) :

# Module : {nom}
## Role en une phrase
## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)
## Points d'entree (classes/methodes par lesquelles on arrive : handlers, managers, commandes)
## Tables et donnees touchees (uniquement les tables connues listees ou visibles via [Table(...)] ; sinon 'a verifier')
## Fichiers OneAir (couche Osatopia/Alteria) et leur role
## Ce qu'il faut savoir pour deboguer ici (3 a 6 puces concretes : ou logger, quoi verifier en base, pieges visibles dans le code)
## Commandes de chat exposees ([ChatCommand] visibles, avec le role requis)

Contraintes : 250 a 500 mots. Pas de code. Pas de paraphrase du squelette : de la synthese.

SQUELETTE ({nb_fichiers} fichiers .cs, dossiers {dossier}) :
{squelette}
"""


def appeler(prompt, think, timeout=900):
    corps = {
        "model": MODELE, "stream": False, "keep_alive": "30m", "think": think,
        "messages": [{"role": "system", "content": SYSTEME}, {"role": "user", "content": prompt}],
        "options": {"num_predict": 4096},
    }
    req = urllib.request.Request(OLLAMA, data=json.dumps(corps).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    return d.get("message", {}).get("content", "").strip(), time.time() - t0, d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dossier", help="un ou plusieurs dossiers (relatifs a Sources/) separes par des virgules")
    ap.add_argument("nom")
    ap.add_argument("--think", default="low")
    ap.add_argument("--max", type=int, default=60000)
    ap.add_argument("--tables", default="")
    ap.add_argument("--fiches", default="")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    dossiers = [d.strip() for d in a.dossier.split(",") if d.strip()]
    parts, nb = [], 0
    for d in dossiers:
        sq1, nb1 = squelette(RACINE_GINY / d, a.max // len(dossiers))
        parts.append(sq1)
        nb += nb1
    sep = chr(10) + chr(10)
    sq = sep.join(parts)
    if a.tables:
        sq = "TABLES CONNUES (source : base locale giny_world ; a utiliser telles quelles, ne pas en inventer d'autres) : " + a.tables + sep + sq
    if a.fiches:
        sq = "FICHES DE BUG LIEES (registre alterya-doc/suivi/BUGS.md) : " + a.fiches + chr(10) + sq
    if a.note:
        sq = "NOTE DE CONTEXTE : " + a.note + chr(10) + sq

    prompt = GABARIT.format(nom=a.nom, nb_fichiers=nb, dossier=a.dossier, squelette=sq)
    print(f"[{a.nom}] {nb} fichiers, squelette {len(sq)} caracteres, prompt ~{len(prompt) // 4} tokens", flush=True)
    if a.dry:
        print(sq[:3000])
        return
    texte, dt, d = appeler(prompt, a.think)
    SORTIE.mkdir(parents=True, exist_ok=True)
    entete = (f"<!-- fiche generee par l'IA locale ({MODELE}, reflexion {a.think}) le {time.strftime('%Y-%m-%d %H:%M')} "
              f"a partir du squelette de {a.dossier} ({nb} fichiers) ; relue par Claude avant usage -->" + sep)
    (SORTIE / f"{a.nom}.md").write_text(entete + texte + chr(10), encoding="utf-8")
    ev = d.get("eval_count", 0)
    pe = d.get("prompt_eval_count", 0)
    print(f"[{a.nom}] OK en {dt:.0f} s - {pe} tokens lus, {ev} tokens ecrits -> {SORTIE / (a.nom + '.md')}", flush=True)


if __name__ == "__main__":
    main()
