# Dofus Osatopia — la carte du dossier

Projet du serveur privé **Altérya** (Dofus 2.69, saison Osatopia 2). Rangé le 5 septembre 2026, trié le 15, basculé sur le dépôt d'équipe le 19 septembre.

```
D:\Dofus Osatopia\
├── alterya\              ⭐ LE PROJET — copie du dépôt hystoriadev/alterya, on travaille ici
│   └── server\ client\ client-web\ commands\ scripts\ discord-bot\ caddy\ docs\
├── alterya-doc\          la documentation du serveur (à lire en premier : REPRENDRE.md)
│   ├── suivi\                BUGS.md (les fiches ALT-xxx), BUGS-BROFUS.md, relectures
│   ├── journal\              l'histoire : un fichier par mois (+ les pages d'août)
│   ├── outils\               sniffeur de connecteurs, cartographe, sauvegardes
│   ├── transfert\            les lots déjà déployés (archive) + module-nyx\ (sauvegarde du travail maison)
│   ├── pages\                pages vivantes ; sessions\ = recettes datées
│   ├── archives\             la doc d'août figée (tableau de bord, lancement, questions à Gueks)
│   └── images\               logos et illustrations
├── serveur-alteria\      l'ANCIENNE installation — réserve de pièces jusqu'à validation de la bascule
│   └── oneair\               (a fourni au dépôt les SWF et les fichiers de base d'origine)
├── ia\                   tout ce qui sert aux IA (Claude, Antigravity, Codex)
│   ├── connaissance\         recettes de débogage, fiches de module, carte, commandes, tables, index
│   ├── outils\               générateur de fiches, recherche, export des compétences, vérification
│   ├── CARTE-ET-RECETTES.html  la page lisible de la base de connaissances
│   └── archives\ia-locale\   l'essai d'IA locale du 5 septembre (trop lente, gardée pour mémoire)
├── archive-NE-PAS-USE\   l'ancien serveur 2.68, les images, les essais, l'export Discord de Brofus
├── MIGRATION\            ⭐ le kit pour emporter tout le travail maison vers le PC dédié
├── lancer\               les raccourcis : démarrer, jouer, état, arrêter, recompiler
├── sauvegardes\          la copie complète du VPS (20-21 août) et les dumps ; jamais à partager
├── mon-serveur\          le futur serveur perso de Nykaro (identité, pistes)
├── Key client\           la clé de signature du client (sensible, ne pas partager)
├── CLAUDE.md             les instructions de Claude Code
├── AGENTS.md             les instructions d'Antigravity et de Codex (relève de Claude)
└── .agents\skills\       les compétences d'Antigravity (recettes, base de connaissances, sniffeur)
```

## Par où commencer
0. **La bascule vers le dépôt d'équipe** : `alterya-doc\pages\BASCULE-VERS-LE-DEPOT.html` — ce qui est fait, ce qui reste, ce qui risque d'être perdu.
1. **Où on en est** : `alterya-doc\REPRENDRE.md`.
2. **Un bug à traiter** : ouvrir `ia\CARTE-ET-RECETTES.html`, trouver la recette par symptôme.
3. **Piloter le serveur local** : `alterya-doc\CLAUDE.md`, section « Piloter le serveur ».
4. **Les tickets des joueurs** : le board bêta (`C:\MCP\board-beta`, raccourci « Board bêta Altérya » sur le bureau).

## Les trois IA
| | Quand | Où sont ses instructions |
|---|---|---|
| Claude Code | par défaut | `CLAUDE.md` + `alterya-doc\CLAUDE.md` |
| Antigravity (Gemini) | quand Claude n'a plus de tokens | `AGENTS.md` + `.agents\skills\` (14 compétences) ; MCP dans `~\.gemini\config\mcp_config.json` |
| Codex (GPT, app ChatGPT ou `codex`) | idem, ouvrir le dossier `D:\Dofus Osatopia` | `AGENTS.md` + `.agents\skills\` ; MCP enregistrés par `codex mcp add` (ia-osatopia, discord-search, discord-admin) |
| MCP `ia-osatopia` | pour tous : recherche dans la base, lecture déléguée | `C:\MCP\local-ia-mcp` + `ia\outils\connaissance.py` |

Règles communes : local d'abord, preuve en jeu, jamais de destruction en base, jamais la VM sans Nykaro.
