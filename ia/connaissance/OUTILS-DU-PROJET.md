# Les outils du projet Altérya — catalogue pour les IA

*Rédigé le 5 septembre 2026. Tout ce que Nykaro et Claude ont construit ou installé pour faire tourner, tester,
déboguer et administrer le serveur. Pour chaque outil : à quoi il sert, où il est, comment on s'en sert, qui
l'utilise. Les chemins sont relatifs à `D:\Dofus Osatopia\` sauf mention contraire.*

## 1. Observer le jeu et relever la vérité

| Outil | Où | Sert à | Comment |
|---|---|---|---|
| **Sniffeur de connecteurs** | `alterya-doc\outils\sniffeur\` | relever sur un serveur de référence (Otopia, Retrozia, Arcadia) ou sur Altérya ce que fait une porte, un soleil, un bord de carte, un PNJ : carte et cellule d'arrivée, template, action | Nykaro lance le `.bat` du profil (page web 8770 Retrozia, 8771 Altérya, 8772 Arcadia), joue, clique démarrer/stop, colle la fiche « Connecteurs relevés ». L'IA la traduit en commandes (`PASSATION-IA.md`). Compétence `sniffeur-connecteurs`. |
| **Cartographe Altérya** | `alterya-doc\outils\cartographe\` (`Cartographe.bat`, page locale port 8765) | voir une carte cellule par cellule avec ce qu'elle contient réellement (lu sur la VM par SSH), poser des corrections (PNJ, soleils, zaaps, ressources), **auditer une zone ou tout le serveur** (« sortie morte » = carte d'arrivée absente), produire un rapport, le SQL, ou l'appliquer sur la VM | Nykaro tape un id de carte ou des coordonnées, clique les cellules, « Copier le rapport » ou « JSON » (pour `apply-fix.py`). « Appliquer sur la VM » écrit en prod : geste de Nykaro. |
| **API d'audit** | `http://127.0.0.1:19000/OneAirAudit/` (local ou VM) | les chiffres mesurés : `resume` (couverture des effets), `sort?id=N` (un sort tel que le serveur le lit), `porteurs?effet=N` (clé `sorts`), `effets` | lecture HTTP, par n'importe quelle IA. Avant de mesurer un effet, vérifier qu'il a un porteur dans 26000-28999. |
| **Journal des dégâts** | variable `ONEAIR_JOURNAL_DEGATS=1` dans `.env` | une ligne par coup porté en combat (tour, sort, critique, PV perdus) : rend mesurable une partie jouée à la main | `docker logs giny-world 2>&1 \| grep "OneAir/Degats"` |
| **Journal des actions non gérées** | table `unhandled_log`, panneau `http://localhost/admin#unhandled` (bouton « Copier pour Claude »), export CSV | tout geste de joueur que le serveur ne sait pas exécuter | recette 04 |
| **Robot de test** | `serveur-alteria\robot\` (source), `serveur-alteria\runtime\robot-preuves\` (binaire) | un client sans écran qui se connecte, joue des scénarios et mesure : modes `alteredegats` (Tapipou 7410, référence 35 PV), `trousseau`, campagnes M/C, `Chatiment`, `Duo`… | `dotnet publish -c Release -r win-x64 --self-contained true -o ../runtime/robot-preuves` pour le republier. Il ne voit ni barre de sorts ni infobulle : ce qui se juge à l'œil demande Nykaro. |
| **État du serveur** | `alterya-doc\pages\ETAT-DU-SERVEUR.html`, remesuré par `outils\rafraichir-etat.ps1` | des chiffres **datés** sur la complétude (PNJ, cartes, effets) | `pwsh alterya-doc\outils\rafraichir-etat.ps1` |

## 2. Administrer et tester en jeu

| Outil | Où | Sert à | Comment |
|---|---|---|---|
| **Commandes de chat** | 220 commandes, catalogue `ia\connaissance\COMMANDES.md`, page `alterya-doc\pages\COMMANDES-ADMIN.html` | téléporter, spawner, placer un PNJ (`.npclist`, `.mvnpc`, `.mvnpccell`, `.unpinnpc`), câbler une porte (`.doors`, `.sun`, `.craft`), traverser un combat (`.nuke`), tester une quête (`.queststate`, `.questreset`), le trousseau (`.trousseau`) | en jeu, préfixe `.` ; rôle 5 = admin, 1 = joueur (bêta). |
| **Commandes scriptées** | `serveur-alteria\oneair\commands\*.csx` (`betaheal`, `poutch`, `betaclasse`, `betametier`, `betastat`, `viderinv`, `carte`, `panneau`…) | ajouter une commande **sans recompiler** | `.reloadcmds` recharge les scripts (admin). Modèle à suivre pour une nouvelle commande bêta. |
| **Panel admin web** | `http://localhost/admin` (local) et `https://alterya.online/admin` (prod), code Go `serveur-alteria\oneair\server\web\` | comptes (rôles, ogrines, bans avec raison et durée, notes internes, multi-comptes par IP), personnages, objets et jets, actions (téléporter, donner), non gérés, journal admin, **redémarrage et suivi des serveurs de jeu**, classement des votes, boutique | site embarqué (`go:embed`) : `docker compose build web && docker compose up -d web` après une modification. |
| **Panneau d'administration en jeu** | patch du client SWF (étoile staff en haut à droite), `serveur-alteria\oneair\client\patch-swf.py` | les mêmes gestes sans ligne de commande : onglet Moi, position, Altérés, reliques… | tout patch client doit être **signé** (`Key client\`, clé obtenue de Gueks le 21 août) puis redéployé. Recette de test : `alterya-doc\pages\RECETTE-PANNEAU-ADMIN.html`. |
| **Checklists de recette** | `alterya-doc\pages\*.html` (`CHECKLIST-TESTS`, `RECETTE-2`, `carnet-test`) | Nykaro coche « marche / cassé », commente, exporte le rapport à coller à l'IA | c'est **son format de retour préféré** : après une livraison, lui fournir une checklist HTML à cocher. |
| **Comptes de test** | `serveur-alteria\oneair\scripts\create-account.sh` | un compte local pour reproduire | jamais un compte de joueur réel. |

## 3. Les tickets et la communication

| Outil | Où | Sert à | Comment |
|---|---|---|---|
| **Board bêta Altérya** | `C:\MCP\board-beta\` (`node serveur.mjs`, page `http://127.0.0.1:7817`, démarre avec Windows, raccourci sur le bureau) | le forum Discord `retours-bêta` en mieux : gravité en pastille, filtres cumulables (ouverts, sans tag, non lus, à tester, doublons), tags **`nykaro` / `gueks` / à tester / corrigé / pas un bug**, notes internes et commit (`notes.json`, jamais envoyés à Discord), **réponses types** (`reponses.json`) qui postent, taguent, mentionnent l'auteur et ferment le post en un clic, détection de doublons, stats | Nykaro trie et clôture depuis le board. Les IA lisent les mêmes posts par le MCP `discord-search` et écrivent par `discord-admin` (sur autorisation). Un post tagué `gueks` n'est pas pour nous. |
| **MCP Discord** | `discord-search` (lecture : `list_threads`, `read_channel`, `search_messages`, `get_message`…), `discord-admin` (écriture : `send_message`, `forum_post`, `forum_tags`) | lire les tickets, poster une clôture, une annonce | forum retours-bêta `1541701876787970100`, annonces-bêta `1541701872740606004`. Annonce avant tout rechargement de la prod. « On », jamais « je ». |
| **Kanban Altérya** | `https://nykaro.fr/alteria` (source `V:\Project\hub-alteria`), MCP `perso-deploy`, skill Claude `alteria-kanban` | suivre les chantiers avec Gueks : cartes, sous-tâches, assignation | l'avancement va **en commentaire** de la carte, la description reste le résumé. |
| **Bot de vote** | `D:\Bot_Vote_Dofus\` (`bot_vote.py`, `tableau_bord.py`, services `bot-vote.service` et `bot-vote-web.service` sur le VPS Debian) | voter automatiquement chaque jour sur serveur-prive.net pour Altérya : ouvre la page dans un Chromium invisible avec une session (`cookies.json`), lit le compte à rebours, clique au bon moment, notifie Discord (`#vote-journal`, `#vote-recap`, `#vote-alertes`, catégorie « Bot Dofus ») | écrit le 16 août 2026. Pannes connues : blocage Cloudflare (il se met en pause et alerte), session expirée (réexporter les cookies depuis le navigateur et remplacer `cookies.json` sur le serveur), bouton `#voteBtn` introuvable. Les webhooks Discord sont des secrets : ne jamais les recopier. |
| **Candidatures bêta** | `V:\Project\Dofus Osatopia\` (`maj.mjs`, page HTML des candidatures) | lister qui postule au canal bêta-testeur-candidature, depuis quand il est sur le Discord, combien de messages, et recommander ou non | Nykaro relance `maj.mjs` pour mettre la page à jour. |
| **Studio d'images IA** | `D:\IA Local\studio` (MCP `studio`, RTX 5090) | générer les sprites et illustrations maison (familiers, montures, créatures, icônes) ; pipeline `frames-to-swl.py` pour l'animation, références envoyées au frère de Nykaro | déroulé : profil de créature → validation par Nykaro → vues. Monopolise la carte graphique : ne pas lancer en même temps qu'un modèle Ollama. |
| **Journal du projet** | `alterya-doc\journal\AAAA-MM-JJ.html`, `alterya-doc\suivi\BUGS.md` (fiches `ALT-xxx`), `alterya-doc\REPRENDRE.md` | ce qui a été fait, prouvé, refusé ; où reprendre | « stop » en fin de journée = arrêter le serveur et écrire le journal du jour. |

## 4. Déployer et sauvegarder

| Outil | Où | Sert à | Comment |
|---|---|---|---|
| **Scripts du serveur** | `serveur-alteria\oneair\scripts\` | `save-world.sh` (sauvegarde avant tout rechargement), `reload-now.sh` (sauvegarde + recréation du World + attente + compte d'exceptions), `retest.sh` (redémarre le World **local** et rend la main quand il est en ligne), `restore-backup.sh`, `create-account.sh` | en local : `retest.sh`. En prod : greffe + `docker compose build auth`, puis **rechargement sur l'ordre de Nykaro seulement**. |
| **Lots de transfert vers la VM** | `alterya-doc\transfert\<lot>\` (45 lots : `deployer-*.sh` avec `--controle`, `--appliquer`, `--recharger`, `--retour`) | déployer un correctif sur la VM de Gueks par **greffe** (d'autres sessions modifient la VM en direct, rien n'est écrasé), avec retour arrière | `bash deployer-chez-gueks.sh --controle` vérifie sans rien envoyer. Réservé à Nykaro et Claude ; les agents de relève préparent le lot, ne l'envoient pas. |
| **Sauvegarde quotidienne locale** | `alterya-doc\outils\sauvegarde-quotidienne.ps1` | dump daté de `giny_auth` + `giny_world` depuis le conteneur (mot de passe jamais écrit), rotation, option `-AvecCode` | tâche planifiée Windows. Un dump contient les mots de passe des joueurs en clair : ne jamais le partager. |
| **Client** | `serveur-alteria\oneair\client\` : `patch-swf.py`, `build.sh`, `verify-bundle.py`, `d2o.py`, `d2p.py`, `analyser-map.py` (carte SVG des cellules), `build-dungeon-exits.py`, `extract-league-maps.py` | construire et signer le client, lire les données du client (d2o), vérifier qu'un id existe avant de le référencer | `d2o.py` avant de seeder un PNJ, un sort, un objet ; `analyser-map.py <mapId>` pour trouver une cellule. |
| **Client local vs VM** | `D:\OneAir-Local` pointé sur 127.0.0.1 | tester en local sans casser la connexion à la prod | deux clients cohabitent seulement avec des ids AIR distincts et sans `META-INF`. |

## 5. Les IA elles-mêmes

| Outil | Où | Sert à |
|---|---|---|
| **MCP `ia-osatopia`** | `C:\MCP\local-ia-mcp\server.py` + `ia\outils\connaissance.py` | `chercher_connaissance`, `lister_connaissance`, `lire_document` (cette base), `analyser_fichier` / `analyser_plusieurs` / `chercher_et_analyser` (lecture déléguée à Qwen3.8 via Ollama, `osatopia-coder`) |
| **Générateur de fiches** | `ia\outils\fiche-module.py`, `generer-toutes-les-fiches.py`, `verifier-fiches.py` | rédiger par l'IA locale une fiche par module depuis le squelette du code, et vérifier que fichiers et tables cités existent |
| **Index de recherche** | `ia\outils\connaissance.py indexer` | reconstruire l'index sémantique après une modification de la base (incrémentiel, ~20 s) |
| **Compétences Antigravity / Codex** | `.agents\skills\`, régénérées par `ia\outils\exporter-skills-antigravity.py` | les recettes sous forme de compétences à chargement différé |
| **Page lisible** | `ia\CARTE-ET-RECETTES.html`, régénérée par `ia\outils\construire-page.py` | tout lire d'un coup |
| **IA locale (archivée)** | `ia\archives\ia-locale\` | Qwen3.8-27B piloté par Claude Code, avec interface web : jugé trop lent le 5 septembre. Garder pour mémoire. |

## Réflexes à avoir
- Un ticket arrive → board bêta ou MCP Discord pour le lire → recette par symptôme → outils de relevé (sniffeur, cartographe, `.doors`, `.npclist`) → correctif local → `retest.sh` → checklist ou commande pour la preuve → clôture du post.
- Avant d'inventer une donnée (cellule, id, réplique) : sniffeur, `d2o.py`, dofusdb.fr. Jamais au hasard.
- Tout ce qui écrit sur la VM ou dans Discord passe par Nykaro.
