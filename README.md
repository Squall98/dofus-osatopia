# Dofus Osatopia / Altérya — documentation et outils

📖 **Présentation illustrée** : https://nykaro.fr/mes-pages/p/162 (copie privée) (aussi dans `docs/index.html`)


Le travail fait autour du serveur privé **Altérya** (Dofus 2.69, saison Osatopia 2), de l'été à l'automne 2026 : documentation du serveur, base de connaissances pour les IA, bot de vote, lanceurs et outils.

Ce dépôt est une **version épurée** (26/10/2026). Il ne contient pas le serveur lui-même, les fichiers du jeu (propriété d'Ankama), les sauvegardes de base de données, ni aucun mot de passe. Les secrets sont remplacés par `XXX` et les adresses des serveurs par `IP-DU-SERVEUR`.

## Contenu

| Dossier | Ce qu'il contient |
|---|---|
| `alterya-doc/` | La documentation du serveur. À lire en premier : `REPRENDRE.md`. Aussi `CREER-UN-ALTERE-DE-A-A-Z.md`, `suivi/` (bugs et relectures), `journal/` (l'historique, un fichier par mois), `pages/` (pages et recettes), `outils/` (cartographe, sauvegardes, client local…). |
| `ia/` | La base de connaissances pour les IA : recettes de débogage, fiches de module, carte, commandes, tables, index. Page lisible : `ia/CARTE-ET-RECETTES.html`. |
| `Bot_Vote_Dofus/` | Bot de vote du serveur : code Python, tableau de bord, cahier des charges, installation, services systemd. Copier `config.example.json` en `config.json`. |
| `lancer/` | Les 10 raccourcis du serveur local : démarrer, jouer, état, arrêter, recompiler, mettre à jour depuis la VM, panel admin… |
| `MIGRATION/` | Le kit pour emporter le travail maison vers un autre PC. |
| `mon-serveur/` | Les pistes pour un futur serveur perso. |
| `Dofus Osatopia-unity/` | Un petit essai de protocole en C#. |
| `.agents/`, `AGENTS.md` | Les consignes et compétences données aux IA (Antigravity, Codex) qui travaillaient sur le projet. |
| `Créer un altéré de A à Z.pdf` | Le guide de création d'un monstre altéré, en PDF. |

## Ce qui n'est pas ici

- Le code du serveur : il vit dans le dépôt de l'équipe (`hystoriadev/alterya`).
- Les fichiers du client et du jeu (Ankama), les sauvegardes et les exports Discord : gardés hors ligne.

## Remarques

- Les chemins (`D:\Dofus Osatopia\…`) et adresses viennent de l'installation d'origine : à adapter.
- Dépôt privé pour l'instant.
