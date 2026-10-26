#!/usr/bin/env python3
"""Assemble la base de connaissances (Markdown) en une page HTML lisible pour Nykaro :
carte des modules, recettes, fiches de module (repliees), commandes et tables (repliees).

  python construire-page.py   ->  D:\\Ia Local Osatopia\\CARTE-ET-RECETTES.html
"""
import pathlib, re, time, html
import markdown

RACINE = pathlib.Path(r"D:\Dofus Osatopia\ia\connaissance")
SORTIE = pathlib.Path(r"D:\Dofus Osatopia\ia\CARTE-ET-RECETTES.html")
EXT = ["tables", "fenced_code", "sane_lists"]

STYLE = """
  :root { --ink:#1f2328; --muted:#59636e; --line:#d0d7de; --bg:#ffffff; --soft:#f6f8fa;
          --ok:#1a7f37; --okbg:#dafbe1; --info:#0969da; --infobg:#ddf4ff; --warn:#9a6700; --warnbg:#fff8c5; }
  body { margin:0; padding:32px 20px 60px; background:var(--bg); color:var(--ink);
         font:15px/1.55 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  main { max-width:1120px; margin:0 auto; }
  h1 { font-size:26px; margin:0 0 4px; }
  h2 { font-size:21px; margin:40px 0 12px; padding-bottom:6px; border-bottom:2px solid var(--line); }
  h3 { font-size:17px; margin:26px 0 8px; }
  h4 { font-size:15px; margin:18px 0 6px; }
  p { margin:8px 0; }
  .sub { color:var(--muted); margin-bottom:20px; }
  table { border-collapse:collapse; width:100%; margin:10px 0 6px; font-size:13.5px; }
  th, td { border:1px solid var(--line); padding:6px 9px; text-align:left; vertical-align:top; }
  th { background:var(--soft); font-weight:600; }
  .wrap { overflow-x:auto; }
  code { font-family: ui-monospace, "Cascadia Mono", Consolas, monospace; font-size:13px; background:var(--soft); padding:1px 5px; border-radius:4px; }
  pre { background:var(--soft); border:1px solid var(--line); border-radius:6px; padding:12px 14px; overflow-x:auto; }
  pre code { background:none; padding:0; }
  .box { border:1px solid var(--line); border-left-width:5px; border-radius:6px; padding:12px 16px; margin:14px 0; }
  .ok { border-left-color:var(--ok); background:var(--okbg); }
  .info { border-left-color:var(--info); background:var(--infobg); }
  .warn { border-left-color:var(--warn); background:var(--warnbg); }
  details { border:1px solid var(--line); border-radius:6px; padding:8px 14px; margin:8px 0; background:#fff; }
  summary { cursor:pointer; font-weight:600; }
  details[open] summary { margin-bottom:8px; }
  nav { display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 6px; }
  nav a { border:1px solid var(--line); border-radius:999px; padding:3px 12px; text-decoration:none; color:var(--info); background:var(--soft); font-size:13px; }
  .kpi { display:flex; flex-wrap:wrap; gap:10px; margin:12px 0; }
  .kpi div { flex:1 1 140px; border:1px solid var(--line); border-radius:6px; padding:10px 12px; background:var(--soft); }
  .kpi b { display:block; font-size:22px; }
  .small { font-size:13px; color:var(--muted); }
  ul, ol { margin:6px 0 6px 22px; padding:0; } li { margin:4px 0; }
  a { color:var(--info); }
"""


def md(texte: str) -> str:
    texte = re.sub(r"<!--.*?-->", "", texte, flags=re.S)
    h = markdown.markdown(texte, extensions=EXT)
    return h.replace("<table>", '<div class="wrap"><table>').replace("</table>", "</table></div>")


def sans_h1(texte: str) -> str:
    return re.sub(r"^# .*\n", "", texte, count=1)


def titre_h1(texte: str, defaut: str) -> str:
    m = re.search(r"^# (.*)$", texte, flags=re.M)
    return m.group(1).strip() if m else defaut


def main():
    carte = (RACINE / "CARTE-DES-MODULES.md").read_text(encoding="utf-8")
    recettes = sorted((RACINE / "recettes").glob("*.md"))
    fiches = sorted((RACINE / "modules").glob("*.md"))
    commandes = (RACINE / "COMMANDES.md").read_text(encoding="utf-8")
    tables = (RACINE / "TABLES-ET-RECORDS.md").read_text(encoding="utf-8")

    parts = []
    parts.append('<h1>Carte des modules et recettes de débogage</h1>')
    parts.append(f'<p class="sub">Base de connaissances de l\'IA locale Alteria · générée le {time.strftime("%d/%m/%Y %H:%M")} depuis <code>D:\\Ia Local Osatopia\\connaissance\\</code></p>')
    nb_cmd = len(re.findall(r"^\| `\.", commandes, flags=re.M))
    nb_tab = len(re.findall(r"^\| `", tables, flags=re.M))
    parts.append('<div class="kpi">'
                 f'<div><b>{len(fiches)}</b>fiches de module<br><span class="small">rédigées par l\'IA locale, relues</span></div>'
                 f'<div><b>{len(recettes)}</b>recettes de débogage<br><span class="small">une par famille de bug</span></div>'
                 f'<div><b>{nb_cmd}</b>commandes de chat<br><span class="small">code + catalogue</span></div>'
                 f'<div><b>{nb_tab}</b>tables avec leur record</div>'
                 '</div>')
    parts.append('<div class="box ok"><strong>Comment ça s\'utilise.</strong> Un ticket arrive → on cherche la <strong>recette</strong> par symptôme → elle renvoie aux tables, aux commandes et à une ou deux <strong>fiches de module</strong> → la fiche dit où entrer dans le code et quels pièges il contient → les fiches de bug donnent l\'exemple résolu le plus proche. C\'est ce que l\'IA locale lira avant de toucher au code.</div>')
    parts.append('<nav><a href="#recettes">Recettes</a><a href="#carte">Carte des modules</a><a href="#fiches">Fiches de module</a><a href="#commandes">Commandes</a><a href="#tables">Tables</a></nav>')

    parts.append('<h2 id="recettes">Les recettes</h2>')
    parts.append('<p>Chaque recette : symptômes, mécanique, causes habituelles, étapes, preuve, pièges, références. Version texte dans <code>connaissance/recettes/</code>.</p>')
    for r in recettes:
        t = r.read_text(encoding="utf-8")
        parts.append(f'<details><summary>{html.escape(titre_h1(t, r.stem))}</summary>{md(sans_h1(t))}</details>')

    parts.append('<h2 id="carte">La carte des modules</h2>')
    parts.append(md(sans_h1(carte)))

    parts.append('<h2 id="fiches">Les fiches de module</h2>')
    parts.append('<p class="small">Rédigées par Qwen3.8-27B (IA locale) à partir du squelette du code, sans corps de méthode, puis vérifiées (fichiers cités existants, tables citées existantes). Une fiche dit « à vérifier » quand le squelette ne suffit pas.</p>')
    for f in fiches:
        t = f.read_text(encoding="utf-8")
        parts.append(f'<details><summary>{html.escape(titre_h1(t, f.stem))}</summary>{md(sans_h1(t))}</details>')

    parts.append('<h2 id="commandes">Les commandes de chat</h2>')
    parts.append(f'<details><summary>{nb_cmd} commandes, par rôle</summary>{md(sans_h1(commandes))}</details>')
    parts.append('<h2 id="tables">Les tables et leurs records</h2>')
    parts.append(f'<details><summary>{nb_tab} tables portées par un record de l\'ORM</summary>{md(sans_h1(tables))}</details>')

    page = ('<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>Carte et recettes — IA locale Alteria</title>\n<style>' + STYLE + '</style>\n</head>\n<body>\n<main>\n'
            + "\n".join(parts) + '\n</main>\n</body>\n</html>\n')
    SORTIE.write_text(page, encoding="utf-8")
    print(f"{SORTIE} : {len(page)} caracteres, {len(fiches)} fiches, {len(recettes)} recettes")


if __name__ == "__main__":
    main()
