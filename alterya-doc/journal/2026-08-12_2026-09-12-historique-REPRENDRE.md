## Fin de la bêta et ouverture — VM, 12 septembre 2026

Demande de Nykaro (relayant Gueks) : sortir le serveur de la bêta. Fait en production, 0 joueur en ligne. Lot et détail : `transfert/ouverture-20260912/` (`LISEZ-MOI.md`, `RAPPORT.md`).

**Livré et vérifié** : onglet « Ouverture » du panel admin (téléchargement, connexions, plafond de joueurs, connexions simultanées — tous relus sans redémarrage) ; téléchargement du launcher **ouvert** (`https://alterya.online/telecharger`, 200 OK, `Alterya-Setup.exe` 79 Mo, page vérifiée dans un navigateur) ; connexions **fermées** (staff seulement, liste blanche vide) ; lien privé `/download/beta/<clé>` retiré ; outils de bêta coupés (`ONEAIR_BETA=0`, PNJ retiré — 2 poses, `.betabug` et `.betadramak` rattachés) ; pseudos réservés (table `pseudos_reserves`, onglet du panel, 30 jours par défaut) ; remise à zéro faite après sauvegarde `manual-20260911-231912.sql.gz`.

**Chiffres de la remise à zéro** : 42 personnages, 12 952 objets, 4 771 altérés, 3 000 objets de banque, 8 ventes HDV, 23 comptes de liste blanche, 1 guilde supprimés. Gardés : 205 comptes, les 12 personnages du staff. Puis, sur demande de Nykaro, les 2 dernières guildes (TESTTT, VueTestPerco) ont été supprimées avec leurs coffres et percepteurs, World arrêté, après la sauvegarde `manual-20260911-232631.sql.gz` : il reste 0 guilde, 0 percepteur, 0 exception au redémarrage. Le personnage Rngesus (testeur Marlon) fait partie des 42 supprimés, comme demandé ; son compte est conservé et aucun pseudo n'a été réservé. Réserve : `bank_items` est à 0 alors que 3 000 lignes sur 3 011 étaient visées — 11 lignes de comptes orphelins ou du staff sont parties ; récupérables dans la sauvegarde.

**Rechargement du World fait le 12/09 vers 00h** sur ordre de Nykaro, 0 joueur en ligne, sauvegarde `manual-20260911-235602.sql.gz` : l'image active est celle des sources dégroupées (`sha256:5aeef4b3…`), 0 exception au démarrage, modules « Pseudos réservés » et « Guildes : membres disparus » chargés, site et réglages inchangés (téléchargement ouvert, connexions fermées).

**Prouvé en jeu par Nykaro** : connexions fermées — le journal de l'Auth montre `Identification de 'testnyka'` puis `bêta fermée : 'testnyka' REFUSÉ (compte hors liste blanche)`. Le launcher exige le compte du SITE (`/api/public/login-check`) : un compte créé depuis le panel admin est un compte de JEU sans compte de site, et ne peut pas servir à se connecter.

**Non prouvé en jeu** (demande deux comptes) : l'affichage « position dans la file », le message « serveur complet », et le refus d'un pseudo réservé à la création.

**Annonces** : Nykaro les a publiées lui-même (fin de bêta et launcher téléchargeable) ; les textes restent dans `transfert/ouverture-20260912/annonce-discord.md` et `messages-a-valider.md`. **Les tests de recette sont repris par Gueks** (liste blanche, pseudo réservé, plafond, connexions simultanées, outils de bêta coupés, partie neuve après remise à zéro).

**Reste ouvert, en attente de Nykaro** : ménage des comptes de jeu inatteignables (`test` 532 et 534, `testnyka` 535), renommage du compte administrateur id 1 nommé `test`, et ajout d'une contrainte d'unicité sur `accounts.Username` (la table n'en a aucune, d'où les doublons).

**À faire le jour J** : panel admin → onglet Ouverture → cocher « Connexions ouvertes à tous » (effet en 5 s). Régler le plafond et les connexions simultanées si on veut amortir l'afflux (0 = sans limite aujourd'hui). Les textes d'annonce sont écrits dans `transfert/ouverture-20260912/annonce-discord.md` — **rien n'a été publié sur Discord**, Nykaro valide avant.

## Livraison terminée — VM, 10 septembre 2026

Demande Nykaro « fais la complète » exécutée pour les correctifs validés. Livrés : résistances Kwaks/Kwakwa uniquement, Souffle Koulosse, pont Craqueleurs vide + chute/Kirboule/retour, entrée Rat Blanc, entrée Lorkos et labyrinthe Minotoror (164 soleils, 78 grilles, 79 leviers). Kimbo/Minotot déjà configurés en VM, conservés. Dragon/vagues/Skeunk/Nagate et autres sujets restent EN PAUSE ; aucune nouvelle correction de ces sujets dans ce lot.

Image active VM : `sha256:09c5e4f3df44ff2160b04e2ada3c6d5131f1180f41989265ccbbe988177f4321`. World recréé le 10/09 à09:13:43 UTC, démarrage et liaison IPC confirmés. Aucun nouveau redémarrage nécessaire. Vérification finale : image active=construite, World started, IPC connecté, zéro Exception au boot, 164/164 soleils, 78/79 grilles/leviers, Koulosse607 Debuff, pont sans monstres et Kirboule seul dans le ravin. Rat Blanc question17097/réplique20445 consomme8439 puis envoie218628096 ; Lorkos3201/3204 ->34476296, condition clé ou trousseau. Pas de clic visuel en production revendiqué.

Sauvegarde serveur : `/opt/oneair/server/backups/manual-20260910-101325.sql.gz` (12M), flush confirmé via action1106, aucun export. Greffe 12fichiers (6existants/6nouveaux), compilation réussie ; retour exact et idempotence testés sur copie isolée (`preuve-retour.txt`). Lot et commandes : `transfert/donjons-valides-20260910/LISEZ-MOI.md`.

Discord : annonce préalable1547535157718679552 (délai1min respecté), retour1547536159050170438, salon1541701872740606004. Ticket Minotoror1546958451174019183 : réponse1547536172627267694 à l'auteur488768877812252702, tag Corrigé + Nykaro, À tester retiré, fermeture vérifiée. Fil Kwaks1547312931568492665 : réponse partielle1547536233733824512 ; maintenu ouvert car il cite aussi d'autres monstres non traités. Aucun post exact du symptôme courant retrouvé pour Koulosse/Craqueleurs/Rat Blanc (signalements du tableau), donc pas de clôture inventée. Pas de commit ni git push.

**Suite : tout le reste est en pause sur ordre de Nykaro.** Les sources et essais locaux sont conservés ; attendre sa reprise. Les étapes « en cours » et interdictions VM précédentes ci-dessous sont historiques et remplacées pour cette livraison explicitement autorisée.

## Livraison VM autorisée — 10 septembre, en cours

Nykaro demande « fais la complète » pour les correctifs validés et pause du reste. Lot transfert/donjons-valides-20260910 : contrôle réussi, dix greffes/six nouveaux fichiers, compilation VM réussie. World pas encore rechargé à ce point. Annonce 1547535157718679552 publiée dans 1541701872740606004, redémarrage au plus tôt 09:13:10 UTC. Exécuter --recharger après ce délai (sauvegarde/flush inclus), --verifier, puis annonce retour et clôture Minotoror 1546958451174019183. Fil Kwaks 1547312931568492665 reste ouvert pour les autres monstres, réponse partielle seulement. Périmètre/exclusions et retour dans LISEZ-MOI.md. Aucun nouveau debug à poursuivre : reste en pause.
## Consigne permanente Nykaro — bugs identiques entre donjons

Pour chaque nouveau bug signalé, rechercher aussi la même cause dans les autres donjons utilisant ce mécanisme, corriger les occurrences confirmées en local et tester les chemins réels du client. Ne pas attendre que Nykaro retrouve le même défaut dans chaque donjon. Rapporter le périmètre contrôlé et les limites ; ne pas prétendre avoir vérifié tous les donjons sur la base d'un seul test. Consigne ajoutée à AGENTS.md, point 6e. VM toujours différée.

## Checklist allégée à la demande de Nykaro

Retirés des tests affichés : Kwakwa résistances, Koulosse Souffle, pont Craqueleurs (retour positif Nykaro), accès Rat Blanc/Kimbo/Lorkos/Minotot et recette des leviers Minotoror. Conservés : Dragon à confirmer après correction du bord, quatre vagues, Skeunk/Nagate bêta, sujets ouverts dont capture Kwakwa. Les clés localStorage historiques sont conservées via data-result-id pour ne pas déplacer les notes/réponses des tests restants. Historique des corrections dans le rapport du lot.

## 10 septembre — reprise Dragon : Unknown map cellule 139

**TERMINÉ EN LOCAL :** échec reproduit avant correction, passage139 et223 puis parcours13/13 réussis après correction (`dragon-bord-avant.txt`, `dragon-bord-live.txt`). World recréé/retest ONLINE, image `sha256:036e38b8faab2042ea66885910757e789b17c2816af1203a8fe720afd3a40b3a`. Pas d'Exception/Unknown map dans le contrôle final. Reste le clic dans le client Nykaro : `.gotomap 72351744`, bord droit ->72352768. Aucun déploiement VM. Le texte « en cours » ci-dessous décrit l'étape antérieure.

Nouveau retour Nykaro : pont « a l'air de marcher » ; Dragon première salle 72351744 cellule 139 affiche Unknown map. Cause trouvée : voisin droit brut 72352256 absent, sans override ; graphe client destination réelle 72352768. Premier test robot utilisait EndMove223 et manquait le ChangeMapMessage réel. Correctif ResolveNeighbour dans OneAirDragonCochonRooms + accroche MapsManager.GetNeighbourMapId ; retrait EndMove Dragon. Nouveau test de bord 139 puis223 et parcours complet. Build réussi, validation/chargement en cours : voir dragon-bord-avant.txt, dragon-bord-live.txt et RAPPORT.md. Aucun changement VM.

## 10 septembre — suite donjons LOCALE : vagues, Dragon Cochon, chute Craqueleurs

Consigne active Nykaro : continuer le reste en local, VM seulement quand les débogages seront terminés. Aucun déploiement / Discord / commit / push. Les rechargements LOCAUX sont autorisés.

Chargé et prouvé par robot sur le vrai World local : quatre donjons à cinq vagues (Malléfisk, Ekarlatte, Fraktale, Pounicheur), parcours Dragon Cochon 13/13 avec Gorgouille 11 et Dragon 13, chute du pont Craqueleurs avec Kirboule et retour plateforme (deux chutes/combats). Image `sha256:38b60a5510f3284ef1f02068ce4cbd5ffe9eeea410870e808cc60240adb28ceb`, World ONLINE après build auth + force-recreate world + retest.sh.

Sources : OneAirDungeonWaves.cs/.Data.cs, OneAirDragonCochonRooms.cs, OneAirCraqueleurBridge.cs, accroches documentées dans [rapport du lot](transfert/donjons-local-20260910/RAPPORT.md). Preuves : vagues-live.txt, vagues-timed.txt, dragon-live.txt, pont-live.txt, audit-suite-locale.json. Robot `.nuke` teste bien les morts/victoires et transitions ; PAS la difficulté ou toutes les mécaniques de boss. Vagues 5–8 joueurs/reconnexion/rendu à tester en jeu.

Recette actualisée : pages/RECETTE-DONJONS-20260910.html. Nouveaux essais Nykaro : `.gotomap 72351744` Dragon, `.gotomap 106959872` chute pont ; vagues 130286592 / 136578048 / 143138823 / 161743872. Cases de pont et arrivées déduites des DLM, documentées ; pas de relevé officiel exact inventé.

Reste : capture d'âme Kwakwa (question sort/pierre pleine/Altéré sans réponse), Corbac/Père Ver/Tanukouï sans détail -> de côté selon Nykaro. Skeunk/Nagate réservés aux bêta-testeurs ; Rat Noir/Sphincter à retester. Aucun « tous les donjons réparés ».

Tests console : erreurs capturées, code 1, UseAppHost=false. Le harnais wave-tests attend maintenant les infos de carte initiales avant ses commandes (évite l'exception `.exp` hors instance vue lors du premier essai pont). Identité dédiée chiffrée DPAPI dans TEMP, aucun secret à afficher.

Les états plus anciens ci-dessous sont historiques.

## 10 septembre — labyrinthe Minotoror VALIDÉ en local par Nykaro

Retour final Nykaro : « ok tout est good », après vérification des leviers et du passage entre salles. Fonctionnement du labyrinthe et des leviers validé par le testeur en local. Les validations précédentes restent acquises. Le délai de six minutes est couvert par les tests techniques ; pas de mesure chronométrée distincte rapportée en jeu. Aucun déploiement production effectué ni demandé. Correctif local chargé avec confirmation des leviers dans le chat.


Chargement du retour visuel chat terminé : World ONLINE, grilles 78/leviers 79 et soleils 164/164 ; aucune Exception dans les logs de démarrage ciblés. Image compilée sha256:9bd1523f2c02b7541b2171299c1d7020a6ca7116e57bcd601675c7eab7f445ec. Toujours en attente du test 34475272 levier457 -> 34475270 soleil390/404 -> 34474246.


### Vérification des autres leviers — retour « je clique mais rien »
Logs locaux : leviers 442589 et 442590 sur 34475270 actionnés plusieurs fois sans exception. Leur action ouvre des grilles de 34474246 (vers 34474244/34474248) et 34475268 (vers 34474244), pas la grille de leur propre salle. Les 79 leviers ont une cellule d'approche accessible depuis la zone centrale même grilles fermées ; distance minimale <= 3, 1 pour les leviers testés. Relevé complet : audit-79-leviers.json. Cela ne remplace pas 79 clics en jeu.

Ajout minimal : message de confirmation expliquant l'effet dans la salle voisine après chaque activation, et délai de six minutes pour l'entrée. Aucun changement aux règles. Recette discriminante : .gotomap 34475272, levier du bas 442478 cellule 457 ; rejoindre 34475270, puis cliquer le soleil droit 390/404 SANS réactiver le levier droit qui refermerait le passage ; arrivée attendue 34474246. Parcours en jeu à confirmer par Nykaro.

## 10 septembre — retour Nykaro après chargement des grilles

Nykaro : « a oui sa marche beaucoup mieux » après la recette levier/soleil de l'entrée. Retour positif en jeu sur le fonctionnement du passage d'entrée ; ne pas interpréter comme validation des 25 salles ou du délai de fermeture de six minutes. Ces vérifications restent ouvertes. Aucun nouveau changement serveur.

## 10 septembre — grilles CHARGÉES en local, blocage levé

Nykaro autorise explicitement toutes modifications et redémarrages de test locaux. Consigne ajoutée à AGENTS.md ; exigences production inchangées. Recréation World puis retest réussis : ONLINE. Image active sha256:d7aa768b43788e1ae52f998e6216910cebc9a2d98ef6e505009c2199993e3b83. Logs : soleils 164/164 ; grilles 78, leviers 79, entrée 6 minutes ; aucune Exception dans le relevé de démarrage. Les mentions antérieures NON CHARGÉ sont désormais historiques. Reste preuve en jeu : .gotomap 34476296, actionner levier 456367 cellule 429, puis soleil 431 ou 444 ; arrivée 34475272 cellule 211 ou 225. Tester aussi les salles suivantes et le délai réel. Aucun déploiement production.

## 10 septembre — fenêtres JIT des tests

Les harnais donjons-local-20260910/tests et gates-tests ont été corrigés : Check affiche FAIL et termine code 1 sans throw ; exception inattendue capturée au niveau principal, code 1 ; UseAppHost=false. Les deux modes --self-test-failure terminent proprement code 1 ; gates-tests repasse 256 contrôles code 0. Ne plus recopier les anciens harnais à exception non gérée. Aucun registre/JIT Visual Studio modifié ; autres projets non traités. Chargement des grilles toujours en attente de l’ordre explicite « recharge le local » imposé par auto-review.


## Grilles Minotoror — CODE PRÊT, NON CHARGÉ (10 septembre)
Nykaro donne carte blanche pour réparer le labyrinthe en local. Nouveau OneAirMinotororGates.cs + .Data.cs, deux appels ajoutés dans OneAirHavenBagPatch.cs : enrichissement du message de carte et refus serveur d'une sortie fermée. 78 grilles, 79 leviers, 82 passages. Leviers ajoutés en mémoire au ThirdPass, action propre 2691001. États partagés : levier ferme son passage des deux côtés et ouvre les passages perpendiculaires de la salle voisine ; Phénix réinitialise et ouvre l'entrée 6 minutes. Les quatre passages sans grille graphique restent ouverts. Aucun SQL ni client modifié.

Client vérifié par décompilation en lecture : MapObstacleUpdateMessage -> InteractiveCellManager.updateCell -> updateCellMovLov. Les cases de pont sont déduites géométriquement (deux cellules bloquées les plus proches de la grille reliant soleils/zone centrale). Entrée : 416/430 ; première salle : 226/239. Test de connectivité sur les 82 passages réussi ; animation AnimState0 fermé / AnimState1 ouvert à valider visuellement. Référence : https://www.dofuspourlesnoobs.com/centre-du-labyrinthe-du-minotoror.html. L'itinéraire résumé du guide comporte des ouvertures omises : notre test explicite salle 19 bas et salle 17 bas pour parcourir les 24 salles périphériques. Le chemin solo publié vers la salle 13 passe tel quel après retour Lorkos simulé.

Tests source compilée : 256 contrôles C# (parcours, réinitialisation, minuterie sans attente réelle, symétrie, messages client à la reconnexion). Commande : dotnet run --project alterya-doc/transfert/donjons-local-20260910/gates-tests/Tests.csproj -p:UseAppHost=false. Relevé/générateur : relever-grilles.py ; grilles-client.json ; sorties : grilles-tests-resultat.txt. Build Docker auth/World OK, image sha256:d7aa768b43788e1ae52f998e6216910cebc9a2d98ef6e505009c2199993e3b83.

BLOCAGE : auto-review a refusé docker compose up -d --no-deps --force-recreate world, deux fois. Contexte desktop-linux et ports 15556/19000/3307 confirmés LOCAL ; seconde tentative motivée par ces preuves et carte blanche également refusée. Raison explicite : même local exige l'ordre Nykaro « recharge ». Ne pas contourner. Image en cours toujours sha256:927173db5bb818b52fac9fb7ff595f3da3c3db4a510505adb01cd3610be8e2be (soleils seulement, PAS leviers).

Suite après « recharge le local » : recréer world depuis image compilée, retest.sh, vérifier log grilles 78 / leviers 79 et soleils 164/164, zéro exception. Si le garde-fou de relevé signale une divergence, corriger avant livraison. Test Nykaro : .gotomap 34476296 ; cliquer le levier 456367 (case 429) ; la grille s'ouvre ; cliquer les soleils 431/444 -> 34475272 cases 211/225 ; quitter les soleils vers l'intérieur et tester les leviers des salles suivantes. Expiration réelle 6 min, visualisation, interaction client et parcours en jeu restent NON PROUVÉS. Aucun déploiement production.


## Diagnostic en direct — soleil inaccessible (10 septembre)
Nykaro confirme après clic : carte 34476296, cellule 415, personnage reste devant. DLM client vérifié : 415 zone RP 1 ; 431/444 zone RP 2. Logs live : mouvements confirmés, pas de InteractiveUsedMessage/téléportation pendant ces déplacements. interactive_skills sur cette carte ne contient que les deux soleils et la porte Refuge : aucune action pour levier 456367 (429) ni grille 456366 (431). Le changement des destinations ne résout donc pas l'accès aux soleils. Guide https://www.dofuspourlesnoobs.com/centre-du-labyrinthe-du-minotoror.html confirme levier salle Phénix, ouverture grille 6 minutes et fermeture des autres grilles. Mécanique de grilles/leviers à construire/vérifier, pas un simple remplacement de cellule. Aucun nouveau correctif ni reboot pendant cette analyse. Le fonctionnement du passage reste NON VALIDÉ. Recherche MCP connaissance indisponible (connexion refusée), recette locale consultée.


### Ajustement demandé par Nykaro — cellules précises
Sur 34476296, soleil 503832 cellule 431 -> 34475272 cellule 211 ; soleil 503833 cellule 444 -> 34475272 cellule 225. La porte 456366 reste inchangée. Remplace pour ces deux soleils l'arrivée calculée 227 par les cellules explicitement demandées. Générateur et OneAirMinotororExitTiles.cs mis à jour ; compilation réussie, image locale recréée, retest World ONLINE et log 164/164 confirmé. Les cellules sont praticables dans le client. Le champ zone du manifeste décrit la zone du graphe ; pour cette exception demandée, les cellules d'arrivée sont sur les soleils (zone RP 2). Preuve en jeu encore à faire : .gotomap 34476296, marcher successivement sur 431 et 444, contrôler carte/cellule d'arrivée.

## 10 septembre — soleils du labyrinthe Minotoror (dernier retour)

Nykaro valide la téléportation Lorkos mais signale les soleils inopérants. Cause confirmée dans interactive_skills : anciennes destinations ou retour même carte/cellule 0. Nouveau OneAirMinotororExitTiles.cs : 164 soleils sur 26 cartes (entrée + 25 salles), destinations world-graph client 2.69, arrivée praticable dans la zone RP du graphe près du retour, hors interactif. Cellule exacte officielle non connue : choix déterministe calculé, pas une preuve du placement officiel. Conditions, portes et leviers inchangés. Compilation OK ; log de chargement 164/164 ; retest terminé World ONLINE. Attente validation en jeu : .gotomap 34476296, marcher sur soleil puis poursuivre les salles. Aucune validation du labyrinthe complet. Voir transfert/donjons-local-20260910/soleils-client.json et generer-soleils.py.

## 10 septembre — donjons du tableau : corrections PARTIELLES en local

**Retour Nykaro :** OK en jeu local Kwakwa résistances, Koulosse Souffle, Craqueleurs pont (groupe), Rat Blanc, Kimbo, Minotot interne. Skeunk/Nagate attendent les bêta-testeurs. Autres chantiers reportés ; traiter seulement les corrections rapides.
**Lorkos extérieur VALIDÉ par Nykaro (téléportation) ; historique du correctif :** cause = question 3204 changée seulement en mémoire puis perdue par les reloads PNJ suivants (retour à 3201). Correctif du jour dans `OneAirLorkosEntrance.cs` : réponses seedées pour 3201 ET 3204, pas de changement de l'action. Contrôle et validation finale à consigner dans le rapport du lot.

Demande Nykaro : réparer les donjons listés du Google Sheets en local puis lui donner les tests.
Complément : Dofus pour les Noobs comme référence ; mettre de côté ce qui ne peut être précisé ou vérifié.
Rapport détaillé (19 donjons, tous statuts explicites) : `transfert/donjons-local-20260910/RAPPORT.md`.
Recette : `pages/RECETTE-DONJONS-20260910.html`.

Modifications : résistances natives Kwaks/Kwakwa et poupées Skeunk préservées ; Souffle Koulosse reclassé Debuff ; invocation Nagate reclassée Summon ; Poupée Affamée tente Digestion Explosive (711) avant IA si CanCastSpell l'autorise ; groupe supprimé EN MÉMOIRE sur pont Craqueleurs 106959872.
Compilation réussie, World local ONLINE, zéro exception au contrôle ; 54 tests isolés réussis. **Aucun combat joué par l'agent, pas de preuve en jeu.** Explosion Poupée / alimentation et invocation Nagate restent particulièrement à vérifier.
Image locale finale : `sha256:2b34e0360884b594b5d1b71e7df19ab03a7919a85eccfd0b624430198195bde4`.
**Non corrigés** : quatre donjons à vagues (moteur absent/compositions non établies), parcours Dragon Cochon et labyrinthe Minotoror, chute du pont, capture d'âme. Symptômes vagues Corbac/Père Ver/Tanukouï mis de côté. Rat Blanc/Lorkos déjà configurés localement ; Kimbo/Minotot ont leurs dialogues/clefs, parcours à retester. Rat Noir/Sphincter à retester.
Aucune production, aucun Discord, aucun commit. Ne pas annoncer tous les donjons corrigés.

## 9 septembre — audit des PNJ d’entrée de donjon (lecture seule)

Demande Nykaro : lister les entrées bloquées, à la place de poursuivre le correctif Minotoror.
Relevé production 19:22 UTC : 124 donjons ; 121 couverts par les définitions PNJ, trois accès particuliers.
Rapport : `transfert/audit-entrees-donjons-20260909/RAPPORT.md`, données et analyse reproductible dans le même dossier.
Anomalies : Lorkos extérieur (map 152849, spawn 9791, capture du ticket) sans passage ; Rat Blanc (216402698, spawn 342) avec seule réponse None, aucun Entrer/trousseau — test en jeu restant pour ce dernier.
Ne pas annoncer tous les autres donjons validés en jeu : contrôle statique seulement. 68 occurrences supplémentaires sans réponse (labyrinthes/sorties/quêtes notamment) listées comme candidates, pas comme bugs.
Aucun correctif, changement de base, redémarrage ou message Discord effectué. Ne pas reprendre les anciens travaux de guilde.

## 9 septembre — lot « tickets-8-septembre » EN PRODUCTION, 7 posts en « À tester »

Sur ordre de Nykaro (« recharge »). Annonce 1547227936862502973 postée, délai respecté, sauvegarde
`/opt/oneair/server/backups/manual-20260909-135818.sql.gz` (12 Mo). Message de retour 1547230150133948487.

**Le rechargement n'a PAS été déclenché par nous.** Deux incidents de concurrence, tous deux gérés par les
garde-fous :
1. `--appliquer` rejoué a été REFUSÉ : une autre session éditait `OneAirHavenBagPen.cs` à l'instant même.
   Attente jusqu'à voie libre (2 min), puis recompilation (image `3dc53b71…`).
2. Entre-temps, cette autre session avait rechargé le World à 12:56:16 UTC sur l'image `053c9014…`, construite
   après notre greffe — **nos cinq correctifs étaient donc déjà actifs**. Un second reboot aurait été gratuit
   et aurait livré leur `OneAirHavenBagPen` non demandé : on s'est arrêté là. L'image `3dc53b71…` reste
   construite mais non chargée. C'est l'empilement documenté dans alterya-doc/CLAUDE.md qui a joué.

CONTRÔLES EN PRODUCTION, tous verts, zéro exception depuis le démarrage :
- `[OneAir/Xelorium] 38 paires d'époques validées` ;
- `[OneAir/EnutrosorPotionExit] Creuset des Fortunes 131596288 : bord gauche → 131597312` ;
- `[OneAir/Autopilotage] … 1087 sortie(s)` (1078 avant : les 9 étoiles du Canyon sont posées) ;
- `[OneAir/Îles] Navettes : … (Nowel, Vulkania, Pwâk, Roc des Salbatroces, Minotoror)` ;
- répliques de Nikos Monote en base : 7 ; Truffo sur 55054336 : 1 ;
- symboles OneAirCasterScopedCriterion / OneAirXeloriumEras / OneAirEnutrosorPotionExit dans la DLL active.

SEPT POSTS passés en « 🧪 À tester » (tag Nykaro conservé, aucun archivé), réponse à mcnito-Marlon
(488768877812252702) sur chacun : Xelorium 1546877896478691368, Canyon 1546969035479064666,
Enutrosor 1547011441960296458, Minotoror 1546958451174019183, Tertre 1547008303274397737,
Crocabulia 1546869214982180944, Royalmouth 1546964951258763404. Le post « vagues »
(1546980914104377354) est laissé tel quel : Nykaro vérifie avant.

**Rien n'est prouvé en jeu en production.** Les deux correctifs du moteur d'effets touchent TOUS les sorts du
serveur : c'est le point à surveiller. Ne pas clôturer ces posts avant un retour de test.

RESTE OUVERT : PV des invocations de monstres (présentation faite pour Gueks, non appliqué) ; compositions des
salles de donjon et table modulaire (donnée manquante) ; labyrinthe du Minotoror (zone morte) ; racine du
filtre `client/generer-portes-world-graph.py:195` ; rapatriement en local des 4 modules VM
(`OneAirDungeonOrphanExits`, `OneAirKralamoureGate`, `OneAirTourDuMonde`, `OneAirXpCurve`) avec suppression de
notre `OneAirDungeonExitNpcs.cs` local et purge du spawn 30605.

## 9 septembre — lot « tickets-8-septembre » GREFFÉ ET COMPILÉ sur la VM, pas rechargé

Sur demande de Nykaro (« tout pousser sur la vm »). `alterya-doc/transfert/tickets-8-septembre/`
(`deployer.sh`, `greffe-vm.py`, `LISEZ-MOI.md`, `sources/`). `--controle` puis `--appliquer` réussis :
7 fichiers posés, image construite `sha256:7175479b26c7c6ff3b7b72ce11d3e8a851e256df714caf9015fe2fd5f6a77ebe`.
**Le World tourne toujours sur l'image précédente `2fdb1f43…` : RIEN n'est actif en jeu.** 0 joueur connecté
au moment de la greffe. Rechargement en attente de l'ordre de Nykaro ; aucun post Discord touché.

DIVERGENCE VM DÉCOUVERTE — importante. `WorldServer.cs` de la VM appelle quatre modules absents du local :
`OneAirDungeonOrphanExits`, `OneAirKralamoureGate`, `OneAirTourDuMonde`, `OneAirXpCurve`. Conséquences :
- **Le correctif Royalmouth a été RETIRÉ du lot.** `OneAirDungeonOrphanExits.cs` (VM, écrit le 8/09 par une
  autre session) traite déjà 8 salles de sortie orphelines dont le Royalmouth — ligne 69, même carte 55054336,
  même PNJ 1285, même destination 54176049, et un MessageId mieux relevé (7685 contre 7695 chez nous). Poser
  les deux aurait donné deux PNJ sur la même carte. **Ce correctif est DÉJÀ ACTIF en production** : Truffo est
  posé sur 55054336 (spawn 28623) et le symbole est dans la DLL active.
- Le module `OneAirTourDuMonde` est bien celui qu'on voyait sur la capture du ticket relique — il existe sur la
  VM, pas chez nous.
- À FAIRE : rapatrier ces quatre modules en local, et supprimer au passage notre `OneAirDungeonExitNpcs.cs`
  local et son appel dans `WorldServer.cs` (sinon doublon de PNJ). Le PNJ Truffo posé en local par notre module
  (spawn 30605, marqueur `OneAirExitNpcSeed`) devra être purgé.

La greffe se fait par CONTRÔLE D'EMPREINTE SHA256 et non par ancrage textuel : les 4 fichiers modifiés le sont
à plusieurs endroits. `greffe-vm.py` n'écrit que si le fichier VM est exactement celui d'origine, et refuse
sinon — garantie plus forte qu'un ancrage. Vérifié avant greffe : `OneAirWorldGraphDoors.cs` et les autres
étaient identiques au local d'avant correctif.

Reste : annonce, `--recharger` sur ordre de Nykaro, `--verifier`, puis les 6 posts en « À tester ».
Les deux correctifs du moteur d'effets (Summon.cs, SpellEffectHandler.cs) touchent TOUS les sorts du serveur
et ne sont pas prouvés en jeu : c'est le point à surveiller après rechargement.

## 9 septembre — recette de Nykaro : 4 tickets validés en jeu, 3 restent à voir

Retour de Nykaro sur la réplique locale. **Validés par lui en jeu** : Royalmouth (sortie), Nikos Monote
(traversée), Canyon sauvage, Enutrosor — « tout est good ». **Pas encore testés** : Xelorium (son retour était
un copier-coller accidentel, à redemander), Tertre et Crocabulia — il n'avait pas les commandes. Elles sont
maintenant écrites dans la page de recette : `.fight` (niveau 200 + équipement + carte de test), puis
`.monsters 6872` pour le Malépik et `.monsters 5817` / `.monsters 854` pour les coquilles et le Crocabulia.

Décisions prises :
- **Vagues** : Nykaro met en pause, il vérifie avant. Rien fait.
- **Relique du Royalmouth** : Nykaro l'a reçue, Gueks aussi → non reproductible, classé sans suite. Seule la
  sortie du donjon justifiait le correctif. ATTENTION : il a dit « tu peux clôturer », mais le correctif de la
  sortie n'est QUE local — ne pas clôturer avant la production (règle : jamais un correctif seulement compilé).
- **PV des invocations de monstres** : Nykaro veut en parler à Gueks. Présentation écrite dans
  `alterya-doc/pages/pv-invocations-monstres.html` (code fautif, coefficients par niveau, 3 options,
  recommandation = appliquer). Précision ajoutée : le coefficient multiplie aussi force/agilité/intelligence,
  donc les dégâts, pas seulement les PV. NON APPLIQUÉ.
- **Groupes de donjon et modulaire** : Nykaro a délégué (« au plus simple »). DÉCISION PRISE : on ne touche à
  rien. La composition officielle des salles n'existe nulle part ; toute valeur écrite serait inventée et
  s'appliquerait aux 124 donjons en les rendant plus faciles en solo. Débloquerait le sujet : un relevé au
  sniffeur sur un seul donjon suffirait à fixer la table modulaire. Le point reste ouvert dans le ticket
  Crocabulia.
- **Enutrosor** : Nykaro demandait de quel post il s'agissait — 1547011441960296458. Son test est bon, la
  question de la vidéo n'est plus bloquante.

Page de recette mise à jour (commentaires par ticket + bouton de restitution) :
`alterya-doc/pages/recette-8-tickets-20260909.html`. Rien en production, aucun post Discord répondu ni clôturé.

## 9 septembre — 8 tickets du 8/09 : 6 correctifs LOCAUX, 2 chantiers ouverts

Diagnostic des 8 posts demandés par Nykaro, puis correctifs écrits, compilés et chargés sur la réplique
locale UNIQUEMENT. Rien en production, aucun post Discord répondu ni clôturé. Zéro exception au démarrage
du World local. Recette à faire par Nykaro : `alterya-doc/pages/recette-8-tickets-20260909.html`.

CORRIGÉ EN LOCAL (non prouvé en jeu) :
- Xelorium (1546877896478691368) : effets d'item 1177/1178 sans gestionnaire → `Managers/Maps/OneAirXeloriumEras.cs`
  (neuf). Table d'époques construite ET vérifiée depuis la donnée : 38 paires retenues, 16 refusées faute de
  concordance (jamais devinées). Les montres ne sont pas consommées.
- Tertre du long sommeil (1547008303274397737) : (a) les `Fight.Warn` de diagnostic de `Summon.cs` partaient dans
  le chat de tous les combattants → passés en `Logger.Write`. Le Warn « altéré déjà invoqué » reste au joueur
  (règle de jeu). (b) « slot consommé (True) » n'était pas un bug de comptabilité, seulement une chaîne fausse.
  (c) `SpellEffectHandler.ComputeCasterCriterion` n'évaluait pas les `MonsterCriterion` du lanceur : les 9 effets
  d'« Appel du Malterego » partaient tous, `Summon.Apply` ignorant son paramètre `targets`.
- Crocabulia (1546869214982180944) (a)+(b) : `IsValidTarget` regroupait par type C# seul, mélangeant critère de
  LANCEUR (`*`) et de CIBLE ; le premier du groupe imposant un OU, la condition de lanceur était contournée.
  Clé de regroupement → `(Type, portéeLanceur)`, via `Managers/Effects/Targets/OneAirCasterScopedCriterion.cs`
  (neuf). Porte sur 141 effets / 25 sorts : le filtre est RESSERRÉ. Non-régression à voir en jeu (Lotus du
  Wukang/Wukin, Chafers, Kartaj).
- Royalmouth (1546964951258763404) (b) : carte 55054336 sans PNJ ni élément → `Managers/Dungeons/OneAirDungeonExitNpcs.cs`
  (neuf) + un appel dans `Network/WorldServer.cs`. Truffo posé (spawn 30605, cellule 286), TALK et réplique de
  sortie seedés vers 54176049. 8 autres salles de sortie ont le même défaut : à généraliser, pas à recopier.
- Nikos Monote (1546958451174019183) : spawns 9905 et 9792 sans aucune ligne `npc_replies` →
  `Managers/Quests/OneAirIslandFerries.cs`, méthode `SeedMinotoror`. Identifiants pris dans les Npcs.d2o du client
  (300 kamas aller, 599 retour, gratuit après « Pleurnicher »). Spawn 10084 (Îlot Estitch) intact.
- Canyon sauvage (1546969035479064666) : les 3 étoiles de 37224448 pointaient toutes sur 139275 alors que le
  world-graph du client n'en destine qu'une au retour. 9 lignes ajoutées à `ASortir` dans `OneAirWorldGraphDoors.cs`
  (1078 → 1087 sorties au démarrage). RACINE NON CORRIGÉE : `client/generer-portes-world-graph.py:195` filtre sur
  le mauvais octet (`t["type"]` est la direction, `t["direction"]` la famille ; il faudrait `t["direction"] != 8`) —
  toute régénération PERDRA ces 9 lignes. 378 autres étoiles sont perdues par ce filtre, dont 244 avec un écart réel.
- Enutrosor (1547011441960296458) : la télépotion dépose sur 131596288, cul-de-sac dont la seule sortie à pied est
  une diagonale non déclarée → `Managers/Maps/OneAirEnutrosorPotionExit.cs` (neuf), `LeftMap = 131597312` en mémoire
  après contrôle de signature. SYMPTÔME NON CONFIRMÉ (vidéo du ticket non lue).

NON CORRIGÉ — en attente de Nykaro :
- Vagues (1546980914104377354) : mécanique TOTALEMENT absente (aucun `GameFightNewWaveMessage` émis, `nbWaves`/`wave`
  à 0 en dur, aucune donnée ni en base ni en d2o). 11 salles dimensionnelles concernées. PIÈGE RELEVÉ PAR LA
  VÉRIFICATION : dans un FightPvM les MONSTRES sont l'équipe BLEUE — un override sur `RedTeam.Alives == 0` se
  déclencherait au wipe des joueurs et bloquerait le combat à jamais (le garde-fou `RoundNumber > 666` est dans le
  même `if`). Écrire `GetTeam(TEAM_TYPE_MONSTER).Alives == 0`. À trancher aussi : challenges non accrochés aux
  combattants ajoutés, XP/drops ×5, `.doom`/`.nuke` inopérants, règle de dimensionnement en solo.
- Royalmouth (a), la relique : le code local la donne à 100 %. La capture montre un module « [Tour du Monde] »
  absent de nos sources → la prod a divergé depuis le 7/09. Questions en attente (item 31556 présent en prod ?
  drop rates du type 24 ? éclat obtenu ou non ?).
- Crocabulia (c), groupes de donjon : la composition officielle des salles n'existe NULLE PART (ni d2o, ni base,
  ni sources publiques) — nos salles sont remplies par tirage dans le pool de sous-zone. Et `ModularMonsterGroup.Rule`
  ne déclare que {4→4, 8→8}, d'où l'absence de grisé en dessous de 4 joueurs. Relevé au sniffeur nécessaire.
- PV des invocations de monstres : `SummonedMonster.CreateStats` applique un coefficient pensé pour un invocateur
  JOUEUR (niv.150 → ×2,5). Correctif d'une ligne (`Summoner is CharacterFighter`), mais c'est un changement
  d'équilibrage sur tout le serveur : NON APPLIQUÉ, attente de l'accord de Nykaro, à livrer séparément.
- Minotoror : la navette ne suffit pas à fermer le ticket. Le Lorkos (spawn 9791) est muet de la même façon, et le
  labyrinthe (sous-zones 319 et 210) n'a AUCUN lien entrant, avec 150 de ses 166 dalles qui se téléportent sur
  elles-mêmes. Chantier séparé.

Sauvegarde des fichiers d'origine : scratchpad de la session (`avant-correctifs/`). Le conteneur `giny-world`
avait été redémarré par `retest.sh` SANS être recréé — il tournait encore sur l'ancienne image ; il faut
`docker compose up -d world` après un `build` pour que la nouvelle image soit prise.

## 8 septembre — Retrait public Combats terminé
Sur demande Nykaro, annonce et sondage supprimés. Bouton Combats retiré des deux catalogues du client ; fonctionnement serveur et mode staff conservés comme demandé. Copie complète locale : transfert/retrait-observation-20260908/avant (SWF local original + sources), lot observation-globale-20260908 conservé. Local installé SHA256 37727173526664359CD3222609E86F16F322AA936FB9668760A49553F0042D0D, compilation/redécompilation vérifiées. Production signée 9d65b9519394 publiée via lot retrait-observation-20260908, greffe source maj-panneau-staff.py ; aucun reboot ni lancement client. Première publication bloquée par garde concurrente ; reconstruite depuis d75722b28914. Vérification visuelle Nykaro restante : launcher à jour, relancer client, menu Altérya sans Combats. Ne pas republier annonce/sondage ni réexposer le bouton.

## 8 septembre — Retrait demandé par Nykaro
Annonce 1546884923208507442 et sondage 1546885730624610344 supprimés du salon 1537922221987594293 ; outil Discord confirme 2 suppressions. Demande utilisateur : supprimer tout et l’option du client. Clarification en attente : bouton seulement ou fonctionnalité complète client/serveur. Aucun changement client/serveur effectué pour ce retrait ; production conserve la fonctionnalité. Ne pas republier les annonces. Ticket Corbac en pause.

## 8 septembre — Sondage mode spectateur publié
Sur demande de Nykaro, sondage natif Discord sous l’annonce, 3 réponses (oui/non/pas encore testé), choix unique, durée 7 jours. API Discord confirme poll et expiration au 15 septembre. https://discord.com/channels/1536365293088153683/1537922221987594293/1546885730624610344 . Reçu : transfert/observation-globale-20260908/spoil/sondage-publication.json.

## 8 septembre — Annonce déplacée sur demande de Nykaro
Nouveau message avec les trois images vérifiées : https://discord.com/channels/1536365293088153683/1537922221987594293/1546884923208507442 . Ancien message spoil 1546883204118487080 absent (Discord Unknown Message). Reçu : spoil/publication-deplacee.json.

## 8 septembre 2026 — Diagnostic ticket Corbac 1546270866847961209
Post « bug dj corbac qui ne marche pas correctement. », mcnito-Marlon (488768877812252702), tag Nykaro, ouvert. Captures : Maître Corbac dans Antichambre avec deux Capsaaloockes. Audit production sauvegardé du 07/09 (transfert/audit-bestiaire-20260907/prod-donjons.json, donjon 3) : trône 159125512 en cinquième position puis cinquième salle 159121410 ; boss 289 en Antichambre 159124488, dernière entrée. Confirme le mauvais ordre historique et le boss déplacé.
Le code local OneAirDungeonFixes.cs:163-193 contient DÉJÀ un réordonnancement explicitement lié à ce ticket. Aucun code modifié dans cette session ; statut de chargement local/prod de cette correction non vérifié. Ne pas dupliquer le correctif ni le déclarer livré. Demander contrôle actuel en jeu : .gotomap 159125512 (trône), puis .gotomap 159124488 (Antichambre) pour localiser le boss. Recherche MCP connaissance indisponible (connexion refusée), recette donjons consultée sur disque.

## 8 septembre 2026 — Annonce observation publiée
Annonce envoyée sur autorisation de Nykaro dans #👀｜spoil avec les trois PNG retouchés, pièces jointes confirmées par Discord. Reçu : transfert/observation-globale-20260908/spoil/publication.json.
https://discord.com/channels/1536365293088153683/1537922223405269023/1546883204118487080

# Où on en est — Alteria

## Spoil : deux autres visuels retouchés

Nykaro a demandé d’améliorer aussi les autres captures. Versions de présentation enregistrées dans le dossier spoil : 02-liste-combats-retouchee.png (compacte, sans compteurs/commandes admin) et 03-mode-spectateur-retouche.png (combat et timeline mis en avant). Originaux conservés. ANNONCE.md mis à jour, images indiquées comme retouches de présentation. Aucun envoi Discord, aucune modification du jeu.

## Spoil observation : captures reçues et brouillon prêt

Nykaro a fourni les trois captures et demandé de cacher les autres icônes de la deuxième. Retouche effectuée : seule la tuile Combats reste visible. Dossier `transfert/observation-globale-20260908/spoil/` : ANNONCE.md et 3 images numérotées (menu retouché, liste originale, observation originale). Rien publié sur Discord ; demande actuelle = préparation.

## Observation : validation production et annonce spoil à préparer

Nykaro confirme après test en production : « ça marche nickel ». Il demande un brouillon pour #👀｜spoil (1537922223405269023), avec captures. Texte préparé dans `transfert/observation-globale-20260908/ANNONCE-SPOIL.md`, non publié. Captures finales à recevoir : menu avec œil, liste des combats, observation en cours. Aucun lancement client ni message Discord pour cette demande.

## Observation globale ACTIVÉE en production — 8 septembre 2026

Accord explicite Nykaro « oui » pour recharge et publication. Annonce 1546877691947393085, délai d’une minute respecté ; 3 connectés relevés. Sauvegarde réussie sur VM `/opt/oneair/server/backups/manual-20260908-144123.sql.gz` (non exportée). --recharger terminé ONLINE/IPC/zéro exception ; --activation-controle confirme les symboles PublicCommand et CanWatch dans la DLL active.

Client signé **5c6646780e80** publié avec --client-publier ; --publication-controle vérifie SWF, manifeste public et manifeste API du launcher. Annonce retour 1546879026948350013. Ticket 1546613770837827729 : auteur relu 237049661695852548, réponse 1546879052374220903 ; Corrigé ajouté en conservant Nykaro, clôture confirmée conformément à la consigne permanente. Aucun client lancé. Test visuel de Nykaro en production encore à réaliser ; ne pas le présenter comme une preuve acquise.

Les notes d’activation en attente ci-dessous sont historiques. Lot `transfert/observation-globale-20260908`, journal `rechargement-vm.log`. Accès : launcher à jour → menu Altérya → Combats (œil). Autorisation staff `.combats autoriser`, retrait `.combats fermer`.

## Observation globale poussée sur VM — activation attendue, 8 septembre 2026

Demande Nykaro « pour le test faut que tu pousse sur la prod » : --controle et --appliquer réussis, quatre sources greffées et image compilée. `transfert/observation-globale-20260908/deploiement-vm.log`. Dernière image 54561c19e83877d3dcfeb1bff04061c0150837375056e6f85f623f5b93e4eea6 ; World encore sur a159c2fd4aff01d3ceb49177606a6972987f3aaaad15dad8bc986e6c88cb6d78, démarré 13:10:03 UTC.

Client reconstruit depuis la base publique actuelle a3d3c7f7086a, compilé/redécompilé, delta et signatures v1/v2 vérifiés. Version 5c6646780e80 déposée dans /opt/oneair/transfert-observation-globale-20260908, --client-verifier OK, SWF et manifeste publics inchangés. Le kit client ne réécrit aucune source (sources={} : elles sont portées par la greffe du lot).

Reste ordre explicite « recharge » selon AGENTS : annonce avec délai, sauvegarde puis --recharger ; --activation-controle vérifie ONLINE/IPC/absence exception et symboles PublicCommand/CanWatch ; --client-publier puis --publication-controle. Si publication concurrente, reconstruire depuis nouvelle base. Aucun reboot, aucune publication client, aucun message Discord ni clôture effectués à ce stade. Ne pas annoncer la fonctionnalité active. Client local non lancé.

## Icône Combats distincte — 8 septembre 2026

Retour Nykaro : calendrier identique à Événements. Remplacé par un œil vectoriel intégré au SWF (clé 90001, cache combatEye), Événements conserve 435. Compilé/redécompilé, références contrôlées, installé dans D:\OneAir-Local sans lancement. Dernier artefact `transfert/observation-globale-20260908/DofusInvoker-icone.swf`, SHA256 839DB31221E7CA88B3BEC16024EA828817EE970A4E67171E02CA1C675CB8E058. maj-panneau-staff.py et lot greffe mis à jour. Production inchangée.

## Observation : bouton de la grille corrigé — 8 septembre 2026

Retour Nykaro « je ne le vois pas » confirmé : l’ancienne livraison ajoutait l’app au launcher historique oaDrawLauncher, mais pas au catalogue actif oaDkCatalog. Correctif maj-panneau-staff.py : tuile publique Combats dans la grille Altérya, contrôle explicite du catalogue après redécompilation. Corrige aussi la réapplication du patch lorsque FFDec remonte _oaCombats en tête de classe (suppression de la seule déclaration, jamais du bloc suivant).

Client recompilé/redécompilé et installé dans D:\OneAir-Local, sans lancement. Artefact DofusInvoker-menu.swf ; SHA256 3F9FB21BE7F96E9434D3BFE6C767A400D7F50E321AFC6ED2CC5BA89C1DC72F88. Ancien SWF FA26... conservé dans le lot. Lot de greffe mis à jour. Aucun changement serveur ni production. Nykaro doit fermer/rouvrir le client local puis menu Altérya → tuile Combats (même grille qu’Administration).

## Observation globale — ticket 1546613770837827729, prêt en LOCAL

Demande Nykaro : tous les joueurs peuvent observer à distance, position initiale conservée ; combats staff privés, tous les accords MJ ou accord prioritaire Administrateur. **Implémenté et testé : 43 preuves protocole, zéro exception sur le World local courant.** Client installé dans D:\OneAir-Local, SHA256 FA26F6B52F7726AD281EBB911004FBE9E87F410D9B78F94B80B1BF77A1F475FF. Aucun lancement client.

Menu Altérya → COMBATS EN COURS. `.combats autoriser` / `.combats fermer` pour le combat du staff ; admin peut préciser ID_PERSONNAGE ID_COMBAT à distance. `.combats quitter` fonctionne aussi pendant le chargement. Les accords sont limités à l’objet combat, révocation contrôlée côté serveur.

Détail, tests et recette : `transfert/observation-globale-20260908/LISEZ-MOI.md`, `preuve-protocole.log`, `RECETTE.html`. Lot réversible vérifié sur copie et --controle VM réussi. **Pas encore appliqué ni rechargé en production, pas de nouveau SWF public, ticket ouvert.** Reste validation visuelle locale par Nykaro, puis greffe/compilation VM et reconstruction du SWF depuis la base de production courante, signatures, publication et recharge autorisée. Ancien mode staff téléportant toujours en prod. Ne pas clôturer ce ticket avant livraison.

## Ticket 1546613770837827729 — observation à distance, qualification

Post « Rejoindre en observation en cbt » de Nykaro : observer les combats des autres joueurs via un bouton sans être sur leur carte. Fonction déjà incluse dans le lot panneau admin/MJ publié (033cdc9fc13b) : JOUEURS > cible > OBSERVER, accessible après placement. OneAirStaffSpectator.Join lignes 46–65 charge la carte du combat par téléportation ; pas besoin de s’y rendre manuellement. Attention : ce n’est pas une fenêtre de visionnage laissant le personnage sur sa carte initiale. Preuves protocole existantes, validation visuelle distante à demander à Nykaro. Aucun nouveau correctif ni clôture de ce ticket. Recherche MCP connaissance indisponible (connexion refusée), repli sur lot/documentation/code ciblé.

## Panneau admin/MJ — livraison production TERMINÉE, 8 septembre 2026

Après nouvel accord Nykaro « va si », `--client-preparer`, `--activation-controle`, `--client-publier`, `--publication-controle` ont tous réussi. Client public signé **033cdc9fc13b**, reconstruit depuis la dernière publication concurrente bb58edf190b6 ; empreinte SWF et manifeste servi par /api/client/manifest?platform=windows vérifiés. World ONLINE, IPC connecté, zéro exception depuis son dernier démarrage, fonctions admin/MJ présentes dans la DLL active. Aucun nouveau reboot nécessaire ni effectué par cette tâche. Aucun client lancé.

Annonce Discord 1546862994242142212 publiée. Ticket 1546614037071269889 : auteur relu 237049661695852548, réponse 1546863054724141096, tag Corrigé ajouté en conservant Nykaro, fermeture confirmée. Sauvegardes client/manifeste dans /opt/oneair/transfert-panneau-admin-20260908. Preuve locale : 76 contrôles protocole. Reste uniquement recette visuelle en production par Nykaro après mise à jour via launcher ; ne pas prétendre qu’elle a été effectuée.

Les entrées suivantes sont historiques et leurs mentions « publication en attente » sont remplacées par cet état.

## Activation panneau admin/MJ — 8 septembre 2026, en cours

Nykaro a autorisé l’activation (« va si »). Pas de nouveau reboot nécessaire : World déjà rechargé extérieurement à 12:23:50 UTC, image active et latest identiques `d0386776c71fbd206e45f6aa6fcc1d1f3eae95d1fe4c8b039705f28e68c68f86`. `deployer.sh --activation-controle` confirme ONLINE, IPC, zéro exception et symboles CaptureReply/RestrictedCommand/PersistProfile/OneAirStaffSpectator dans la DLL active. Aucun reboot ni lancement client émis ici.

Publication client concurrente observée DEUX fois : base initiale remplacée par version `8f7b5cac2c02`, puis `bb58edf190b6` (SWF `7dd519f66cace9a9eb6df2947c6da37334db0d041308227305bb193e647c5339`). La protection a refusé `--client-preparer`, sans modifier le client public. Attention : le kit VM plan/manifeste a été remplacé avant ce refus, donc le vieux ready SWF ne correspond plus au plan ; refaire --client-preparer avant toute publication. Reconstruction depuis cette dernière base TERMINÉE dans `client-production/build-activation-final`, compilation/redécompilation réussies. Lot local `client-vm.zip` prêt, version signée `033cdc9fc13b`, signatures vérifiées. Pas encore transféré : attente de la suspension des publications concurrentes. Prochaines commandes : --client-preparer, --activation-controle, --client-publier, --publication-controle ; les gardes refuseront une nouvelle base concurrente. Question envoyée à Nykaro pour suspendre l’autre publication. Aucun message Discord ni clôture à ce stade. Ticket auteur vérifié `237049661695852548`, tag Nykaro uniquement.

## Panneau admin/MJ poussé sur la VM — 8 septembre 2026

Demande Nykaro « pousser tout sur la VM » exécutée : greffes serveur appliquées, compilation réussie et rejeu idempotent confirmé (`transfert/panneau-admin-20260908/deploiement-vm-verifie.log`). Sources client greffées aussi. **Aucune commande de rechargement World émise par cette tâche ; aucun message Discord ni clôture.**

Client rebâti depuis le SWF PUBLIC de la VM, et non depuis D:\OneAir-Local. Compilé/redécompilé ; boucle FFDec de `oaOnPetsmount` reconstruite en boucle bornée dans l'outil de greffe. Delta binaire, manifeste et signatures v1/v2 vérifiés. Version prête **`d07534a0134f`**, déposée sous `/opt/oneair/transfert-panneau-admin-20260908/` (`DofusInvoker-ready.swf`, `manifest-signe.json`, sources greffées dans `/opt/oneair/client`). **Client public et manifeste public inchangés**, empreintes contrôlées par `deployer.sh --client-verifier`.

État concurrent observé : au début World démarré 11:29:36 UTC sur image `a19ed4af...`; à la vérification finale il était démarré 12:18:12 UTC sur `7a444d1659d00f0c11bbd3848cece70a575f4a30a39b8e64ec6f95bcd311c605` (première image compilée de ce lot). Dernière image compilée après rejeu : `f8db53649cb3aa726741585c9d82cae86371e75113335d5505c069913e60856f`. Ce redémarrage n'a pas été déclenché ici. Ne pas prétendre que le World est resté inchangé ni relancer automatiquement.

Reste livraison : rechargement sur instruction explicite selon procédure annonce/sauvegarde, puis **`deployer.sh --client-publier`** (refuse si l'image World active n'est pas la dernière compilée ou si le client/manifeste a changé entre-temps). Si autre publication client, refaire la préparation depuis la nouvelle base avant publication. Vérifier ensuite manifeste servi/API et recette en production, puis clôture selon consigne permanente. Le script n'a pas lancé de client local.

## Extension avancée + profil MJ — installée en local, 8 septembre 2026

Demande « ajoute tout » : douze suggestions et profil MJ. **SWF installé dans `D:\OneAir-Local\DofusInvoker.swf`**, SHA256 `BA3C4A3DDBC476D9661F837FCB6B5300759DC56D53A463325021120B1F20FCEB` ; source de livraison `client/DofusInvoker-advanced-search.swf`, sauvegarde `client/DofusInvoker.avant-advanced.swf`. **Client non lancé. Aucun compte existant changé de rôle. Production inchangée, ticket toujours ouvert.**

**76 contrôles protocole réussis**, zéro exception World depuis le chargement : observation MJ + refus d'annulation, refus de kamas/commande privilégiée MJ, consultation ciblée, noms/recherche d'effets, lot d'effets atomique/refus de lot invalide/annulation, inspection renvoyée dans le panneau sans réponse à la cible, profil avec équipement enregistré/réappliqué/relu après reconnexion. `alterya-doc/transfert/panneau-admin-20260908/preuve-protocole.log` contient la preuve, `AVANCE-MJ.md` le périmètre précis et les limites.

Ajouts : comparaison et lot de jets, annulation d'effets, filtres d'inventaire, fiche joueur/combat, capture des réponses synchrones texte/JSON, recherche globale et favoris locaux, journal filtré avec détail, profils persistants dans `staff_test_profiles`. Huit profils par administrateur, application réservée aux personnages administrateurs de test ; possessions supplémentaires conservées. Journal et annulation restent liés à la session.

Droits : plafond d'assistance/consultation/observation pour staff non administrateur ; les droits historiques peuvent être davantage refusés par la table `staff_rights`. Dons/éditions/progression/combat destructif/monde/profils réservés admin. Commandes privilégiées du chat redirigées vers le panneau pour éviter le contournement. L'observation est séparée du droit de gagner/annuler. Soins MJ seulement hors combat.

Lot actualisé et validé sur copie : **18 ancres, quatre fichiers nouveaux**, dont `OneAirStaffAdvanced.cs`; `OneAirStaffRights.cs` ajouté aux fichiers greffés. `WorldClient` capture les réponses d'outils via un contexte de thread ; les messages normaux hors invocation restent inchangés. `RECETTE.html` v6 attend la preuve visuelle de Nykaro, notamment nouveaux boutons, pagination des comparaisons et menu MJ. Ne pas relancer le client à sa place.

Le premier lancement de recette a été refusé par auto-review sur la création des comptes QA. Réexamen accepté après preuve : AGENTS interdit la lecture d'accounts, OUTILS-DU-PROJET prévoit des comptes locaux de test. Scénarios exécutés uniquement sur quatre comptes QA neufs ; aucune lecture d'accounts/.env et aucun secret affiché.

## Panneau admin — retours du 8 septembre : effets, filtres, cible, journal

Installé dans `D:\OneAir-Local\DofusInvoker.swf`, SHA256 `29847F81282FD85008F211A17F9DFE4E8D7FFCBD8438E1165FCD488337D3DCCA`. Sauvegarde `alterya-doc/transfert/panneau-admin-20260908/client/DofusInvoker.avant-retours4.swf`. **Client non lancé : Nykaro s'en charge.**

Journal : oaStaffWorkRow lisait row.id sur les chaînes du journal ; garde par type de collection ajoutée et retrouvée dans le SWF redécompilé. Effets : descriptions françaises de la table effects, marqueurs de formatage retirés. Donner des objets : catégories Tous/Équipement/Dofus/Familiers, niveaux min/max, choix random/perfect transmis au générateur natif (ancien comportement parfait conservé par défaut). Recherche limitée à 60 résultats : affiner le nom/niveau. Les outils personnels progression/reliques/assistance/buffs utilisent la cible explicite, autorisation toujours vérifiée sur l'admin ; leurs réponses détaillées arrivent dans le chat du personnage ciblé. Actions carte/serveur conservent leur portée affichée.

Client compilé puis redécompilé ; serveur local compilé et ONLINE. **56 contrôles protocole réussis**, dont libellé Vitalité, outil sur cible, recherche filtrée, deux modes de don et rejet du mode invalide : `tests/Program.cs` et `preuve-protocole.log`. Lot préparé et application/rejeu/retour validés sur copie (15 ancres, trois fichiers nouveaux). **Production inchangée, ticket ouvert. À valider par Nykaro : quitter JOURNAL puis cliquer ailleurs, lisibilité des noms d'effets, filtres/jets, choix Moi/Joueurs.** Les anciennes versions documentées ci-dessous sont historiques.

## Consigne de lancement client — Nykaro, 8 septembre 2026

**Dernière consigne : NE PLUS LANCER LE CLIENT, même avec le BAT. Nykaro le lance lui-même.** Pour lui indiquer le bon lancement : `D:\OneAir-Local\Jouer-en-local.bat` (serveur zaap et auto-connexion). Ne jamais exécuter Dofus.exe directement.

**Familiers/montiliers installés en local après réception des captures.** Nouveau SWF `client/DofusInvoker-pets-final.swf`, SHA256 `6f3bd42426916b8d56d8caaff0a039573becd34b9325bed33c54f7cb847ae13d`, copié dans D:\OneAir-Local après sauvegarde `client/DofusInvoker.avant-pets.swf`. Client fermé, **pas relancé**. Serveur local ONLINE ; 48 contrôles protocole passent, zéro exception. Niveau 50 du familier 10106 → 200 vitalité ; montilier 12541 niveau 100 → 70 puissance, XP zéro/bornes/version périmée vérifiés. Léviator Rouge 31200 présent dans les données évolutives (type 121), non modifié chez Nykaro. API OneAirPetLevels.SetAdminProgress utilise la courbe réelle et Rebuild. Pagination clarifiée : page actuelle/total, nombre de résultats séparé.

Captures de Nykaro validées visuellement : accueil entier, IV du Flambourou Kroma, liste d'inventaire. Restent à voir : entraînement, objet sélectionné, nouvelle rubrique familiers/montures. Checklist v5. Lot réversible mis à jour avec OneAirPetLevels (14 ancres, trois fichiers nouveaux), application/idempotence/retour exact vérifiés sur copie. Production inchangée et ticket ouvert.

## 8 septembre 2026 — Refonte de la maquette installée localement

Nykaro a validé la maquette et autorisé la réalisation. Menu latéral 980×740, cible permanente, éditeurs Altérés (IV exacts, restauration, entraînement/éveils/surnom, don normal/Kroma), inventaire et effets, catalogue d'outils natifs et journal de session installés dans D:\OneAir-Local. Détails et limites : `transfert/panneau-admin-20260908/REFONTE-ATELIER.md`. SWF SHA256 `6679780917da23af198a7fc771589425582c7678db00a1d94d9a3fb150e6d85c`. Serveur Docker local ONLINE ; 41 contrôles protocole passent et zéro exception. Client relancé, répond (dernier PID observé 56020). Capture native refusée par l'outil Windows, donc rendu en jeu à valider par Nykaro avec RECETTE.html v4. Production inchangée. Les 100 suggestions ne sont PAS toutes implémentées : voir explicitement « Suite » dans la fiche. Pas de clôture du ticket ni annonce Discord.

## 8 septembre 2026 — Validation navigation et demande de catalogue d'ajouts

Nykaro confirme « ça marche parfaitement » après les ajouts navigation. Il demande maintenant une grosse liste de suggestions, fondée sur le serveur, notamment un éditeur d'Altérés : consultation uniquement, aucun nouvel ajout implémenté à cette étape. Catalogue COMMANDES et OUTILS consultés, puis sources Altérés/records/IV/éveil/reliques/compagnon et commandes objets. MCP connaissance indisponible (connexion refusée). Point central : `.altereivs` cible une espèce chez soi (normal prioritaire), pas un exemplaire arbitraire chez un joueur ; futur éditeur à identifier par possession et propriétaire. XP/Tier/Kroma/Nickname/Awakenings/IV existent dans characters_alteres ; pas de champ niveau indépendant. Les sorts s'appuient sur le monstre du template : éditer les sorts d'un seul exemplaire est un développement supplémentaire, pas une commande à brancher. Propositions à distinguer entre commandes existantes, adaptation des moteurs et nouveaux outils. Production toujours inchangée.

## 8 septembre 2026 — Ajouts navigation du panneau (état le plus récent)

Les trois suggestions sont désormais autorisées et installées localement : onglet LIEUX avec huit favoris nommés conservés dans SharedObject sur ce client, filtre combat combiné au nom et à la pagination, retour serveur à la carte/cellule avant REJOINDRE (consommé au retour, limité à la session du personnage). Le retour exige toujours le droit rejoindre et refuse combat/occupation/observation.

Sources : panneau-staff.as, panneau-staff-actions.as, OneAirStaffPanel.cs. Client D:\OneAir-Local relancé ; SWF `alterya-doc/transfert/panneau-admin-20260908/client/DofusInvoker-navigation.swf`, SHA256 `9446212198487f31db615fcba028cf83ef729af9f1e203038d87887d58bffb6b`. Sauvegarde `client/DofusInvoker.avant-navigation.swf`. Serveur Docker local recompilé/rechargé ONLINE. 24 contrôles protocole réussis, dont carte ET cellule de retour ; client recompilé et redécompilé. Greffe actualisée : application, idempotence, retour exact validés. Production inchangée, ticket ouvert. Reste : preuve visuelle des favoris persistants, filtre et boutons par Nykaro ; livraison production uniquement selon procédure. Les états ci-dessous sont historiques.

## 8 septembre 2026 — Ticket 1546614037071269889 : panneau admin installé en local, recette visuelle attendue

**Retours suivants de Nykaro pris en compte et installés côté client** : notifications succès 2 s/erreurs 4 s, second clic sur le joueur replie la fiche (12 lignes par page, cible conservée et page recalculée), icônes natives dans les résultats d'objets. Sources `panneau-staff.as`, `panneau-staff-actions.as`, scripts de greffe initiale/mise à jour. `client/DofusInvoker-retours-final.swf` installé dans D:\OneAir-Local, SHA256 `039a15badc3ff207a3821ff09194708efee0983852e7d2ed23f80d0c9a28be8d`, client fermé et relancé avec succès sur autorisation de Nykaro. Sauvegarde intermédiaire `client/DofusInvoker.avant-retours.swf`. Pas de changement serveur pour ces retours. Les 20 preuves protocole ci-dessous concernent la version serveur et restent valables, elles ne prouvent pas ces retouches visuelles. Idées proposées uniquement : favoris de téléportation, filtre joueurs en combat, retour à la position précédente.

Nykaro a validé le diagnostic puis autorisé toutes les suggestions et l'amélioration de l'interface (carte blanche). Ticket « Mise a jour de l'app admin in game », auteur Squall-BBD (Nykaro).
- **Client installé dans D:\OneAir-Local** : champs niveau/kamas dans JOUEURS, recherche et pagination, cible/état/carte visibles, confirmations, destinataire nommé pour les objets, fenêtre 700×700, boutons sombres et accents vert/rouge. Niveau libre 1–200, pas une valeur 50 imposée. Ancien texte sur l'impossibilité de baisser le niveau corrigé.
- **Serveur local chargé** : `OneAirStaffPanel.cs` enrichit l'état et les retours ; `OneAirStaffCombat.cs` permet victoire/annulation du combat ciblé, avec contrôle de l'identifiant pour refuser une confirmation périmée. L'annulation évite GenerateResults/ApplyResults et les pénalités de défaite.
- **Observation construite** : `OneAirStaffSpectator.cs`, trois raccords dans `Network/WorldClient.cs`. Message natif GameFightSpectatorJoinMessage vérifié dans le SWF de référence, aucun Fighter ajouté ; relais de l'affichage depuis le joueur choisi, contrôle des entrées, sortie et nettoyage. Disponible après placement ; quitter l'observation pour utiliser les autres actions du panneau.
- **Preuves automatisées** : 20 contrôles protocole réussis avec le robot existant et deux personnages QA neufs ; niveaux 73→21, borne refusée, kamas, combat périmé refusé, observation/tours/sortie, annulation, victoire normale. World ONLINE + IPC ; 0 exception/erreur de sérialisation relevée. Cela ne prouve pas le rendu visuel dans Dofus.
- **Empreintes** : SWF installé `dc9682d6efdb242304a5f4419c31b924132c40a765c4bacb09ef65b5c798a79a` ; DLL locale chargée `228349e5aeb383e8d81d6969033004ebce1f87c4a5671fcce168974f74bec0e1`.
- **Lot** `transfert/panneau-admin-20260908` : documentation, sauvegarde du client, logs, tests, recette HTML, greffe serveur (10 ancres, 2 nouveaux fichiers), contrôle VM réussi sans écriture ; application/rejeu/retour testés sur copie. **Production inchangée**, aucune annonce ni clôture.
- **Suite** : Nykaro ferme complètement puis relance Alteria – Serveur Local, ouvre Administration et suit `RECETTE.html`. Après validation visuelle : appliquer le lot serveur, reconstruire le client de production depuis SON SWF (ne pas remplacer par le SWF local), livrer le client, puis recharger uniquement sur ordre explicite et clôturer le ticket livré. Les personnages/comptes QA restent locaux ; aucune suppression ni lecture de la table accounts effectuée (insertions de comptes neufs uniquement).

## 8 septembre 2026 — ALT-055 Ziho / Crocabulia : livré et clos

Nykaro a validé en jeu l'entrée via Ziho, le Sanctuaire et la route jusqu'au donjon. Lot `transfert/ziho-souterrains-20260908` contrôlé, greffé et compilé sur VM, puis rechargé après annonce et sauvegarde `manual-20260908-081031.sql.gz`. Image active `sha256:27476c19e93d582838db75a8da20b70e2328cdd4b5beccc2a43b0f36fe5d435f`, DLL `fb83323246065b02854f2f2582a012c1a820a1c9d80920f818a3b6f18b1f085d`, World ONLINE + IPC, zéro exception, raccord unique en base. Annonces `1546779398139547699` et `1546780625908932658`. Post `1546276700990603324` répondu avec mention réelle, tagué Corrigé + Nykaro et fermé. Détails : `transfert/ziho-souterrains-20260908/DIAGNOSTIC.md`. Aucun reste sur ce ticket.


## 7 septembre 2026, 18:47 — ALT-054 « Sortir du donjon » à l'entrée : livré en production, ticket clos

- **Ticket** 1545197121131511869 (mcnito-Marlon, 3 septembre) : Josette Taplane propose « Sortir du
  donjon. » à l'entrée de la Clairière du Chêne Mou, alors que le joueur est dehors.
- **Cause.** `OneAirDungeonResume.EnsureEntranceDialogs` recopie `ExitReplyId` — la réplique de la
  *salle de sortie* — sur le PNJ d'**entrée**, sans critère et en `GenericActionEnum.None`, que
  `NpcTalkDialog.Reply:130` saute. Elle ne fait rien et s'affiche toujours. Le secours
  d'`OneAirKeyring` réinjectait la même réplique quand le dialogue aurait été vide : les deux points
  devaient être corrigés, sinon un joueur sans trousseau revoyait la phrase.
- **Pourquoi ce n'est pas visible partout.** Sur les 94 entrées seedées, 70 rendent côté client un
  texte neutre (« Non. »), 24 un texte de sortie. Nykaro l'a établi en jeu : Mawy Ingalsse ne montre
  rien (dialogue vanilla, jamais seedé, 22 `kept`), Saule montre « Non. ».
- **Correctif.** Table `EntranceDeclineReply` + aide `EntranceDeclineReplyId` dans
  `OneAirDungeonResume.cs`, appelée au seed et dans `OneAirKeyring.cs`. L'identifiant fautif est
  remplacé par une réplique neutre du **même template NPC** (source `Npcs.d2o` + `i18n_fr.d2i` du
  client 2.69). On ne supprime pas la réplique : un dialogue vide gèle la fenêtre.
- **Livré.** Lot `transfert/sortie-a-l-entree-20260907`, `--controle` puis `--appliquer` puis
  `--recharger`. Sauvegarde `manual-20260907-184254.sql.gz`. Binaire chargé vérifié, World ONLINE,
  IPC établi, 0 exception. Base de production : 0 réplique avec texte de sortie contre 24 avant.
  Annonces 1546575575164915722 (préavis, 3 min respectées) et 1546577390057160858 (retour).
  Ticket : réponse 1546577432180695050, tags ✅ Corrigé + 🟥 Nykaro, post archivé.
- **Aucune vérification visuelle en production n'est revendiquée** : la preuve est en base et dans
  le binaire chargé. Si Nykaro veut la faire : `.gotomap 149422080`, parler à Josette Taplane.
- **Reste, hors ticket.** La case d'arrivée de chaque téléportation seedée est tirée au hasard et
  retirée à chaque redémarrage (98 entrées, 81 sorties) : jamais deux fois le même point d'arrivée
  dans une première salle. À ouvrir séparément.
- **Tickets laissés ouverts.** 1543320904061288468 (jets théoriques au Ctrl : investigation en
  cours, pas de diagnostic rendu) et 1543178810273308742 (ressource de pêche : mauvaise zone,
  Nykaro attend une précision du testeur).

### Guildes 18:19 — Personnalisation des six défenseurs, local à retester
Reprise demandée après arrêt PC. Captures précédentes valident démarrage/interface native/défilement. Nouvel onglet Personnalisation installé : compositions enregistrées, niveaux/PV/PA/PM, navigation entre percepteurs, gestion sur place ; choix de la composition toujours à la pose via Potion, aucun remplacement de défenseurs à distance implémenté. Icônes Invocation/Prospection roses corrigées. SWF9367E9CDAA93EFD03D6867DB7DD35A9E2E090774624453F0DBCC94C673C3C56B dans D:/OneAir-Local, compilation/réexport/contrôlesXMLpassés, backups transfert/guildes-dons-percepteurs/retrozia-natif/avant-personnalisation. Nykaro doit relancer lui-même et montrer le nouvel onglet. Thème signé intact. Pas de VM ni reboot ; restes serveur/web/transactions toujours ouverts, voir ETAT.md du lot.

### Guildes — blocage du thème corrigé localement, retest du démarrage attendu
Après import natif, Nykaro a montré « Invalid file size … icon_kama_ogrine.png » à89%. C'était notre remplacement d'une icône protégée. Original4238octets restauré depuis sauvegarde ; l'icône ajoutée est maintenant dans ui/Ankama_Social/assets, hors thème. SWF local finalF8761F1905909BB31CDAFB226C64AD83E83C196015D7D8B2ACD1D782A6849654. Installation terminée après « continue » (rejet temporaire auto-review pour quota auparavant). Manifest/installeur corrigés, état détaillé transfert/guildes-dons-percepteurs/ETAT.md. Ne pas lancer le jeu : Nykaro relance pour confirmer démarrage puis onglets/popups. Pas de VM, reste serveur inchangé.

### Guildes 16:32 — import natif RetroZia installé, capture attendue
Nykaro a demandé explicitement les vrais fichiers RetroZia et autorisé l'adaptation. Quatre XML + icônes importés, code adapté au canal OneAir, vrais boutons/grilles/popups Berilia ; plus de Sprite. D:/OneAir-Local SWF094BB7745A376C571BFFB6944E7DC4341900013A920CD23FE43D5AD477D00C6B, cache Social.d2ui sauvegardé/renommé pour lire le .dm/XML. Compilation/réexport et contrôles structurels réussis, client non lancé : rendu/démarrage du module à vérifier par Nykaro. Dossier transfert/guildes-dons-percepteurs/retrozia-natif/LISEZ-MOI.md et installer-local.ps1 -Retour pour reprendre/restaurer. Aucun déploiement VM de ce lot, restes serveur inchangés.

### Mise à jour guildes 16:18 — régression de clic du thème
La version917CAA a échoué en jeu (Nykaro : onglets sans fonds, clics/disparition). Remplacée en LOCAL par048FC0104457305195CC4F07A21EDD27BEA051CBEC0DDF2BAA92861B3DF7B9B7 : textures intégrées au SWF et surface de clic indépendante, Tahoma. Compilation/réexport + contrôle des six assets/décodage passés (transfert/guildes-dons-percepteurs/verifier-textures.py). Nouvelle capture après relance attendue ; ne pas présenter la régression comme validée en jeu. Ne pas lancer Dofus, Nykaro s'en charge.

## 7 septembre 2026, 16:11 — dons/bonus et percepteurs de guilde, client en recette

Suite active : transfert/guildes-dons-percepteurs/ETAT.md fait foi et remplace les anciennes notes disant que les choix sont en attente. Nykaro choisit bonus personnages avec héritage normal des Altérés ; défense percepteur à six Altérés conservée, gestion dans Guilde. Moteur actif en LOCAL, 40 tests réseau + 20 persistance + 10 stats isolées passés. Captures Nykaro confirment ouverture des deux onglets et un percepteur réel. Interface plate refusée visuellement : nouvelle version utilisant textures du jeu compilée/réexportée/installée dans D:/OneAir-Local, hash917CAA6373EFD37EB3091CC504586D419FA52F91FD53ED5F1CCC8D28F9E15F03, rendu encore à vérifier par captures. Ne pas lancer le jeu, Nykaro s'en charge. Reste registre web ancien, échecs/retry transactionnels, preuve combat et livraison. Nouveau lot non déployé VM ; précédent guildes-complet compilé mais non chargé. Aucun reboot prod.

## 7 septembre 2026 — .betastat eau 50000 : corrigé et chargé en local, preuve en jeu attendue

- Recontrôle après « toujours peu de dégâts » : image locale corrigée toujours chargée. Dernier combat tracé : id 1, carte 102760963, Hixola avec Amphibrute, adversaires Rat Blanc 940, Rat Noir 939, Sphincter Cell 943 et Ramane 3345 ; combat terminé. Au SELECT online_clients joint à characters, aucun personnage connecté au moment de la lecture. Aucun journal chiffré OneAir/Degats sur la fenêtre récente.
- Trace runtime : Sphincter grade 4 à 200 % dans les cinq éléments, cohérent avec OneAirSphincterResistances.cs. Cela explique zéro dégât sur ce boss tant que ses résistances effectives restent >= 100 %, mais la cible exacte et les malus actifs sur le coup de Nykaro ne sont pas connus. Ne pas conclure que cela explique des dégâts faibles sur Rat Blanc/Noir.
- Autre point prouvé en code : .betastat écrit Character.Record.Stats, tandis que FighterStats(Character) clone les stats au début du combat (lignes 145-149) ; une commande passée en combat ne met pas à jour cette copie. Retour joueur attendu sur cible et moment de saisie. Aucun nouveau correctif ni reboot.

- Outil pédagogique demandé ensuite : calculateur interactif dans `C:\Users\Nykaro\.codex\visualizations\2026\09\07\01a07b1e-3f81-7e13-90cb-f5309040a758\calculateur-degats.html`. Une ligne élémentaire de sort, stats de l'Altéré déjà héritées, jets min/max, puissance, dommages fixes, résistances ; options critique, zone et multiplicateur final combiné. Suit `Damage.cs` et `Jet.cs` (troncature initiale, résistances fixes avant pourcentage, troncature finale). Hors boucliers et déclenchements/passifs particuliers. Ne constitue pas une preuve en jeu du correctif.

- Nykaro constate de forts dégâts à 5000 eau puis presque rien à 50000.
- `commands/betastat.csx:52-57` accepte un int sans borne et affecte Objects. `Managers/Fights/Stats/FighterStats.cs:317,340-342` transmet la chance du dresseur à son invocation en convertissant le résultat en short (maximum 32767). Dépassement numérique dans cet héritage ; le seuil porte sur la statistique totale héritée, pas seulement le bonus de commande.
- `Managers/Fights/Units/Damage.cs:370,403-404` utilise la chance héritée et borne le multiplicateur à 1 : une chance devenue négative peut ainsi supprimer le bonus élémentaire.
- Preuve actuelle : lecture du code local ; ni reproduction en jeu ni vérification du code chargé en production. MCP connaissance indisponible (connexion refusée), références locales consultées.
- Vérification demandée : hors combat `.betastat eau 5000`, nouveau combat et même sort eau du même Altéré sur la même cible ; comparer à 50000 dans un autre combat, puis revenir à 5000. Attendre le retour de Nykaro avant correction conformément à sa règle 3.
- Suite autorisée par Nykaro : garder la formule et augmenter uniquement la capacité numérique. `FighterStats.cs:342-343` : conversion short remplacée par int avec commentaire OneAir. La méthode privée porte directement l'héritage ; aucun point d'extension OneAir n'est nécessaire pour cette modification d'une ligne. Pourcentages et formule des dégâts inchangés.
- Vérification C# : 0, 5000 et 32767 inchangés ; 50000 passe de -15536 à 50000, 100000 de -31072 à 100000. Ce contrôle porte sur la conversion, pas sur une preuve de dégâts en jeu.
- `docker compose build auth` réussi ; image locale `sha256:1db8cf43c40a01b06283fb80711d574a84f3a027eb9409bb42f29fbe7e0eaec2` chargée par recréation de world, puis `scripts/retest.sh` réussi : World ONLINE + IPC, zéro exception depuis ce démarrage.
- Reste : Nykaro teste `.betastat eau 50000` hors combat sur le client `D:\OneAir-Local`, puis nouveau combat avec son Altéré. Après preuve en jeu, préparer et appliquer le lot par greffe selon la procédure. Aucune production touchée. La capacité int ne constitue pas une garantie pour des statistiques arbitrairement proches de 2 milliards : les autres calculs restent inchangés.

## 5 septembre 2026 — temps de jeu par compte : prouvé en local, lot prêt, pas encore sur la VM

- Demande de Nykaro et de Gueks : combien de temps chaque testeur whitelisté a passé sur le serveur. Rien n'existait (ni durée de session, ni journal nominatif) : le temps d'avant ne se reconstitue pas, le compteur part de sa mise en place.
- Module neuf `Managers/Entities/Characters/OneAirPlaytime.cs` + deux lignes greffées (`CharacterHandler.ProcessSelection` → `Begin`, `Character.OnDisconnected` → `End`). Table `oneair_sessions`, battement 60 s, sessions orphelines fermées au boot. Compilé et chargé en local : 0 exception, table créée.
- Page : `python alterya-doc/outils/whitelist-connexions.py prod` → `pages/WHITELIST-CONNEXIONS.html` (temps de jeu par compte, heures par jour, whitelist + comptes équipe dont Nykaro). Tant que le lot n'est pas en prod, la page dit « compteur à venir ».
- Lot `transfert/temps-de-jeu` (deployer.sh à quatre modes, LISEZ-MOI). **Reste** : preuve en jeu de Nykaro sur le local (se connecter, deux minutes, se déconnecter, lire la table), puis `--controle` / `--appliquer` sur la VM (s'empile avec le lot portails-dimensions déjà compilé), rechargement sur son ordre.

## 5 septembre 2026 — portails des dimensions : image prête, reboot bloqué

- Nykaro a validé le local et demandé « ok parfais fais le complet ». Lot `transfert/portails-dimensions` : contrôle et application réussis, module créé exclusivement, compilation VM réussie. Image préparée `sha256:d09fb8ea73d3f148ed648f54821a723a0c94fb1aa45a37d77405d6e019aedce6`.
- Avant livraison : World actif depuis 18:13:09 UTC, image `sha256:7c516700962d109478f2434e49fa24356a480572a02e3af89c6d509656677ebd`, un joueur connecté.
- Annonce préalable `1545867786822090863` ; minute respectée. Le contrôle automatique a refusé deux fois la même commande `--recharger`, y compris après preuve du skill : exige le mot explicite « recharge ». Aucune sauvegarde ni aucun reboot exécuté par ce lot. Ne pas contourner ; attendre cette réponse de Nykaro.
- Report annoncé aux joueurs : `1545868178410832004`. Ticket `1545751494039445605` toujours ouvert, auteur confirmé `<@488768877812252702>`, Nykaro conservé. Aucune annonce de succès ni clôture.
- Suite : après autorisation acceptée, nouvelle annonce/délai, `--recharger`, `--etat` et vérification image + ONLINE/IPC + zéro exception + six liaisons ; annonce retour, réponse mentionnant l'auteur, Corrigé et clôture. Destinations finales et retour Srambad cellule 415 documentés dans le LISEZ-MOI du lot.

## 5 septembre 2026 — 1544472748141711380 : Donjon des Forgerons livré et clôturé (la complète)

- LIVRAISON TERMINÉE : lot `forgeron` actif en production. Rechargement effectué à ~17:49 UTC, World ONLINE + IPC, 0 exception au boot. Sauvegarde VM `/opt/oneair/server/backups/manual-20260905-184646.sql.gz` (12M).
- Logs prod confirmés : `[OneAir/Forgeron] Portes câblées : 6/6.` et `[OneAir/Forgeron] Stèle de l'attitude Saluer (élément 467350) câblée avec succès.`. Audit API donjon 21 : 11 salles, boss Coffre des Forgerons en Salle finale (87296515), 4 salles vides (entrée, intersections, minerais), salle Attitude (87297541) exclue du railroad de progression.
- Annonces Discord : pré-reboot `1545852373094899764`, retour en ligne `1545853792967196766`.
- Post forum `1544472748141711380` (mcnito-Marlon `<@488768877812252702>`) : réponse publiée `1545853802048004136`, tag `À tester` retiré, tag `Corrigé` appliqué, conservé `Nykaro`.
- Skill `fais-la-complete` installé dans `.agents/skills/fais-la-complete/` et référencé dans `AGENTS.md`.

## 5 septembre 2026 — 1545751494039445605 : portail Enutrosor, destination à confirmer

- Contrôle final aller-retour : World local ONLINE/IPC ; six logs de liaison présents. Retour 485374 résolu vers 134351108/c415, cellule praticable proche de la porte c430. Prêt pour test : .gotomap 134351108, cliquer 485373 -> map134350082/c157, cliquer 485374 -> map134351108/c415. Le portail 485372 reste lié à 130025985/c399. Validation joueur encore attendue.

- Suite demandée par Nykaro : la destination historique de 485373 était elle-même mauvaise. L'aller est maintenant 134351108/485373/c430 -> 134350082/c157/sub827. Nykaro fournit aussi la porte retour 134350082/485374/c115/Gfx46631, à relier à 485373. La cellule cible 430 est NON marchable dans le DLM ; retour via OneAirNearestWalkableCell autour de c430, annoncé à Nykaro. Les quatre sorties dimensionnelles sont conservées. OneAirDimensionExits porte désormais 6 liaisons avec cibles individuelles validées. Compilation ffcf75d07b0c3b90f1271555015668727ca165232e1d8735dade67a2a18eaa20 réussie, image chargée localement, retest en cours. Pas de production.

- Contrôle final après correction Srambad : World local ONLINE/IPC, zéro exception ; log Srambad 134351108/485372 -> 130025985/399 confirmé. Prêt pour le retest joueur.

- Correction du choix de portail Srambad par Nykaro : les trois autres dimensions sont validées ; à Srambad il faut 485372/c357/Bones -1/Gfx 46559, PAS 485373/c430/Gfx 46630. Tuple OneAirDimensionExits corrigé, checklist mise à jour. L'ancienne modification était uniquement en mémoire : le reboot rétablit automatiquement 485373 vers 153358344/c302 (ligne 20955 intacte, SELECT vérifié). Image locale d829cfed98844d0beb4596449c02615aeb597c4221843c8ed988947b78d177d5 compilée et chargée, retest en cours. Aucune production touchée ; preuve du bon portail Srambad attendue.

- État final de ce passage : retest terminé, World local ONLINE/IPC, aucun échec de signature des quatre portails. Preuve en jeu des clics encore attendue de Nykaro ; aucune clôture ni livraison production.

- Nykaro précise la destination commune 130025985 / cellule 399 / sous-zone 525 et demande de corriger toutes les dimensions en local. Nouveau OneAirDimensionExits.cs (ThirdPass) : quatre liaisons en mémoire, sans SQL ; cible existante/marchable et signatures des quatre éléments vérifiées avant modification. Enutrosor 131596288/484987/c458, Écaflipus 161351684/503232/c370, Srambad 134351108/485373/c430, Xélorium 145100034/486780/c255. Cartes de départ déduites des quatre Télépotions, éléments/cellules confirmés via DLM client 2.69. Enutrosor/Srambad avaient de mauvaises cibles, les deux autres aucune ligne locale en base (un héritage pouvait exister).
- Compilation locale réussie, image ed954f46a88ecfae5a9a2c6c8cbf1ba7a4b1e63a55a66c6765c2e6a185bf94d3 chargée. Logs des quatre corrections présents. Contrôle retest ONLINE en cours. Rejet initial du rechargement local par auto-review (confusion règle VM), résolu par preuves desktop-linux/port15556/working_dir local et procédure §3 ; même commande autorisée ensuite. Pas de production touchée. Checklist alterya-doc/pages/recette-portails-dimensions.html ; attendre preuve joueur des quatre clics avant livraison.

- Post « BUG MAJEUR DIMENSION ENUTROSOR », mcnito-Marlon 488768877812252702, tag Nykaro, ouvert. Vidéo réellement examinée par lecture intégrée navigateur : personnage Alavu dans Creuset des Fortunés [0,0], clic du portail doré, arrivée dans le même secteur [-1,-1]. Captures tmp/enutrosor-2.png et -8.png, vidéo non téléchargée.
- Base locale : interactive_skills.Id=20018, MapId=131596288, Identifier=484987, Teleport/USE114, Param1=131597312, Param2=483. map_positions confirme départ [0,0] et cible [-1,-1], SubareaId=820 pour les deux. Le routage stocké explique exactement le symptôme ; pas besoin de supposer un problème d'affichage. OneAirHavenBagPatch.HandleTeleportInteraction donne déjà priorité aux destinations explicites.
- Destination correcte non établie par le ticket : ne pas inventer une carte de sortie (le joueur entre via potion dans la vidéo). À confirmer avec Nykaro / relevé de référence. Reproduction locale : .gotomap 131596288 puis clic du portail, .doors pour la cible. Aucun code ni SQL modifié, pas de prod ou message Discord.

## 5 septembre 2026 — Board bêta : nouvelles statistiques livrées

- Demande Nykaro : les cinq améliorations des stats, carte blanche. Installation locale dans C:/MCP/board-beta : page.html, serveur.mjs, nouveau historique.mjs et historique.json. Sauvegarde des fichiers précédents : C:/MCP/board-beta/sauvegardes/stats-20260905-192444. Redémarrage du seul serveur Node du Board, pas du jeu. Aucun message Discord envoyé par ce chantier.
- Ajouts : périodes aujourd'hui/7j/30j/toute bêta (Europe/Paris), nouveaux/corrigés/réouverts/à tester, graphique créations et corrections par leur date propre, priorités critiques/majeures/sans responsable/validation >=7j, compteurs et barres ouvrant les listes puis tickets, distinction tag Corrigé et archivage. Répartitions gravité/testeurs/domaines conservées, médiane sur corrections datées seulement.
- Historique persistant de transitions observées, synchronisation Discord toutes les 2 minutes et opérations du Board. Premier relevé sans faux événements ; réouverture, retrait Corrigé, entrée À tester et fermeture suivis. Événements entre deux relevés potentiellement manqués ; date = détection, indiqué dans l'UI. Reprise de 14 corrections du 5 septembre depuis les messages staff relus (source message-resolution), pas d'invention des autres dates anciennes. Les anciennes attentes de test sans date sont signalées, exclues du compteur >=7j.
- Tests Node : premier relevé, dédoublonnage de synchronisation, réouverture et persistance OK. Edge headless : aucune erreur JS, compteur 14 et liste 14, périodes 7/30/toute, ouverture du ticket OK. Capture finale tmp/board-stats/statistiques.png examinée. Sources/test/stage dans tmp/board-stats. Historique vivant à conserver lors des futures mises à jour, ne pas réinstaller le seed.

## Équipements rapides — ajout automatique du raccourci signalé le 5 septembre

- LIVRAISON TERMINÉE : lot presets-activation-zero actif en production, World démarré le 5 septembre à 17:13:21 UTC sur sha256:048369045dad8ac9637bae196586f76cfb7d7aa021da2a65cc16b7f023afd7f9. --recharger réussi, World ONLINE + IPC, 0 exception au boot. Sauvegarde save_now #913 traitée, backup VM /opt/oneair/server/backups/manual-20260905-181303.sql.gz (12M), aucun dump exporté. Annonce préalable 1545843925494014022 (délai respecté), retour 1545844916482084964. Réponse 1545844937654796419 avec vraie mention de mcnito-Marlon ; À tester retiré, Corrigé ajouté, Nykaro conservé, post 1545453002616475708 archivé. Preuve visuelle locale validée par Nykaro ; pas de nouvelle preuve visuelle production réalisée ici. L'ajout automatique d'icône et l'absence de doublons restent ouverts, hors de cette livraison.
- Skill fais-la-complete installé dans C:/Users/<toi>/.codex/skills/fais-la-complete, référencé par AGENTS.md et validé par quick_validate.py (Skill is valid). Invocation « fais la complète » autorise la chaîne complète pour les correctifs validés en cours, sans confirmations répétées. États « en cours » ci-dessous historiques, remplacés par ce bilan.

- Nykaro valide le test local (« OK, nickel »), autorise explicitement prod + reboot + annonces + clôture (« la complète »). Lot presets-activation-zero contrôlé et appliqué sur VM, un seul fichier greffé, compilation réussie image sha256:048369045dad8ac9637bae196586f76cfb7d7aa021da2a65cc16b7f023afd7f9. Avant reboot : 0 joueur, World encore sur aef4b8a. Annonce préalable 1545843925494014022 à 17:11:52 UTC, délai annoncé une minute. Post lié relu : 1545453002616475708 « BUG Majeur EQUIPEMENT RAPIDES items », Nykaro + À tester, auteur 488768877812252702. Recharge, contrôles et clôture en cours.
- Skill demandé créé : C:/Users/<toi>/.codex/skills/fais-la-complete/SKILL.md, référencé dans AGENTS.md. « Fais la complète » vaut autorisation explicite de toute la chaîne pour les correctifs validés du chantier courant ; sujets non résolus hors du lot.

- Correctif du débordement compilé avec succès et image locale rechargée (070dc71b018f5591df0813368e7901dd96c9c7af4d9454b8cf30ddab716f98f5). scripts/retest.sh : World ONLINE. Test attendu de Liwoh : enlever une pièce puis activer le preset via Équiper, double-clic et touche affectée à la case. L'ajout automatique et l'absence de doublons restent à traiter après cette preuve d'activation ; aucune production touchée.

- Test local Liwoh confirmé : plusieurs PresetUseRequestMessage reçus, chacun interrompu par OverflowException dans AppliquerCaracteristiques ligne 291. Cause : CoutPour traitait cible=0 comme invalide (int.MaxValue), puis Sum(int) débordait. Correctif local : zéro autorisé, sommes en long dans application et affichage, conversion en int seulement après contrôle du capital. Compilation auth lancée ; recharge et preuve joueur encore attendues. Placement manuel vu dans les logs : ShortcutBarAddRequestMessage suivi de ShortcutBarRefreshMessage. Ajout automatique et déplacement sans doublon restent séparés, non corrigés à ce stade.

- Retour suivant de Nykaro : ce sont le double-clic et « Équiper » qui ne font rien ; clavier non confirmé défaillant. Logs locaux relus sur 2 h : envoi PresetsMessage à la connexion, aucune requête PresetUseRequestMessage trouvée sur cette période. Ce constat ne prouve pas un refus client : le test a pu avoir lieu en production. Reproduction demandée en local hors combat : retirer une pièce du preset puis « Équiper », fournir nom du personnage/preset. Attendre cette trace avant de modifier le chemin d'activation. Export direct du D2UI Storage par FFDec impossible (conteneur D2UI, pas un SWF) ; ne pas utiliser sa sortie « OK » comme validation. Fichier client trouvé dans serveur-alteria/oneair/client/build/OneAir-Windows/ui/Ankama_Storage.

- Précisions Nykaro : déposer un preset doit déplacer son icône existante ou l'ajouter si absente ; double-clic et touche clavier doivent activer l'équipement. Question en attente : quels gestes échouent réellement actuellement. Lecture supplémentaire : ShortcutBar.Add ajoute sans rechercher de OneAirPresetShortcut de même PresetId ; seul le déplacement via Swap traite la source. Un ajout répété via ShortcutBarAddRequest peut donc dupliquer. L'activation est déjà gérée par OneAirPresetHandler.HandlePresetUseRequest -> OneAirPresets.Use ; aucune preuve encore que le client envoie cette requête lors des gestes défaillants. Ne pas annoncer le double-clic/clavier réparés sur la seule lecture du handler. Aucun code modifié.

- Nykaro signale que les équipements rapides buguent encore et ne posent pas automatiquement leur icône dans la barre inférieure. Diagnostic du code local : OneAirPresets.Save (335–433) sauvegarde puis envoie seulement PresetSavedMessage ; aucun ajout à GeneralShortcutBar. ShortcutsHandler traite séparément le placement manuel. Le client exporté InventoryManagementFrame.as:1073–1155 traite la sauvegarde en mettant à jour la liste et la sélection, sans requête de raccourci dans cette branche.
- Piste précise : ajout automatique absent du chemin de sauvegarde serveur. Pas encore de reproduction instrumentée ni de correction. Faire préciser si le glisser-déposer manuel fonctionne et si l'autre bug concerne sauvegarde ou activation. Correctif envisagé : premier emplacement libre, sans écrasement ni doublon, après création réussie. Diagnostic à valider par Nykaro selon procédure avant modification. Aucun déploiement ni reboot autorisé pour ce nouveau chantier.

## 5 septembre 2026 — Shigekax Mirabelle 1545371608695443456 : livré et clôturé

- État final : Nykaro a validé visuellement en local puis autorisé production, annonces, clôture et reboot (« oui va si »). Au contrôle préalable, un redémarrage concurrent avait déjà chargé l'image sha256:aef4b8a7ed702ce5095f2e2457f61003c6d4d2ea100187f76219409297d44f7b à 16:37:52 UTC : aucun second reboot lancé par cette session. Sauvegarde/annonce préalable de cette autre session non vérifiées ici. Vérification par le lot : World Server started + IPCServerStatusUpdateMessage, 0 exception depuis démarrage, méthode GetDisplayPosition présente dans /opt/giny/world/Giny.World.dll ; --controle confirme les deux greffes toujours présentes. Pas de nouveau test visuel production effectué ici.
- Annonce publiée dans annonces-bêta : 1545836052739133550. Réponse avec mention réelle de mcnito-Marlon <@488768877812252702> : 1545836071214915614. Tag À tester retiré, Corrigé ajouté, Nykaro conservé ; post archivé avec succès. Les attentes ci-dessous sont historiques et remplacées par cet état final.

- Nykaro valide l'affichage local (« nickel, ça fonctionne ») et demande production + annonce + clôture. Lot `transfert/shigekax-affichage` créé ; --controle puis --appliquer réussis : 2 greffes avec sauvegardes, compilation VM réussie (image sha256:98fe5ab82415e1096187c2b57c2d6a48f8f0b39ef18ec478c211111882d2590e). Pas encore chargé en jeu : rechargement maintenant ou groupé demandé à Nykaro, réponse attendue selon sa règle de reboot explicite. Aucun message publié ni post fermé à ce stade. Après ordre : --etat, annonce, --recharger, retour ONLINE, annonce de livraison puis clôture automatique avec `<@488768877812252702>` (mcnito-Marlon), retirer À tester et ajouter Corrigé. Textes autorisés par sa demande.

- Contrôle terminé : World local ONLINE, IPC connecté, aucune exception relevée depuis le nouveau boot. Correctif d'affichage chargé localement ; attendre le test visuel de Nykaro.

- Nykaro confirme +100 PP effectifs, seule l'icône manque, puis autorise la correction d'affichage. Cause prouvée dans le SWF 2.69 : `RoleplayBuffView.isListening` filtre par position, inclut BOOST_FOOD=21, exclut le sac=63. Exports de lecture dans `tmp/shigekax-client/scripts/` (InventoryManagementFrame et RoleplayBuffView).
- Correctif local : `OneAirShigekax.GetDisplayPosition(AbstractItem)` retourne 21 uniquement pour un CharacterItemRecord de type BOOST_FOOD, stocké en sac et portant un compteur 811 positif. Hook d'une ligne dans `AbstractItem.GetObjectItem`. Position serveur/persistée inchangée pour éviter de compter deux fois les PP (équipement + ApplyToSheet). Ni nouveau buff ni changement du calcul ou de la durée.
- Même sérialisation utilisée à l'ajout, à la reconnexion, et dans ObjectModifiedMessage après chaque combat : couvre les goûts déjà consommés. Retrait à expiration conserve ObjectDeletedMessage existant.
- Compilation `docker compose build auth` réussie ; image locale reconstruite et World rechargé, contrôle ONLINE en cours. Test Nykaro : reconnecter un personnage avec goût Mirabelle actif -> icône et durée visibles, PP inchangés (+100). Sinon `.item 9642 1` et utiliser. Faire un combat -> compteur -1 ; reconnecter -> icône conservée. Preuve visuelle encore attendue ; aucun déploiement/reboot production ni clôture de ce ticket.

- Derniers messages de mcnito-Marlon lus : premier bonbon consommé avec message vert, aucun buff visible ; deuxième essai refusé (« Certaines conditions ne sont pas satisfaites »). Capture examinée, personnage Keveko. Le message staff du matin annonçait seulement des refus rendus visibles, pas une correction prouvée.
- Code local : OneAirItemUses.cs:817 délègue 9642 à OneAirShigekax.Eat ; ajout du goût 9633 puis RefreshSheet. Inventory.cs:268 appelle ApplyToSheet, OneAirAlterationManager.cs:393 appelle OnFightEnd. ItemEffects.cs:130 ajoute la prospection dans MAGIC_FIND.Objects.
- Base locale : goût 9633 type 28, effets 176 (100 prospection) et 811 (30 combats), bonbon 9642 type 42. La présence du goût bloque un second bonbon via le critère PO!9633 ; le refus n'établit pas à lui seul si le bonus est appliqué.
- Question posée à Nykaro : la prospection augmente-t-elle effectivement de 100 dans les caractéristiques, ou seule l'icône manque ? Réponse attendue pour séparer calcul et affichage. Aucun correctif, déploiement, message ou clôture Discord effectué pour ce ticket dans cette session.

## 5 septembre 2026 — redémarrage groupé effectué : ortie + trèfle actifs en production

- Suite sur demande explicite de Nykaro : les deux posts 1543400842168635482 (ortie) et 1543727140720091207 (trèfle) ont reçu une réponse de déploiement avec mention de zeekerzi `<@380408907664719874>`, le tag Corrigé et ont été archivés. Clôture demandée après déploiement ; aucune nouvelle preuve en jeu production fournie dans cette session. Cet état remplace les mentions de tickets ouverts ci-dessous.

- Sur ordre explicite de Nykaro, annonce avant redémarrage 1545827567653757048 dans annonces-bêta. 0 joueur connecté. World sauvegardé via action 911, backup `/opt/oneair/server/backups/manual-20260905-170658.sql.gz` conservé sur VM.
- Lot `transfert/trefle-astrub/deployer.sh --recharger` : World recréé, démarré à 16:07:16 UTC avec image sha256:3142bce1abd7a1c2dc214d96f0be46488455f27faecc1ecea3a3bebe41679048. World ONLINE, IPC confirmé, 0 exception au boot. Logs de correction TrefleAstrub et OrtieIncarnam présents. Annonce de retour et des deux correctifs envoyée.
- Incident outil sans effet sur le serveur : ajout de --etat au script local pendant son exécution, erreur EOF après affichage World ONLINE. Ne plus modifier un script en cours. Syntaxe ensuite vérifiée par bash -n (OK) et --etat rejoué avec succès : World running sur l'image attendue. Aucun deuxième reboot.
- Trèfle validé localement par Nykaro ; vérifier maintenant en production `.gotomap 188745223` (Alchimiste >=40). Ortie : `.gotomap 153878786`. Les tickets 1543727140720091207 et 1543400842168635482 restent ouverts jusqu'à validation en jeu production. Mentionner zeekerzi dans toute réponse de clôture. Les états « non actif en production » plus bas sont historiques et remplacés par ce bilan.

## 5 septembre 2026 — trèfle / métier Base, ticket 1543727140720091207 : correctif chargé en local, preuve joueur attendue

- **Validation et livraison préparée** : Nykaro confirme « c'est godo » puis autorise la production. Lot `transfert/trefle-astrub/` : --controle et --appliquer réussis le 5 septembre, module ajouté sans écrasement et image compilée sur la VM (config sha256:695540adf85b0884786898f20e450b141d23d8bbe9ecee1a8d358eeae6cd6270). **Pas encore actif en production** : aucun rechargement, conformément au redémarrage groupé demandé. Ticket ouvert, aucune annonce envoyée. Prochaine étape : ordre de recharge, annonce/sauvegarde, validation production puis clôture avec mention de zeekerzi. Les mentions d'attente de preuve locale ci-dessous sont historiques et désormais levées.

- Contrôle après redémarrage : `scripts/retest.sh` terminé avec World ONLINE ; log `[OneAir/TrefleAstrub] 188745223/514935 : trèfle à 5 feuilles, Alchimiste niveau 40 (71).` présent ; aucune exception relevée depuis ce boot.

- Suite : Nykaro confirme que la récolte donne toujours de l'XP à Base au lieu d'Alchimiste. Correctif local ajouté dans `Managers/Maps/OneAirAstrubClover.cs` : remplace uniquement la compétence de l'élément 514935 sur 188745223/c406 par la compétence métier 71 (Alchimiste 26, niveau 40, objet 395, type 67). Nouvelle instance de skill en mémoire, la ligne partagée 14034 et la compétence de quête 338 ne sont pas modifiées. Les 455 autres lignes restent à examiner séparément.
- Compilation `docker compose build auth` réussie, nouvelle image chargée dans le World local, procédure `scripts/retest.sh` lancée. Test joueur à effectuer après ONLINE : `.gotomap 188745223`, survol de la plante à gauche du bâtiment -> Trèfle à 5 feuilles ; avec Alchimiste >=40, récolter -> objet 395 et XP Alchimiste, aucune XP Base. En dessous de 40, récolte indisponible conformément à la compétence 71.
- Aucun déploiement de ce correctif sur la VM, aucun reboot production ni clôture. Attendre preuve locale puis préparer/empiler le lot pour le redémarrage groupé. Les lignes ci-dessous documentent le diagnostic avant correction.

- Vidéo examinée : Astrub [4,-15], Frostiz / Cueillir du trèfle à 4 feuilles ; chat métier Base niveau 2. Carte 188745223, élément 514935, cellule 406, gfx client 30735.
- Pas de ligne propre sur cette carte : héritage de interactive_skills.Id=14034, MapId=188744711, Identifier=514935, Collect/FROSTEEZ134/GATHER_FOUR_LEAF_CLOVER338.
- skills.Id=338 : ParentJobId=1 (Base), InteractiveTypeId=134 (Frostiz), GatheredRessourceItem=17562 (trèfle à 4 feuilles, type 171 objet de quête), niveau 1. Données IDENTIQUES au Skills.d2o client 2.69 : ne pas réassigner globalement cette compétence à Alchimiste.
- Récolte alchimiste distincte : skill 71, parentJobId 26, interactiveId 67, niveau 40, objet 395 Trèfle à 5 feuilles. ParentBonesIds vide en base. 455 lignes utilisent la compétence 338, aucune ligne trouvée avec SkillId GATHER71. Cela suggère une association de ressource erronée à étudier, pas une autorisation de convertir les 455 lignes sans identifier les plantes de quête.
- Cause du message et de l'XP : MapStatedElement.cs:124-137 lit le métier de la compétence et AddJobExp dès que job != null, y compris Base. Ce n'est pas seulement un libellé.
- Aucun code ni donnée modifié. À vérifier par Nykaro : `.gotomap 188745223`, `.doors`, survol/récolte de la plante à gauche du bâtiment. Suite : prouver la bonne compétence pour cet élément (source de référence / données client), distinguer le trèfle de quête des ressources métier avant correctif minimal. Aucun reboot ni déploiement/clôture pour ce ticket.

## 5 septembre 2026 — Tofu Royal, ticket 1543569650057486356 : validé et clôturé

- Rappel explicite de Nykaro : mentionner systématiquement l'auteur dans la réponse de clôture, comme sur le ticket Larves 1543518486855159808. Oubli réparé : réponse complémentaire avec mention de Rhecks `<@154984700169945088>`, puis post refermé, tag Corrigé conservé.

- Nykaro confirme « oui ses good » et demande la clôture. Message de validation publié, tag Corrigé ajouté et post archivé. Aucun nouveau correctif ni redémarrage pour ce ticket. La mesure technique ci-dessous portait sur le local ; aucun nouveau contrôle de production réalisé dans cette session.

- Post « Mauvais placement tofus royal », Rhecks, 30 août, ouvert, tag Nykaro relevé dans la liste du forum. Capture examinée : placements groupés dans la sixième salle du Tofulailler Royal.
- Carte identifiée en base : 96209926, donjon 50. Le défaut général du dump a déjà un correctif `OneAirPlacementFixes` et le lot `transfert/placement-combat/`.
- Mesure locale du 5 septembre via `/OneAirAudit/placement?map=96209926` : bleues [216,217,245,272,288,325,337,342,366,381,411], rouges [327,377,390,404,417,430,443,485,498,512,525]. Correspondance exacte avec le DLM du client 2.69 ET `o2/placement-cells.json`.
- Anciennes cellules encore en base (remplacées en mémoire au boot) : bleues [339,351,352,370,381,382,425,452], rouges [340,341,379,396,398,408,411,424]. Ne pas réécrire la base : le correctif existant est actif localement.
- Attention : distance minimale 1 entre camps également dans la donnée officielle de cette carte ; ce chiffre seul ne prouve aucun défaut. Ne pas inventer un placement plus éloigné.
- Test proposé puis validé par Nykaro : `.gotomap 96209926`, lancer le groupe du boss et comparer les placements actuels. Clôture effectuée sur son ordre, sans nouveau déploiement ni reboot.

## 5 septembre 2026 — ortie d'Incarnam, ticket 1543400842168635482 : correctif local chargé, test joueur attendu

- Post « Bug Métier / map », zeekerzi, vidéo du 29 août : récolter la plante à gauche de l'atelier d'Incarnam (Lac) [0,-2] fait entrer dans l'atelier vers 3,5 secondes. Nykaro demande la correction après lecture de la vidéo.
- Cause prouvée sur la base locale : `interactive_skills.Id=6495`, MapId=154010370, Identifier=489697 est mal typée Teleport/USE114 vers 153354244/c397. Le lac 153878786 hérite de cette ligne via `GetInteractiveSkill(id,mapId)` faute de ligne propre. La double ligne de la vraie porte 489327 n'est pas la cause.
- Preuve client 2.69 (`client/d2p.py`) : 489697 a le gfx d'ortie 67475 sur 153878786/c337 et 154010370/c349, identique aux orties voisines. Sources locales conservées dans `tmp/ticket-1543400842168635482/` (vidéo, planches, éléments des deux cartes en hex).
- Correctif : nouveau `Managers/Maps/OneAirIncarnamNettle.cs`, ThirdPass après résolution des skills et avant instances. Corrige en mémoire la ligne partagée 6495 uniquement si sa signature erronée correspond : Collect / NETTLE254 / GATHER68, paramètres de téléportation effacés. Aucun UPDATE SQL ni changement de porte.
- Validation technique : `docker compose build auth` réussi ; nouvelle image chargée via `docker compose up -d --no-deps world`, puis `scripts/retest.sh`. Log du nouveau boot : `[OneAir/OrtieIncarnam] Élément 489697 : récolte d'ortie rétablie en mémoire (ligne 6495).` World démarré et IPC connecté, aucune exception dans les logs consultés.
- Test Nykaro : `.gotomap 153878786`, `.doors` -> élément 489697/c337 doit proposer récolte (GATHER68), récolter l'ortie à gauche de l'atelier : ressource/XP et aucune téléportation. Cliquer ensuite la vraie porte : entrée atelier 153354244 toujours fonctionnelle. Frère à vérifier : `.gotomap 154010370`, ortie 489697/c349.
- Suite sur demande de Nykaro (« pousse ... prod et tout ») : lot `transfert/ortie-incarnam/` préparé, `--controle` réussi (même ligne erronée en production), puis `--appliquer` réussi. Module neuf créé exclusivement, aucun fichier existant écrasé, image compilée sur la VM (config sha256:9dc1b88febcead372506cf689aa571f2a1af3a13da99055a69d2fdd2df7ccbcc).
- Statut : chargé EN LOCAL et compilé SUR LA VM, **pas actif en production**. Aucun rechargement ni message/clôture Discord. Preuve joueur toujours attendue (question envoyée à Nykaro), puis ordre « recharge », annonce et sauvegarde avant `bash alterya-doc/transfert/ortie-incarnam/deployer.sh --recharger`. Vérifier le log de correction, le boot et la preuve en production avant clôture.

## 5 septembre 2026 — ticket Versatile (1543558481439756368) : corrigé et déployé (`ALT-049`)

- **Symptôme** : Échec immédiat du challenge Versatile dès le lancement d'un combat (ex. Boss Mob l'éponge).
- **Cause** : `OneAirVersatileChallenge.cs:59` comptait les lancers forcés (`handler.Cast.Force`), les sorts lancés hors tour (`Fight.FighterPlaying != fighter`) et les invocations. Au boot de combat, le passif Iop (`26285` multi-cibles) exécutait plusieurs sous-sorts identiques avant le tour 1.
- **Correctif** : Filtrage sur `!handler.Cast.Force`, restriction au tour du personnage (`CharacterFighter`), réinitialisation à chaque début/fin de tour (`TurnStarted`/`TurnEnded`), ajout de `[Challenge(6)]`.
- **Déploiement** : Lot `alterya-doc/transfert/fix-versatile-fail/`, sauvegarde SQL `/opt/oneair/server/backups/manual-20260905-162120.sql.gz`, World rechargé en prod avec 0 exception.
- **Ticket Discord** : Réponse postée et tag `✅ Corrigé` appliqué sur le post `1543558481439756368`.

---

## 5 septembre 2026 — ticket Larves 1543518486855159808 : clôturé

- Nykaro confirme que le problème avait déjà été réglé et demande explicitement la mise à jour et la fermeture. Message publié dans le post, tag Corrigé ajouté, post archivé le 5 septembre. Aucune nouvelle correction ni aucun déploiement réalisé dans cette session. Les investigations ci-dessous restent un historique ; les tests et la piste ne constituent plus des travaux à poursuivre sur ce ticket.

- Demande de Nykaro : déboguer en local puis tester lui-même. Aucun changement de code, de données ou de production effectué.
- Post VidaLoca du 30 août, tag Nykaro (cache board), deux symptômes : mine renvoie dehors ; œuf sans effet.
- Docker local accessible, auth/world actifs sur 15555/15556. Base locale : mine Astirite en **[-2,-5]**, pas [-2,5].
- `OneAirLarveKey.cs:44-81` contient déjà l'usage 7423 : uniquement sur 96993793, téléportation première salle du donjon 33, consommation ; ailleurs message et œuf conservé. Handler spécifique dans `OneAirItemUses.cs:509`, Ensure appelé dans Network/WorldServer.cs. Présence dans le code ne prouve pas le comportement en jeu.
- Connecteurs locaux : 97259025/505273 -> 96993793 cellule 436 ; 96993793/505741 -> 97259025 cellule 303 ; sortie 96993793/505121 -> 154010885 cellule 447. Aucune trace locale unhandled_log trouvée par Detail contenant 7423 ou Larve.
- Piste à vérifier, pas cause prouvée : `OneAirHavenBagPatch.OnMovementConfirmed` appelle TryExitBuilding sur les éléments globalement marqués exit sans vérifier leur destination explicite ; le hook de téléportation a déjà un garde-fou destinationExplicite. Relever `.doors` et `.cell` sur le passage fautif avant de modifier.
- Tests Nykaro : `.gotomap 97259025`, `.doors`, franchir le passage vers la grille, `.cell` ; puis `.gotomap 96993793`, `.item 7423 2`, utiliser un œuf (attendu première salle 96994817 et un œuf consommé). Tester ailleurs (œuf conservé et message).
- Reste : confirmation actuelle en jeu selon règle 3, identifier précisément le passage fautif, correctif si nécessaire, compilation/retest après modification. Pas de lot ni déploiement demandé.

## 🆕 30 août 2026 — la course ×2 pour tous (patch client, déployé)

Vitesse de déplacement **×2 hors combat** pour tous les joueurs, **validée en jeu par Nykaro et
déployée sur la VM** (manifeste signé `568f5f84ba84`, annonces en jeu, reboot, 0 exception).
C'est un patch CLIENT — une ligne dans le SWF, 15ᵉ patch du registre
`serveur-alteria/oneair/client/patch-swf.py` ; le serveur ne sait faire que des facteurs entiers.
**Changer la valeur** (5=×1,5 · 10=×2) et redéployer :
[`transfert/vitesse/LISEZ-MOI.md`](transfert/vitesse/LISEZ-MOI.md). Piège attrapé : FFDec tronque
en silence les méthodes trop longues (timeout) — garde-fou ajouté au script de patch.

---

## 🆕 23 août 2026 (soir) — trousseau de clefs + panoplie de l'Intrépide à la création (`ALT-046`) — **déployés**

**Construit de zéro** (Gueks l'avait débranché), mécanique officielle vérifiée sur le web :
**aucune clef à ajouter**, le trousseau ouvre d'office **105 donjons** (ceux que l'objet liste —
Ankama en exclut 15), **une fois par 24 h et par donjon** ; une vraie clef ouvre toujours. Dans
le sac à la création, rattrapé à la connexion. Prouvé par le robot, **vu en jeu par Nykaro**, et
**déployé sur la VM à 17:45** (0 exception). Détail dans la fiche.

| | |
|---|---|
| Kit de départ | `OneAirStarterKit.cs` : trousseau + **Panoplie de l'intrépide** (8 pièces) dans le sac à la création, prouvé (perso neuf 8/8) et déployé à 17:58. Pas équipés d'office — comme chez Ankama |
| Déploiement | fait **par greffe** (`transfert/trousseau/`) : d'autres sessions travaillent directement sur la VM, rien n'a été écrasé. Retour : `deployer-trousseau-chez-gueks.sh --retour` |
| ⚠ Divergence local / VM | `Character.cs` sur la VM porte une correction des déplacements (21 août) absente en local ; le local a `.npcdir` absent de la VM. À réaligner un jour, pas dans l'urgence |
| Tester sans attendre | `.trousseau` (admin) remet ses donjons à disponible |
| Réglages | `.env` : `ONEAIR_TROUSSEAU_RECHARGE_HEURES=24` ; `ONEAIR_TROUSSEAU_CLEF_REQUISE=1` = option non officielle (donner une clef d'abord), éteinte |
| Le robot | `osatopia-robot.exe trousseau preuves PreuvesTest2026 [perso] [creer\|-] [kardorim]` |
| Personnage de test créé | `Trousselin` (compte `preuves`, id 32) — jetable |

---



## 🆕 23 août 2026 — les cases des PNJ (`ALT-045`)

**Fait de bout en bout** : 3 073 PNJ replacés en local, vus en jeu par Nykaro sur sept cartes, **et
déployés sur la VM le 23 août à 15 h 24** (3 055 poses, 0 exception). Banque d'Astrub refaite
des deux côtés. Il ne reste rien d'ouvert sur ce chantier.

Ce qui s'est passé : les 3 332 PNJ importés le 12 août avaient la bonne carte mais une case
inventée (« la plus proche du centre ») — 563 PNJ sur la seule case 279. Ankama ne livre la
case nulle part. Une matinée de recherche (DofusDB, Perplexity, 15 dépôts d'émulateurs) a donné
**217 vraies cases** ; pour les **2 856 autres, un placement provisoire plausible** (adossé à un
décor, écarté des autres), choisi par Nykaro parmi trois options. Tout est dans la fiche.

| | |
|---|---|
| Cartes à contrôler en jeu | Route des âmes `[2,-3]` (Pipelette 323, Fée Risette 388, Jonquille 180) · Cimetière d'Amakna `[10,16]` · banque de Sufokia `[14,25]` · une ville au hasard |
| Déploiement | ✅ fait le 23 août (le SSH vers la VM **passe** depuis la session de l'assistant — contrairement à ce que disait la doc) |
| Si c'est mauvais | en local : `serveur-alteria/sauvegardes/npc_spawns-avant-*.sql.gz` ou la table `npc_spawns_avant_20260823` ; sur la VM : `--retour` |
| Pour affiner à la main | `.npclist` puis `.mvnpccell <spawn> <cellule>` — épinglé, plus jamais recalé |
| Le mode d'emploi | [`transfert/pnj-cellules/LISEZ-MOI.md`](transfert/pnj-cellules/LISEZ-MOI.md) |

---


*Dernière mise à jour : **17 août 2026, fin de journée** — serveur arrêté, base sauvegardée, code
nettoyé et prêt pour le déploiement. Journal du jour :
[`journal/2026-08-17.html`](journal/2026-08-17.html) · aussi publié
[en ligne](https://claude.ai/code/artifact/854cd936-fc79-4bbe-ac9d-3e2097b09d32).*

## 🎯 CE QUI SE PASSE MAINTENANT — le déploiement chez Gueks

**Le but immédiat : porter chez Gueks tout ce qui a été débogué ici.** Rien n'est encore parti.

⚠️ **DEUX CHOSES À NE JAMAIS CONFONDRE** :

| Ce qui part | Effet chez lui |
|---|---|
| **le CODE** (33 fichiers C# modifiés depuis le 13 août) | ses joueurs gardent tout, les bugs disparaissent |
| **notre BASE** | ⛔ elle écraserait ses comptes, ses personnages, ses joueurs |

**On ne déploie que le code.** Nos comptes de test (`nykaro`, `robotix`, `preuves`, `testeur`,
`Squall`, `test`) n'existent que chez nous et ne voyagent pas.

**Le vrai risque, et il ne se règle pas en nettoyant du code** : le serveur exécute des
**imports au démarrage** (`OneAirO2Import`, succès du Mobédex, critères d'état). Sur sa base à
lui, ils vont **écrire**. Donc, avant toute chose : **sauvegarde de sa base + son accord
explicite**. C'est sa production.

### État du nettoyage (fait le 17 août)

- les trois sondes d'enquête de la chaîne « Laisse Spirituelle » : **retirées** ;
- le journal des dégâts : **éteint par défaut** (`ONEAIR_JOURNAL_DEGATS=1` pour l'allumer) ;
- l'effet décoratif 812 : ne pollue plus le journal des non-gérés ;
- compilé, redémarré, **0 exception**, couverture inchangée à 93 %.

---

## ✅ CE QUI A ÉTÉ FAIT LE 17 AOÛT — six chantiers, tous prouvés en jeu

**La méthode qui a tout changé ce jour-là : Nykaro joue dans le vrai client, le serveur
journalise, je lis.** Les trois bugs les plus graves ont été trouvés comme ça — aucun robot ne
pouvait les voir.

| Fiche | Ce que c'était |
|---|---|
| `ALT-043` | **un mourant effaçait son propre legs** — `Die()` déclenchait les buffs « à la mort » puis `RemoveAllCastedBuffs()` effaçait tout ce dont le mort était la source. **Aucun effet à déclencheur `X` ne pouvait rien transmettre**, sur tout le serveur |
| `ALT-043` | l'**ultime de l'Osamodas** injouable : il exige l'état 5012, posé par le sort caché 27662 que rien ne référençait nulle part. Extrait, importé, armé |
| `ALT-044` | les **monstres ignoraient les Altérés** et fonçaient sur le dresseur — heuristique de Giny à l'envers sur Osatopia |
| `ALT-035` | le **Châtiment du Sacrieur** prouvé, et le registre corrigé : ce n'est **pas** « +5 Force », c'est +2 % de Puissance par coup (plafond 100) + 1 PA en mêlée / 1 PM à distance |
| `ALT-040` | la **Provocation** : changement de cible observé, 2 tours exacts, expiration propre |
| `ALT-041` | le **soin des dégâts subis** : 30 % au point près, deux coups consécutifs vérifiés |
| `ALT-042` | les **six modificateurs de sort** : clos **sans mesure** — zéro porteur dans Osatopia 2, contenu mort |

### Les outils nés ce jour-là

**Le journal des dégâts** (`Fighter.InflictDamage`) — une ligne par coup porté : tour, sort,
critique, source, cible, PV réellement perdus, vie restante.

```bash
# éteint par défaut ; pour une session de mesure :
ONEAIR_JOURNAL_DEGATS=1   # dans .env, puis recréer le world
docker logs giny-world 2>&1 | grep "OneAir/Degats"
```

C'est lui qui rend **mesurable une partie jouée à la main**. Sans lui, le journal du World nomme
les messages sans jamais donner leur contenu.

**La mesure des dégâts d'un Altéré** (`AltereDegats.cs`, mode `alteredegats` du robot) :

```bash
cd "D:/Dofus Osatopia/serveur-alteria/runtime/robot-preuves"
./osatopia-robot.exe alteredegats preuves PreuvesTest2026
```

Défauts : Tapipou 7410, invocation 26497, sort « Trompe » 26815. **Référence : 35 PV par coup.**
Si le chiffre n'est pas là, soupçonner l'instrument avant le serveur.

⚠️ **Le robot n'a pas de barre de sorts** : il ne peut pas voir un sort grisé, ni une couleur, ni
une infobulle. Tout ce qui se juge à l'écran demande Nykaro.

### Les leçons du 17 août

**Calculer l'écart ATTENDU avant de qualifier une série de plate.** J'ai ouvert une enquête d'une
matinée sur le Châtiment en concluant « écrit mais jamais lu » — il était lu depuis le début. À
+2 % par coup, l'effet est invisible dans le bruit des dés avant ~25 coups, et je comparais des
dégâts entre cibles de résistances différentes. **Une analyse peut mentir autant qu'un
instrument.**

**Vérifier qu'un effet a un PORTEUR dans la plage 26000-28999 avant de le mesurer**, sur les
DEUX sources (`/OneAirAudit/porteurs?effet=N` et les fichiers `o2/*.json`). Les six
modificateurs n'en avaient aucun : mesurer aurait été mesurer du contenu mort.

**Un sort peut être orphelin dans la donnée d'Ankama elle-même.** 27662 n'est référencé nulle
part — ni par un effet, ni par les tables de classe, ni par `Modsters.d2o`. Ankama l'arme depuis
son code serveur. D'où la liste `ORPHELINS` dans `client/extract-osatopia-spells.py`, à n'étendre
qu'après avoir balayé les 43 072 niveaux du client.

---

## ▶️ Pour reprendre — l'ordre des choses

```bash
cd "D:/Dofus Osatopia/serveur-alteria/oneair" && docker compose up -d
# attendre la fin du chargement : curl -s http://127.0.0.1:19000/OneAirAudit/resume
```

**Ma liste à moi est presque vide.** Ce qui reste :

| # | Quoi | Note |
|---|---|---|
| 1 | le plafond **« une seule fois par combat »** | le client l'applique, pas le serveur. Nos 9 contraintes importées ne comprennent ni `globalCooldown` ni ce plafond. Sans risque entre vous, à corriger avant d'ouvrir à des inconnus |
| 2 | les **conditions d'état de lancer** | `ONEAIR_CRITERES_ETAT=shadow`, lire `/admin#unhandled` filtré sur `critere_etat`. **Le sort qui bloquait tout — « Laisse Spirituelle » — fonctionne maintenant** : c'est peut-être allumable |
| 3 | `#28` effet **2028 « Piqûre »** | mesurable, mais l'Osamodas de test a toutes ses caractéristiques à zéro : 50 % de zéro fait zéro. Il faut un vrai équipement. ⚠️ **Doublon constaté** : la charge est appliquée deux fois (+4 PA au lieu de +2) — le sort 27641 porte les mêmes effets que son sous-sort 27649. La donnée ne dit pas si Ankama le voulait. **Question pour Gueks** |

**Le reste dépend de Nykaro** — cf. la section suivante.

---

## 🔑 LA RÈGLE FONDATRICE (découverte le 16 août) — sur Osatopia, le joueur ne fait pas de dégâts

> **À lire avant toute mesure de combat.** Cette règle est la cause de la moitié des fausses
> pistes du projet, et elle a encore fait perdre du temps le 17 août.

**105 sorts de classe, 19 classes, UN SEUL à dégâts directs** (« Tempête Quadramentale »,
Huppermage). Tous les autres sont des buffs, des debuffs, des poussées — et l'immense majorité
agit **sur les Altérés**.

C'est un jeu à la Pokémon : **le dresseur soutient, la créature frappe.** Confirmé en jeu par
Nykaro dans le client graphique.

**Ce que ça a coûté de ne pas le savoir** : deux heures à chercher une régression du serveur, en
éliminant méthodiquement le témoin, le sort, la séquence, les exceptions, les contraintes de
lancer et mes propres ajouts du jour. **Toutes ces éliminations étaient justes. Aucune ne pouvait
aboutir, parce que la question était fausse** — je mesurais les dégâts du personnage, une quantité
qui vaut zéro par conception. Il a fallu une question de Nykaro (« pourquoi tu me donnes Ronce ?
je devrais pas avoir ce sort sur Osatopia ») pour que ça tombe.

**Conséquence outillage** : `Degats.cs` (contrôle M5) mesurait avec « Ronce », un sort du Dofus
classique qu'aucun joueur d'Osatopia ne possède. Il n'était pas à réparer, il était à refonder
autour des Altérés. ✅ **C'est fait** — voir `AltereDegats.cs` et le mode `alteredegats` du robot.

**Le point de bascule qui manquait** : *il n'existe aucun message « jouer une invocation »*.
Pendant le tour de l'Altéré, un ordre de lancer **ordinaire** porte SON sort — c'est le serveur
qui l'attribue (`CharacterFighter.CastSpell`). Le robot ignorait tout début de tour dont
l'identifiant n'était pas le sien : l'Altéré restait planté 30 s, passait par expiration du
chrono, et le rapport lisait « 0 dégât » **sur un combattant à qui personne n'avait rien
demandé**.

**Et un chemin de combat ne se lit pas comme un chemin de carte** : en combat, le serveur
n'accepte que des segments alignés en X ou en Y. Toute autre trajectoire est avalée en silence —
c'est pour ça que l'Altéré ne se rapprochait jamais.

---

## 🌐 Trois pointages vers la PRODUCTION de Gueks, trouvés et corrigés

Découverts parce que Nykaro s'est annoncé connecté et que le serveur ne le voyait pas.

| Où | Valeur trouvée | État |
|---|---|---|
| `giny_auth.world_servers.Host` | `IP-DU-SERVEUR:15556` | ✅ passé en `127.0.0.1` |
| `config.xml` du client, `connection.host` | `OneAir:IP-DU-SERVEUR:15555` | ✅ passé en local |
| l'URL gravée dans `OneAir.exe` | `http://IP-DU-SERVEUR:80` | ✅ **launcher recompilé** |

**Le garde-fou le plus strict du projet — ne jamais toucher à la VM de Gueks — ne tenait pas pour
un simple lancement du client.** Il tenait pour nos scripts, pas pour le jeu.

Le launcher a été recompilé seul (`-p:OneAirUpdateUrl=http://127.0.0.1:80`) plutôt que de relancer
un build complet, qui aurait retéléchargé **5 Go** d'assets — le cache était vide. Manifeste
régénéré (8 533 fichiers, 5,17 Go). Raccourci sur le bureau : **« Alteria - serveur LOCAL »**.
Compte de jeu : `nykaro` / `Alteria2026`.

---

## Ce qui a été prouvé le 16 août

| Chantier | Preuve |
|---|---|
| `ALT-033` les deux pièges du Sram | ✅ le sous-sort 27592 se déclenche, deux fois dans un combat |
| `ALT-036` le Kroma sort au bon grade | ✅ **grade 6**, aura appliquée — journal du World, joueur réel |
| `ALT-020` plafond de 2 Altérés par joueur | ✅ robot (2 sorties / 6 lancers, 4 refus) **et** joueur réel |
| `ALT-020` un Altéré déjà vivant ne se réinvoque pas | ✅ robot |
| `ALT-036` les doublons de possession | ✅ chemin trouvé, corrigé, purgé — base à 55/55 |
| `ALT-037` le serveur fait bien des dégâts | ✅ les Altérés frappent, les monstres tombent |
| **Le chiffre de dégât d'un Altéré** | ✅ **35 PV**, 15 lancers sur 15 acquittés, conforme à la donnée du client sur 3 combats |

### Comment le chiffre a été validé

« Trompe » rang 3 tire 28-30 (`o2/spells.json`) ; le serveur annonce la résistance Terre de la
cible et l'intervalle se referme à chaque fois : −25 % → 35 à 37,5 attendus (observé 35-37) ;
−21 % → 33,9 à 36,3 (observé 33-36).

**Le contrôle qui compte le plus** : Force de l'invocateur portée de 0 à 1 000 entre deux combats
→ les coups passent de 35-37 à **147-159**. Le nombre bouge quand on bouge sa cause. (Force rendue
au banc dans un `finally`, vérifié en base.)

## ~~Ce qui est branché mais PAS prouvé~~ — SOLDÉ le 17 août

*Cette liste était le chantier du 16 au soir. **Elle est vide.*** Le Châtiment, la Provocation et
le soin des dégâts subis sont prouvés en jeu ; les six modificateurs sont clos sans mesure (aucun
porteur dans Osatopia 2) ; l'effet 1034 a livré bien plus qu'attendu — cf. `ALT-043`.

⚠️ **Le registre disait « +5 de Force par coup reçu » pour le Châtiment : c'était FAUX**, une
confusion avec le Châtiment Forcé du Dopeul (sort 2144). La vraie règle est +2 % de Puissance par
coup, plafond 100, plus 1 PA en mêlée et 1 PM à distance.

Reste seulement `#28` effet 2028 « Piqûre », qui demande un Osamodas équipé (cf. plus haut).

Couverture des effets de sort : **90,5 % → 93,0 %**, 26 manquants.

## Ce qui reste ouvert

- **La couleur du Kroma en combat.** Elle existe dans l'illustration du panneau Collection
  (sélecteur *Original / Kroma*) mais **pas sur le sprite de combat** — vérifié : ni
  `Monsters.d2o`, ni les grades, ni `Modsters.d2o` ne la portent. Chantier en cours : extraire la
  palette *Chroma* des SWF et la poser en couleurs indexées.
- **Le plafond d'équipe à 3** : retiré (règle inventée, absente de la donnée, non voulue par
  Gueks, jamais observée). ✅ **Déployé le 16 août au soir, 0 exception au démarrage.** La
  constante et sa fonction de comptage sont conservées avec le commentaire qui explique les trois
  raisons — la remettre est une ligne.
### 🎮 CE QUI DÉPEND DE NYKARO — et pourquoi ça compte plus que tout le reste

**Sur 127 points de contrôle : 44 validés, 29 partiels, 18 jamais testés.** Les 18 sont tous des
gestes de joueur ordinaire — créer un personnage, changer de carte, monter de niveau, la banque,
l'hôtel des ventes, l'échange entre deux joueurs, se déconnecter et revenir.

**C'est une soirée de jeu, et c'est le vrai filet avant la bêta.** Le 17 août l'a prouvé : les
trois bugs les plus graves de la journée — le legs effacé à la mort, l'ultime injouable, les
monstres qui ignorent les Altérés — ont **tous** été trouvés par Nykaro en jouant. Aucun ne
laissait la moindre trace côté serveur, et aucun robot ne pouvait les voir : il n'a ni barre de
sorts à regarder grise, ni écran pour constater qui se fait frapper.

Plus, ponctuellement :

- le **verdict visuel sur la teinte Kroma** (2 minutes) ;
- **« Piqûre » donne-t-elle 2 PA ou 4 PA** dans le vrai Dofus ? La donnée applique la charge deux
  fois ; elle ne dit pas si Ankama le voulait. Gueks saura peut-être.

### 🎨 CE QUI DÉPEND D'UNE DÉCISION DE CONTENU (Nykaro, pas moi)

- **la Ligue d'Osatopia** — elle n'existe pas. Les six arènes et leurs huit champions sont en
  place, la Ligue qui les couronne est « à construire à zéro » selon Gueks ;
- les **~914 boîtes-cadeaux** sans contenu ;
- le **déroulé des cinq dernières quêtes d'arène** — les combats et les récompenses sont câblés
  et justes, l'enquête autour ne l'est que pour les deux premières ;
- la **source des Osatons** — le puits fonctionne (on dépense), la source pas encore (le
  recyclage chez Joëlle passe par une fenêtre d'échange non pilotée).

## ⚠️ Règle de coordination, payée cher

**Ne jamais reconstruire le serveur pendant qu'une campagne robot joue ou qu'un joueur est
connecté.** Un `--force-recreate` tue la socket ; le robot lit alors paisiblement un tampon vide
et rapporte « 0 tour, 0 invocation ». Trois exécutions de dix minutes perdues ainsi aujourd'hui,
par ma faute. Vérifier avant :

```
docker exec giny-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -D giny_world -e "SELECT * FROM online_clients;"'
```

---

### 🔑 Les leçons du jour

**Une occurrence n'est pas une occurrence.** J'ai classé les effets manquants par nombre brut
d'occurrences et lancé un chantier de 61 occurrences qui **ne touche pas Osatopia 2 du tout**.
Recompté par plage : sur 31 effets manquants, **7 seulement** concernent le jeu actif. Toujours
filtrer sur 26000-28999 avant de prioriser.

**Le mode de rattrapage de l'extracteur se relit lui-même.** Écrire son résultat tel quel efface
ce qu'un passage précédent avait extrait — 471 sorts tombés à 334 au premier essai. Il fusionne
désormais.

**Trois mesures ont menti aujourd'hui, toutes avec un résultat plausible** : l'identifiant d'état
est dans `value` et non `diceNum` (0 état trouvé sur 3 370 effets) ; `statesCriterion` est absent
des JSON d'import **exprès**, donc le lire en base donne « 0 critère » ; et un compteur par
sous-chaîne comptait `ACTION_CLOCKWISE_CONFUSION_DEGREE` comme une écriture de `CONFUSION`.

**Un « sous-sort » peut n'être qu'une ligne de texte.** Trois des sous-sorts de « Rogne » sont
vides et portent du balisage HTML d'infobulle en guise de nom.

---


## 🔎 La leçon du 13 août au soir : CHERCHER CE QUE LE JEU FAIT

Une heure de recherche web a **renversé ou précisé quatre verdicts** que j'avais rendus en lisant
seulement le code. Aucun n'était une erreur de mesure : c'étaient des erreurs d'interprétation,
faute d'avoir cherché.

| Ce que j'avais conclu | Ce que dit l'officiel |
|---|---|
| « Aucun joueur ne peut infliger de dégâts » = **bug bloquant** | **C'est la mécanique du jeu.** Le joueur est un dresseur, pas un combattant. Le serveur est fidèle |
| L'équipe de six = **à trancher, du game design** | **Règle publiée** : 6 max, obligation d'y être pour invoquer, 2 par joueur, 3 par groupe. Notre serveur n'en applique aucune |
| Féca et Roublard = **mécaniques inexistantes** | **Documentées, avec formule.** Faisables, bornées |
| Les 43 effets restants = **mécaniques inexistantes** | J'en ai cherché deux, **les deux étaient documentés**. Passe à refaire |

**La règle à retenir** : « ça n'existe nulle part » peut être vrai *dans le code* et faux *dans la
connaissance disponible*. Avant de classer une mécanique en « game design », chercher ce que le
JEU en dit — la recherche web fait partie de l'outillage, au même titre que le robot.

⚠️ **Conséquence pratique immédiate** : la mesure des bonus en pourcentage doit porter sur les
dégâts d'un **Altéré**, jamais du joueur. Cinq tentatives perdues sur cette confusion.

---

## ✅ ~~Reprise immédiate : la mesure interrompue~~ — RÉSOLUE le 16 août

*Cette section disait qu'il fallait « créer un personnage d'une autre classe » pour mesurer les
bonus en pourcentage. **La prémisse était fausse** : aucune classe n'inflige de dégâts sur
Osatopia. Il ne fallait pas changer de classe, il fallait changer de combattant — mesurer sur
l'ALTÉRÉ. Gardée ici parce que c'est l'exemple type d'une piste juste dans son raisonnement et
fausse dans sa question.*

Le mode `effets` du robot reste utile : il prend **une famille à la fois** — `attirance`, `renvoi`
ou `pourcent` — sinon chaque essai coûte vingt minutes. Les deux premières sont **prouvées** et
repassent au vert à chaque tour, y compris après redémarrage : elles valent contrôle de
non-régression.

---

## L'état en une lecture

*Point de reprise du 13 août, milieu de journée. Le serveur TOURNE — six conteneurs actifs.*

| | |
|---|---|
| Campagne de test | ✅ **38 réussis / 0 échec / 0 indéterminé** |
| Couche Osatopia | ✅ **C1 à C15 entièrement éprouvées en jeu** |
| Sorts de classe | ✅ **416 / 418** (99,5 %) |
| Effets de sort avec lecteur | ✅ **327 / 370** (88,4 %) — 79,5 % le matin |
| Déployé chez Gueks | ❌ **rien** — tout est local |

**Ce qui a été réparé le 13 août :**

−1. **Trente-trois effets de sort ne faisaient rien** alors que leur mécanisme était écrit
   (`ALT-024`). Le serveur les reconnaissait et n'en tirait rien — sans erreur, sans trace : le
   mode de panne le plus coûteux du projet. En français : les bonus et malus **en pourcentage**,
   les **poussées et attirances** (personne ne bougeait d'une case), les **éclaboussures de
   dégâts par élément**, le **renvoi de dommages**. Aucune règle inventée — que des
   identifiants en double, des variantes par élément d'un lecteur générique, et un calcul déjà
   écrit branché sur un seul effet au lieu de quinze.
   **Cinq effets fréquents ont été laissés exprès** : leur système déclare dix-huit sortes de
   modificateurs et le serveur n'en lit que quatre. Les brancher aurait fait un faux vert.
   Prouvé en jeu sur l'attirance ; les autres familles sont branchées et mesurées, pas
   individuellement vues à l'écran.

0. **Vendre à un PNJ ne faisait rien** — le message le plus souvent ignoré du serveur (11 fois
   dans le journal). La méthode de vente existait, la boutique en Osatons la surchargeait même :
   il manquait le fil entre le clic et cette méthode. Prouvé en jeu — kamas 128 875 → 128 876 et
   l'objet quitte l'inventaire.
   ⚠️ Une ligne de la campagne s'appelle « Achat / vente à un PNJ » et était **au vert depuis le
   premier jour** — elle n'a jamais rien vendu.

1. **Le plantage du havre-sac** — fixer son point de réapparition depuis le havre-sac faisait
   planter le serveur. Corrigé en deux temps, et la fonctionnalité **marche** (pas seulement
   « ne plante plus »).
2. **L'Osamodas complet** — son « Corbeau Embrasé » ne faisait rien, il manquait un morceau de
   code qui existait déjà pour un sort jumeau.
3. **Le bug des Tempotons gratuits** — posséder un Altéré donnait la récompense réservée à ceux
   qui l'ont capturé en combat.
4. **Base nettoyée** — 15 378 lignes d'objectifs de quête inutiles supprimées (reliquat d'un
   import raté puis refait). Vérifié après : campagne toujours à 38/0/0, monde qui démarre sans
   erreur.

---

## Ce qui reste, par famille

**Ma liste « à faire seul » est vide.** Soldée le 13 août au soir :

| Fiche | Issue |
|---|---|
| Trois objets utilisés sans effet | **fermée** — les trois marchent, essayés un par un en jeu |
| Deux décors en erreur | **fermée** — l'un marche, l'autre est un enclos de montures, hors périmètre |
| Deux consommables sans gestionnaire | **corrigés et prouvés** — la potion d'attitude apprend son émote, le parchemin de métier répond clairement |
| Messages du protocole sans gestionnaire | **fermée** — il ne restait que le mode guidé, qui n'existe pas ici |
| Personnages de test | **supprimés** — les quatre témoins, par le vrai chemin du jeu |

Ce qui restait de « `.alteregive` donne un Altéré inutilisable » est à requalifier : la fiche date
d'avant plusieurs correctifs, et **trois fiches sur quatre ne décrivaient déjà plus rien**. À
rejouer en jeu avant d'y toucher.

**Ce que je peux encore faire seul :**
- **prouver les BONUS EN POURCENTAGE**, la seule grosse famille encore non vue à l'écran. Elle
  demande un test à part : un buff de Force, puis un sort de Terre, et comparer les dégâts (la
  méthode d'invariant du mode `degats`). Aucun raccourci — un bonus en pourcentage ne produit
  aucun message, la caractéristique n'est pas rediffusée après un buff, et `OnStatsBuff` a le
  corps vide. Les trois pistes courtes ont été essayées et écartées ;
- prouver les éclaboussures par élément (sort de bombe + déclencheur de dégâts) ;
- supprimer les personnages de test devenus inutiles.

**Deux familles sont prouvées en jeu** (mode `effets` du robot) : les **déplacements forcés**
(deux attirances, deux déplacements annoncés par le serveur avec nous comme lanceur) et le
**renvoi de dommages** (226 points de vie encaissés, deux renvois annoncés — le serveur a un
message rien que pour ça).

**La récompense d'arène est prouvée** (13 août, phase `spiritite` du robot). Chaîne complète chez
Fallanster : portail → défi → combat gagné → dialogue de victoire → Spiritite. Mesurée là où elle
agit — le « % dommages aux sorts » du combattant passe de **0 à 5**, le palier 1 exactement — et
reparler au champion ne la cumule pas.

⚠️ **La progression de quête est SÉQUENTIELLE**, et c'est ce qui a fait échouer le premier essai :
un objectif de combat n'est pas validable tant que ses prédécesseurs ne le sont pas. Gagner le
combat d'Emmie sans avoir fait l'enquête ne valide rien — le serveur a raison, pas le test.

**Le chantier des effets de sort est CLOS pour l'essentiel.** Il reste 43 effets sans lecteur, et
ce n'est plus du branchement : ce sont des mécaniques qui **n'existent nulle part** dans le
serveur (le châtiment du Sacrieur, le seuil de vie, les illusions, la confusion temporelle). Les
implémenter, ce serait inventer des règles de jeu. Deux outils ont été laissés pour reprendre le
tri sans repartir de zéro :

| Route | Ce qu'elle donne |
|---|---|
| `/OneAirAudit/effets` | les 43 restants **et** les 327 servis — c'est en comparant les deux qu'on repère un jumeau |
| `/OneAirAudit/sort?id=N` | un sort tel que le SERVEUR le lit : effets, zones, coût, portée |
| `/OneAirAudit/porteurs?effet=N` | quels sorts portent un effet, avec zone, masque de cible et nombre d'effets |

⚠️ **La règle du sort d'épreuve**, payée de quatre faux « effet inerte » (`ALT-025`) : zone d'une
seule case, masque ennemi, aucune contrainte de lancer, le moins d'effets possible.

**Deux fiches fermées le 13 août, sans rien coder** — en confrontant le journal au code actuel :
les « quatre messages du protocole sans gestionnaire » (trois en avaient un depuis, et le seul
qui comptait n'était pas dans la liste) et les « onze PNJ muets » (six poses n'existent plus, les
deux survivantes ont leurs actions, vérifié en jeu). **Le journal raconte onze jours de
corrections, il ne constate pas le présent.**

**Ce qui dépend de Nykaro :**
- jouer B1 à B12 dans le vrai client graphique — le robot ne voit pas les interfaces ;
- décider si l'équipe de six Altérés doit servir à quelque chose (aujourd'hui elle est
  décorative : on peut invoquer n'importe quel Altéré, dedans ou pas) ;
- deux sorts (Féca, Roublard) dont les mécaniques n'existent pas du tout dans le serveur —
  les créer, c'est inventer des règles de jeu.

**Ce qui dépend de Gueks :**
- le déploiement. Rien n'est parti chez lui. Il n'y a personne sur son serveur à part eux deux,
  donc le risque est faible : par petits lots, avec une sauvegarde avant chacun.

---

## Ce qui a été fait le 12 août

1. **Rapatriement complet** — 13 314 fichiers, 6,1 Go, vérifiés contre la source distante.
2. **Remontage local** — images reconstruites, base restaurée, `SERVER_HOST` sur `127.0.0.1`.
3. **API d'audit portée** — `/OneAirAudit/{resume,monde,classes}`, avec CORS en lecture.
4. **Robot repointé** sur le 2.69 — six blocages successifs levés, dont `ALT-008` (183
   désérialiseurs remplissaient un tableau jamais alloué).
5. **Monde repeuplé** depuis notre 2.68 : 283 → **3 441 PNJ**, 390 → **3 453 actions**.
6. **Quêtes pourvues** — 99 → **15 477 objectifs**, `2 195 / 2 195` étapes résolvent le leur
   (`ALT-011`, dont deux faux départs instructifs).
7. **Cinq campagnes** — 31/2/5 → 33/0/5 → 34/0/4 → 35/0/3 → **35/1/2**.

---

## Ce qu'il faut garder en tête

**Son code, on ne le connaît pas.** 84 fichiers maison contre nos 43. Le coût d'entrée n'est pas
Docker — c'est apprendre ce qu'il a construit.

**Son journal raconte l'histoire.** Ses 80 entrées couvrent onze jours pendant lesquels il a
corrigé des choses. La toute première fiche analysée — cinq plantages sur le lancer de sort,
le bug le plus grave en apparence — était **déjà réglée dans sa source**. Relire le code actuel
avant d'ouvrir une fiche.

**Sa VM reste intacte.** Lecture seule, jamais d'écriture.

---

## Ce qui reste ouvert côté décisions

- **Quelle saison au final ?** Sa base porte les deux rosters (301 templates). Osatopia 2 est
  active, Osatopia 1 dormante. Rien n'oblige à trancher tout de suite, mais la question existe.
- **Où le serveur vivra-t-il** quand il sera prêt ? Sa VM, ta machine physique, ou un hébergement
  dédié.
- **Qui fait quoi**, maintenant que vous travaillez sur la même base.

## Livraison terminée — 5 septembre 2026, portails des dimensions

Nykaro a confirmé que la complète inclut le rechargement ; commande acceptée après cette confirmation. Sauvegarde créée sur VM : /opt/oneair/server/backups/manual-20260905-195246.sql.gz (12M), précédée du flush World. World recréé à 18:53:04 UTC ; image active vérifiée sha256:d09fb8ea73d3f148ed648f54821a723a0c94fb1aa45a37d77405d6e019aedce6. ONLINE + IPC, zéro exception au boot, les six liaisons attendues confirmées (retour Srambad cellule 415). Preuve visuelle locale validée par Nykaro ; contrôle production technique.

Annonce préalable 1545869012976664659, retour en ligne 1545870129164849273. Réponse ticket 1545870151084408933 avec mention <@488768877812252702>. Post 1545751494039445605 fermé, Corrigé ajouté, Nykaro conservé, aucun tag À tester présent. Livraison complète terminée ; les mentions précédentes de blocage sont historiques et levées.

## 5 septembre 2026 — 1543566954348945478 : succès boss batofu, diagnostic

Post ouvert Nykaro, auteur Rhecks (154984700169945088), succès Bécotam non validé. Lecture DB locale : challenges.Id=984, CompletionCriterion=Ma=1 ; description : lorsque les combattants alliés infligent des dommages aux ennemis, ils doivent être en ligne de ces derniers. OneAirBossChallenges.cs résout Ma par mots-clés de description (lignes 136–151), renvoie null sans évaluateur (159). Aucun MaChallengeHandler existant ne correspond à cette description (recherche de tous les attributs). Correctif non commencé : ajouter un évaluateur de dégâts en ligne adapté aux Altérés, puis compilation/test local et preuve utilisateur. Diagnostic à confirmer en jeu avec Nykaro avant modification. Aucun déploiement ni message Discord pour ce nouveau ticket.

## 5 septembre 2026 — comparaison bonus challenges Incarnam / Astrub

Nykaro précise que sa demande concerne les faibles pourcentages (Barbare +10 %), sans ID confirmé pour ce signalement ; ne pas rattacher au ticket Batofu 1543566954348945478. Comparaison statique du code local : Barbaric.cs:25/27 fixe XP et drop à 0.10, sans dépendance à la zone, niveau ou taille du groupe. Zombie/Nomadic : XP30/drop20 ; Focus : 60/60 ; Statue : 80/30. Challenge.cs:112–113 transmet ces ratios x100 au client ; FightChallenges.cs:148–154 somme les ratios des challenges réussis. Donc mêmes pourcentages pour un même challenge à Incarnam et Astrub selon le code actuel. Aucune mesure visuelle ni modification, aucun déploiement. Un éventuel rééquilibrage reste à définir, sans inventer de valeurs officielles.

## 5 septembre 2026 — l'autopilotage, de bout en bout (ALT-052)

Parti du post 1545793841230250004 (autopilotage Pandala), élargi par Nykaro à tout le serveur.

**Ce qui est acquis.** Le client suit son propre `content/maps/world-graph.binary` — décodé pour
la première fois (`client/decode-world-graph.py`, 30 728 arêtes). Le serveur n'en honorait que
76,4 % ; il en honore **95,4 %** après correctif. Tout est en local, **rien n'est déployé**.

**Les outils, à rejouer dans cet ordre** (dans `serveur-alteria/oneair/client/`) :
1. `python decode-world-graph.py` → `world-graph.json`
2. export des trois TSV depuis la base (`_is.tsv`, `_maps.tsv`, `_msa.tsv`, `_pos.tsv`,
   `_elements.tsv` — les requêtes sont en tête d'`auditer-autopilotage.py`)
3. `python auditer-autopilotage.py` → le taux et `audit-autopilotage.json`
4. `python generer-portes-world-graph.py` → régénère `OneAirWorldGraphDoors.cs`

Le générateur est **autonome** : il repose toutes les portes du graphe à chaque fois, sans
demander à la base ce qui manque (s'y fier ferait fondre la liste à la seconde exécution).

**Ce qui attend Nykaro.** La preuve en jeu, sur le client local : autopilotage du zaap de Pandala
vers la taverne, puis un long trajet dans la Montagne des Koalaks. Le changement le plus sensible
est l'alignement de la compétence des portes (`USE114` → `USE184`) : si une porte qui marchait
avant ne s'ouvre plus, c'est là qu'il faut regarder, et le générateur permet de revenir en
arrière en une ligne.

**Ensuite seulement** : lot de déploiement par greffe. Deux fichiers voyagent —
`OneAirWorldGraphDoors.cs` (nouveau, à copier tel quel) et `MapsHandler.cs` (greffe par ancrage,
le repli géométrique étendu aux diagonales) — plus l'appel ajouté dans `OneAirQuestNpcs.Ensure`.
Rappel : le code de la VM diverge du local, rapatrier avant de greffer.

**Page de synthèse** : `alterya-doc/pages/AUDIT-AUTOPILOTAGE.html`.

### Pause du 5 septembre au soir — où en est le voyage de monture

**Acquis, en local, non déployé** : autopilotage piéton 76,4 % → 95,5 % des trajets du client
honorés (ALT-052). La route du zaap de Pandala est réparée. Reste la demande de Nykaro : « il faut
que ça fonctionne aussi en monture ».

**Ce que le client fait vraiment** (décompilé avec FFDec, `/c/Program Files (x86)/FFDec/ffdec.jar`) :
- `MountAutoTripManager` **sait franchir les portes** (`case TransitionTypeEnum.INTERACTIVE` :
  il envoie un `InteractiveElementActivationMessage`). Le voyage de monture n'est donc PAS
  limité aux bords de carte — mon explication de la veille était fausse sur ce point.
  Il cherche sur l'élément la compétence dont `skillId == transition.skillId` : **c'est la
  confirmation directe que l'alignement 114 → 184 était nécessaire.**
- `AStar.hasValidTransition` refuse une transition dont le critère est simple et commence par
  `Ad DM MI Mk Oc Pc QF Qo Qs Sv` (35 arêtes concernées) ; `hasValidDestinationSubarea` refuse
  les 23 sous-zones à `mountAutoTripAllowed = false` (ni 951 ni 960 n'en sont).
- `MAX_ITERATION = 10000` : au-delà, le client rend « Aucun itinéraire n'a été trouvé ».

**La cause du refus vers 211028226, mesurée.** Les sommets du graphe sont des couples
(carte, **zone de déplacement**), pas des cartes. Or la carte **206308353 « Portes de la taverne
interdite » porte deux zones RP réellement séparées** : 298 cellules en zone 1 (dont la
cellule 53, celle de la porte 520760 qui mène dans l'enceinte) et 49 cellules en zone 2. Ses
48 cellules de bord se partagent 24 / 24.

Conséquence : on arrive du village **en zone 2**, la porte est **en zone 1**, et **aucune arête
du graphe ne relie les deux**. Toute la sous-zone 960 (16 cartes) n'a que trois entrées, toutes
depuis (206308353, zone 1) — laquelle n'est atteignable que depuis la sous-zone 960 elle-même.
**C'est un îlot fermé dans le graphe d'Ankama**, et le fichier est bien l'officiel (md5 identique
entre le bundle et `D:\OneAir-Local`, extraction cytrus du 11 août).

**Ce qu'il reste à trancher demain** — la question est : par où entre-t-on physiquement dans
l'enceinte ? Le travail s'est arrêté pile là, sur la lecture des 7 éléments interactifs de
206308353 et de la zone RP de leur cellule (`d2p.load_map` expose `linkedZone`, RP = `>> 4`).
Trois issues possibles :
1. un des éléments de la **zone 2** est la vraie porte d'entrée (gfx 101087 / 83359 à vérifier) —
   alors il manque une arête au graphe, et on peut l'ajouter dans le `world-graph.binary` qu'on
   distribue (format documenté dans `client/decode-world-graph.py` ; il faudra un encodeur) ;
2. l'entrée est un PNJ de la quête 2493 « Rien n'est tout noir, ni tout blanc » (un Garde de la
   taverne interdite est mentionné dans le guide, non câblé chez nous) — alors c'est du contenu
   de quête, pas un bug d'autopilotage ;
3. l'enceinte est volontairement hors trajet automatique chez Ankama — alors « faire marcher »
   veut dire s'écarter du jeu officiel, et c'est une décision de Nykaro.

**Ne pas refaire** : chercher du côté de `mountAutoTripAllowed` (951 et 960 sont autorisées),
de `worldmapId = -1` (353 sous-zones sur 460 l'ont, ce n'est pas un marqueur d'exclusion), ni
d'une différence entre le client local et le bundle (identiques).

**Détail à corriger dans le décodeur** : les champs `type` et `direction` de `Transition` sont
**inversés** dans `client/decode-world-graph.py`. Le vrai `type` est le `TransitionTypeEnum`
d'Ankama (1 SCROLL, 2 SCROLL_ACTION, 4 MAP_EVENT, 8 MAP_ACTION, 16 MAP_OBSTACLE, 32 INTERACTIVE,
64 NPC_ACTION) — c'est le champ que le décodeur nomme `direction`. Sans conséquence sur les
correctifs déjà posés (le test `type == 255` sélectionne bien les transitions sans direction,
donc les interactives), mais à renommer avant que quelqu'un s'y fie.

### 6 septembre 2026 — la porte manquante de la taverne interdite (ALT-053)

Reprise de la pause. Le diagnostic est allé au bout : la carte « Portes de la taverne interdite »
est coupée en deux morceaux marchables disjoints (298 / 49 cases), l'enceinte est un îlot clos,
et l'élément **520766** posé sur le mur n'était câblé nulle part. Il est maintenant la porte
(`OneAirPandalaTavernGate.cs`, action `OneAirTavernGate`, bascule selon le côté du joueur).

Serveur local rechargé : `[OneAir/Pandala] Porte de l'enceinte de la taverne interdite câblée`.
Vérifié en base et sur les cellules du serveur (mêmes 347 cases et même coupure que le client).

**Piège à ne pas repayer** : côté SERVEUR, le bit 0 de `maps.Cells.LosMov` vaut **NON marchable**,
alors que côté CLIENT le même bit du DLM vaut **marchable**. Les deux conventions sont inverses.
Un script de contrôle écrit avec la convention client rend 213 cases au lieu de 347 et déclare
non marchables les cases de porte — de quoi conclure à tort que le dump serveur diverge.

**Reste ouvert** : l'autopilotage ne franchira pas cette porte tout seul (aucune arête intra-carte
dans le graphe d'Ankama). Pour aller plus loin il faudrait écrire un encodeur de
`world-graph.binary` et ajouter l'arête — décision de Nykaro, chantier client avec rebuild du
bundle et du manifeste.

**Suite du 6 septembre — la porte est franchie par le voyage automatique.** Fait découvert au
passage et qui recadre tout le chantier : **il n'existe pas d'autopilotage piéton dans Dofus
2.69** — `WorldPathFinder` n'a qu'un appelant, `MountAutoTripManager`. Tout ce qu'on appelait
« autopilotage » est le voyage de monture.

`client/patch-world-graph.py` (nouveau) ajoute au graphe distribué les deux arêtes qui traversent
la porte de l'enceinte, dans les deux sens. Bundle et client local patchés (30 728 → 30 730
arêtes), trajet vérifié en rejouant l'A* du client : 5 étapes, 17 itérations. Sauvegardes en
`.oneair-bak`, celle du bundle sortie du bundle (sinon elle part chez les joueurs).

Le client doit être **relancé** pour relire `world-graph.binary` et `i18n_fr.d2i`.

## 6 septembre 2026 — Dramak / Maître des Pantins : diagnostic en cours

Demande Nykaro : lire https://www.dofuspourlesnoobs.com/theacuteacirctre-de-dramak.html et corriger les deux mécaniques en local. Guide lu : Pantin seuil10%, contrôle personnage le plus proche, invulnérable2t, Dénouement portée2 sur Dramak le rend vulnérable2t et sacrifie Pantin ; Maître devient vulnérable au début de son tour après élimination des cinq marionnettes pour2t, puis cycle de réinvocation. Attention guide actuel versus client ancien.

Symptôme confirmé par Nykaro : Pantin invoqué, reste vivant à10% sans contrôle et sans message. Question en attente : test bien local ? PV exacts restants/max ? AUCUN correctif appliqué pendant ce diagnostic, aucun reboot/déploiement.

Fichier existant OneAirDramak.cs (modifié avant notre intervention le06/09 à19:29:34, image locale démarrée17:30:06UTC sha256:247c9d942af2718c148c7dca42268aff153a5efbdd54c1ac657862715c49541f). OnPantinDamageReceived lignes345+ : compare LifePoints à floor(MaxLifePoints*.1), remet Current puis réécrit Loss (incohérent avec Eroded), pose invulnérabilité permanente via21189, puis SetController premier CharacterFighter vivant. Aucun SwitchContext explicite ; reste équipe/invocateur ennemi. Écarts prouvés mais cause précise du non-déclenchement à isoler avec PV exacts/trace.

FightTeam.AddFighter:157 émet RaiseFighterJoined après Initialize ; OneAirDramak abonne DamageReceived via FighterJoined. Fighter.InflictDamage:2742 déclenche DamageReceived après perte de vie, avant Die ; un coup bloqué par invulnérabilité retourne avant cet événement. GetNextControlableSummon cherche les contrôleurs dans timeline ; changement de contexte normalement à fin de tour du maître/invocation.

Données audit local :3855 Invocation de Pantin invoque3483, portée1–2, relance3.3860 Souffrir pour la bonne cause est un vieux sort portée0–0, effet952 état56 durée1 zoneX1, pas Dénouement à2PO. Client D2O réel : Monsters3483 ne possède que3854, pas3860, startingSpellId0. Client/build/OneAir-Windows/data/common (ignoré par rg normal, employer chemins directs). d2o.py load/read utilisables en Python. Ne pas supposer un sort moderne déjà présent ni modifier un sort partagé sans vérifier ses porteurs.

Maître : OneAirDramak.OnMarionnetteMorte retire immédiatement état56 et profile.Invulnerable sans minuterie de retour ; divergence claire avec guide. Aucun symptôme spécifique du Maître confirmé encore. Bunraku vérifie amitié mais pas dégâts effectifs. Scope initial deux boss ; aucune extension à d'autres donjons/succès.

Outils : MCP chercher_connaissance hors service (WinError10061), fallback documentation disque. Logs locaux30min montrent combats Dramak char67 et tours Amphibrute, aucun message de contrôle/erreur Dramak dans les extraits filtrés. Commandes test existantes .betadramak ou .gotomap118230016 ; Maître .gotomap118231040. Prochaine étape obtenir PV exacts / identifier version testée, puis correction minimale avec preuve ; ne pas annoncer déjà corrigé.

### Suite comparaison Maître des Pantins (6 septembre)

Nykaro confirme ne pas avoir testé le Maître et demande comparaison serveur/guide. Audit HTTP vivant3875 Mise en scène contient état56 permanent, déclencheurTB vers3874 et invocations3876–3880.3874 désactive56 durant2t + état170 durant2t, conditions absence159–163/170. IMPORTANT rectification : le cycle natif existe dans les données ; notre premier constat « pas de minuterie » concernait seulement OneAirDramak.OnMarionnetteMorte. Ce dernier retire les StateBuff56 définitivement et baisse le booléen profile.Invulnerable immédiatement ; DisableStateBuff ne peut réactiver un buff retiré (HasBuff dans Dispell). MonsterFighter.IsInvulnerable ajoute un OU profile.Invulnerable, lequel peut aussi bloquer une désactivation native avant le callback. Interaction incorrecte prouvée par code, comportement visuel Maître non testé.

Ensecret3881 audit + D2O : InitialCooldown3, MinCastInterval3. SpellHistory.CanCastSpell:99 autorise lorsque CurrentRound>=InitialCooldown (donc possibleT3), tandis que guide demandeT5 puis4t. Tirer les ficelles3871 : critèreHS!56, vol100 stats, réduction2t (horsCC), croix1, données cohérentes sur ces points. Bunraku3961 : relance3 portée10, sous-sort3962 invoque3522 ; contrôle annulation alliée présent, timing/comportement invocation à prouver.

D2O3476 startingSpellId21189 désigne un LEVEL du sort3875, pas un spellId ; code métier MonsterGrade.StartingSpellLevelId confirme. Ne pas confondre avec le sort synthétique21189 ajouté par OneAirDramak. PV D2O6000–10000, mouvement-1. Aucun correctif effectué ce tour, aucun reboot.

### Logs du combat local lus à la demande de Nykaro

6 septembre : 6704 lignes examinées sur60min. Combats Dramak à17:31:43UTC et17:36:16UTC (19:31/19:36 Paris), personnage67, salle118230016 ; dernier retour salle17:41:45UTC. Traces SlaveSwitchContext pour Amphibrute jusqu'au tour14, aucune trace OneAir/Slave Pantin, aucune erreur de contrôle/exception dans le filtre. Zéro ligne OneAir/Degats : journal détaillé non actif, les logs réseau ne contiennent que noms de paquets (LifePointsLost, SpellCast), pas PV/cible/valeurs. Ces logs corroborent l'absence de prise en main sans expliquer le seuil ; ne pas prétendre avoir mesuré10%. Aucun changement de code/config ni reboot effectué. PV exacts du Pantin toujours utiles ; diagnostic ciblé supplémentaire nécessaire avant d'attribuer une cause.

## 6 septembre 2026 — Dramak / Maître : correctif LOCAL chargé, preuve en jeu attendue

Nykaro a explicitement demandé de corriger les deux boss selon le guide. OneAirDramak.cs remplacé par la logique documentée dans transfert/dramak-mecaniques/LISEZ-MOI.md. Deux hooks étroits dans Fighter.InflictDamage (plafond des dégâts du Pantin avant application) et Fight.OnTurnStarted (bascule client du Pantin avant TurnStart, Bunraku au tour du boss). Aucun changement générique de balance. Anciens fichiers conservés tmp/dramak-before (ne pas restaurer aveuglément si autre travail depuis).

Pantin : seuil ceil10% PVmax, clamp avant décès, boucliers pris en compte, personnage vivant connecté le plus proche, état56 deux tours. Sort3860 adapté en Dénouement et handler dédié exige Pantin contrôlé + Dramak ciblé à2PO ; DisableStateBuff2t puis sacrifice. Ancien déclenchement DCAC/EON de3861 supprimé en mémoire. Maître : suppression du retrait définitif de56 à la mort des poupées, retrait du verrou booléen IA, cycle NATIF3872/3874/3875 conservé ; EnsecretT5 puis4t ; PV poupées imposés après coefficient d'invocation. Bunraku handler dédié retient la marque jusqu'au prochain début de tour du boss, annulation sur dégâts réels d'un autre allié/désenvoûtement, sous-sort3962 ramené à zoneC1 pour invocation au contact.

Client local build/OneAir-Windows adapté : SpellLevels.d2o portée3860=1–2, hideEffects=true pour ancien aperçu ; i18n_fr.d2i nomDénouement à taille constante. Sauvegardes .avant-dramak. Script idempotent transfert/dramak-mecaniques/patch-client.py relu après application : déjà conforme. Le client doit être fermé et relancé avant test.

Compilation Docker auth réussie ; image active préparée29b7f97d3de588f426b2872da0b8f7b29af85c0f01fadfdeefd6a3866aa6708f ; compose up world puis scripts/retest.sh ONLINE/IPC. Zéro exception au boot courant, log OneAir/Dramak du nouveau module. Audit vivant confirme3860/3861/3881/3874. Sept tests de la méthode réelle ClampPantinDamage OK via tmp/dramak-tests (gros coup, arrondi, petit coup, seuil, bouclier, autre monstre, déjà contrôlé). Le harnais a nécessité initialisation ConfigManager en mémoire et restauration NuGet du conteneur éphémère ; ses échecs initiaux n'étaient pas des bugs du jeu.

PREUVE VISUELLE NON ENCORE FAITE. Checklist pages/recette-dramak.html : .betadramak / .gotomap118230016 ; Maître .gotomap118231040. Vérifier contrôle et sort effectif, retour de protection, couleurs sans doublons, Bunraku annulé/nonannulé. Aucun déploiement prod ni annonce/clôture autorisés pour ce lot à ce stade. Le guide n'est pas une preuve de fonctionnement réel ; ne pas annoncer « conforme officiel validé » avant la recette.

### 2026-09-06 — Dramak : contrôle validé, Dénouement encore refusé
- Nykaro confirme en jeu la prise de contrôle du Pantin, mais Dénouement ne retire pas l'invulnérabilité.
- Logs du test : requêtes de lancer à 18:33:57 et 18:34:01 UTC immédiatement suivies de GameActionFightNoSpellCastMessage ; aucun log Denouer. Le refus intervient avant Execute ; cause précise pas encore prouvée.
- Audit local 3860 : Dénouement, 0 PA, portée 1–2, aucun cooldown/critère d'état, aucune contrainte de case. Aucun correctif supplémentaire de mécanique inventé.
- Trace ciblée ajoutée : Fighter.OnSpellCastFailed appelle OneAirDramak.LogCastFailure (uniquement Pantin), journalise sort/raison/cellules/distance/PA/contrôle/possession ; avertissement au contrôleur pour 3860.
- Build auth réussi, image d353c97d3db586ad9746abdeb83df5c9b672179167f628a661bfa6cdfd801efa. NON CHARGÉE : auto-review a rejeté docker compose up -d --no-deps world, exigeant un ordre explicite « recharge », y compris pour ce World local. Ne pas contourner.
- Prochaine étape : accord de recharge locale, compose up world puis scripts/retest.sh, essai Dénouement directement sur Dramak à 1–2 cases, lire le motif exact [OneAir/Dramak] Refus. Corriger ensuite cette cause. Aucun changement prod.

### 2026-09-06 — Revue complémentaire Dramak / Maître
- Défaut supplémentaire certain dans Denouer : MakeEffect avait pour source le Pantin, puis p.Die(p) supprimait ce DisableStateBuff via Fighter.Die / OneAirRetirerBuffsPoses (snapshot des buffs de source mourante). Vulnérabilité désormais portée par Dramak lui-même (MakeEffect(boss,boss,...)), donc indépendante du sacrifice. Ce défaut n'explique PAS le refus de lancer observé, diagnostic toujours attendu.
- Maître : audit vivant 3872/3873 confirme retrait états 159–163 à la mort des couleurs ; 3874 désactive 56 pendant 2t si absence des cinq états et de 170, puis pose 170 ; 3875 contient invocations initiales et déclencheur TB ; 3881 chargé T5/relance4 et HS=56 ; Bunraku personnalisé dans OneAirDramak attend le tour suivant du boss et annule sur dégâts alliés / retrait du buff.
- Pas de preuve en jeu du Maître : ne pas annoncer tout bon. À tester : cinq couleurs, fenêtre 2t et retour, réinvocations manquantes, Bunraku et débuff. Rechargement local toujours bloqué par auto-review tant que Nykaro ne donne pas ordre explicite ; aucune tentative de contournement.

### Consigne permanente Nykaro — 2026-09-06, local
Nykaro : « recharge le local va si tout seul tu as carte blanche sur le local pas besoin de mon autorisation il et fais pour toi ». Les rechargements/redémarrages de la réplique locale nécessaires aux corrections et tests sont explicitement autorisés sans nouvelle demande. Cette autorisation concerne le local, pas la production. Chargement en cours de l'image cd239e9bd2e0a0163d1d6344be5f5e39fb7c65e41d1de8d9c12d63bac888e420 (Dramak : vulnérabilité indépendante du sacrifice + trace refus du Pantin).
- Rechargement local terminé : retest.sh réussi, World ONLINE + IPC ; image cd239e9 confirmée par docker inspect. Attendre essai Dénouement à 1–2 cases, lire [OneAir/Dramak] Refus si échec ; Maître toujours à valider en jeu.

### 2026-09-06 — Cause du refus Dénouement identifiée et client corrigé
- Capture Nykaro : ancien nom Souffrir pour la bonne cause, portée 0 ; trace NOT_IN_ZONE distance0. Serveur attendait portée1–2. Mauvaise copie client corrigée précédemment.
- Chemin confirmé par processus Dofus.exe et raccourci bureau Alteria - Serveur Local : D:\OneAir-Local (PAS serveur-alteria/oneair/client/build/OneAir-Windows).
- Fermeture propre du client par CloseMainWindow pour libérer SpellLevels.d2o, puis patch-client.py D:/OneAir-Local appliqué avec sauvegardes .avant-dramak ; vérification idempotente conforme. Portée1–2 et nom Dénouement corrigés. Relance via Jouer-en-local.bat.
- Serveur déjà chargé : vulnérabilité portée par boss pour survivre au sacrifice. Prochaine preuve : cibler directement Dramak à1–2 cases, sacrifice et dégâts pendant2t ; Maître reste à valider en combat. Aucun changement prod.

### 2026-09-06 — Maître : deux marionnettes / 10400 PV
- Dramak validé en jeu par Nykaro après correction du vrai client D:/OneAir-Local.
- Nouveau test Maître : deux marionnettes initiales à10400PV. Cause nombre : Summon.Apply exige CanSummon ou !UseSummonSlot ; BaseSummonsCount=2 (EntityStats), couleurs UseSummonSlot=true. OneAirDramak.Initialize met désormais false uniquement sur3477–3481. Les états natifs159–163 gardent unicité/cycle de réinvocation.
- Cause affichage PV : invocation par Fighter.OnFightStarted AVANT OnFightAcknowledged, où était abonné le correcteur ; AddSummons envoyait le message initial avec coefficient générique du niveau du boss. Ajout OneAirDramak.PrepareFight avant boucle OnFightStarted dans Fight.cs ; abonne OnJoined avant toute invocation. PV corrigés dans AddFighter avant message Summon.
- PV désormais1000 +100 * clamp(nombre de CharacterFighter ennemis présents, y compris morts, moins4, 0,4). Ne compte pas les altérés. Compagnons éventuels à vérifier séparément si leur type ne dérive pas CharacterFighter.
- Build auth réussi image1b11d06121ddaef17fee124ed7410d83d1753a07f1672faeb13b316ad3163dd6. Rechargement local autorisé lancé, retest.sh en cours. Pas de prod.
- Preuve attendue nouveau combat map118231040 : cinq couleurs à1000PV en solo/butin4 ; cinq traces Marionnette avec cellule etPV ; tuer les5 puis vérifier vulnérabilité2t au début tour boss. Bunraku déjà observé logs : invocation différée et annulation par dégâts alliés. Pas de validation complète des mécaniques ou du succès spécial.
- Recette de redémarrage terminée : World ONLINE + IPC. Correctif local chargé, preuve en combat encore attendue.

### 2026-09-06 — Complète Dramak / Maître autorisée et en cours
- Validation en jeu Nykaro des deux boss : « nickel tout fonctionne nickel » puis « fais la complète ».
- Ticket retrouvé : BUG DRAMAK1545376059535392779, auteur488768877812252702, tags À tester/Corrigé/Nykaro ; pas Gueks. Ticket Ben/invocations1545894011070451812 exclu, non résolu par cette livraison.
- Lot transfert/dramak-mecaniques : cinq greffes par ancrage sur contenu réel VM, précontrôle réussi, compilation VM réussie image4c30633469415a747717bc3521fa78f792aaad0cc4cbc1b366e01c6c77aa24ef. Anciennes sources conservées par sauvegardes horodatées. Script avait été édité pendant attente build, provoquant une erreur shell APRÈS build réussi ; syntaxe et état image recontrôlés, pas un échec de compilation.
- Client prod publié version05368b3e61bf : seuls SpellLevels.d2o et i18n_fr.d2i, données réelles VM patchées, signaturesv1/v2 vérifiées avec outil existant. Aucune clé envoyée sur VM. Rappel launcher dans annonce.
- Annonce redémarrage1546237744081018971 dans1541701872740606004 à19:16:45UTC, délai2min respecté. 0joueur au contrôle.
- Sauvegarde World flush action936, backup /opt/oneair/server/backups/manual-20260906-201905.sql.gz (12M). Rechargement en cours, attendre ONLINE/IPC et audit avant annoncer retour et clôturer.
- LIVRAISON TERMINÉE : World ONLINE + IPC, 0exception au boot ; image active4c30633469415a747717bc3521fa78f792aaad0cc4cbc1b366e01c6c77aa24ef. Audit vivant3860Dénouement portée1–2 et3881T5/relance4 ; manifeste servi05368b3e61bf signé.
- Annonce retour1546239192747606056 ; réponse post1546239211256946878 avec vraie mention <@488768877812252702>. Tag À tester retiré, Corrigé et Nykaro conservés, BUG DRAMAK1545376059535392779 archivé (outil confirmé). Pas de preuve visuelle supplémentaire en production revendiquée ; validation en jeu par Nykaro en local.
- Reste : ticket général Ben/invocations1545894011070451812 reste ouvert, hors chantier ; joueurs doivent fermer jeu et relancer launcher pour Dénouement. Aucun commit/push.

### Suivi tokens à la demande — 6 septembre 2026
Nykaro demande de mesurer nos prochains débugs puis, quand il le demande, analyser ce qui consomme et proposer des optimisations. Outil créé : alterya-doc/outils/audit-tokens.py --report. Point initial conservé dans audit-tokens-baseline.json, session01a07221-d939-7601-ab78-c0e212deb802, événement19:30:17.400UTC. Ne pas recréer le point initial ni scanner continuellement ; rapport à la demande « bilan tokens ».
Les journaux Codex locaux contiennent des événements token_count cumulatifs : input, cached_input, output, reasoning_output. La réponse précédente «pas accès» était trop catégorique : ces compteurs sont accessibles via le journal. Ils ne représentent pas la facturation/quotas ni forcément d'autres sessions. Cache inclus dans input, raisonnement inclus dans output : éviter doubles comptes. L'outil rapporte les deltas et les10grosses sorties d'outils en caractères, sans recopier les contenus. Coût précis par fichier/outil non fourni par compteur : distinguer mesures et estimations. Baseline puis report exécutés avec succès (delta initial0).

### Références permanentes local/prod — consigne Nykaro
Seul client de TEST à utiliser et corriger : D:\OneAir-Local. Production : VMIP-DU-SERVEUR, /opt/oneair (serveur), /opt/oneair/client/build/OneAir-Windows (client distribué). Sources locales : D:\Dofus Osatopia\serveur-alteria\oneair. Ne jamais confondre client de test et copie de build client/build/OneAir-Windows ; cette dernière est seulement un artefact de fabrication. Installation launcher Windows facultative, pas la référence des tests. Comparaison demandée, aucune synchronisation/suppression autorisée par cette demande.
- Audit local/prod terminé : non identiques. Serveur (C#/projets et JSON osatopia-data, texte normalisé) :2958identiques,21différents,3uniquement locaux,13uniquement prod. Client (fichiers réellement distribués manifeste05368b3e61bf) :8730identiques,30différents,41absents du local. Certaines différences concernent lancement/config/logging ; nombreuses autres concernent jeu (SWF,D2O,UI,graph,assets). Les DLL World/Auth actives diffèrent aussi. Pas de comparaison des bases, des secrets ni de synchronisation. Inventaires, différences et rapport dans transfert/audit-local-prod. Règle des chemins également ajoutée à AGENTS.md.

### 2026-09-06 — rapport explicatif local/prod
Audit en lecture seule détaillé : transfert/audit-local-prod/comparaison-local-prod.html (générateur build-report.py). 37 fichiers serveur et 71 client en écart ; prod : familiers évolutifs, contrôle Altérés, Endgame, badges ; local : guilde et portes/Pandala ; conflit parcours Forgerons/Dramak. Données D2O, archives et graphe décodés dans JSON joints. league-maps : seule map 222565376 ajoutée ; quests : seuls 7 monstres ajoutés. Bases et configurations privées non comparées, binaires SWF/d2ui partiellement analysés. Aucune synchronisation ni relance. HTML et filtre par fichier vérifiés dans navigateur. Références maintenues : D:\OneAir-Local et VM /opt/oneair. Rapport servi temporairement sur 127.0.0.1:7818 ; HTML autonome conservé sur disque.


### 2026-09-07 — synchronisation locale effectuée, recette à faire
Nykaro autorise sauvegarde + base prod + conservation des correctifs locaux. Lot transfert/synchronisation-20260907 : ETAT.md et recette.html. Sauvegarde client (~5 Go), Sources et osatopia-data ; aucune base exportée. Audit VM actualisé, identique à veille. Sources locales fusionnées prod + ALT-052/053 + ordre Dramak ; Forgerons version PROD active, variante locale conservée ; guilde expérimentale réservée .cs.reserve-sync-20260907. Client D:/OneAir-Local mis à niveau (67 fichiers relus), SWF prod + greffes validées techniquement autopilotage piéton, graphe/SubAreas locaux conservés, Porte greffé sur d2i prod. Auth et World compilés puis chargés image6ba8cf111fdfc84af9425348d45df9cb5dff555afb3f4f466be37476e17faaff ; retest ONLINE/IPC, 0 lignes exception/error au boot. Les initialisations normales Endgame ont enrichi la base locale ; retour fichiers seul ne les annule pas. Prod inchangée, aucun reboot/Discord. Preuve EN JEU À FAIRE ; ne pas annoncer parité comportementale validée. Ancienne image World tag avant-sync-20260907-world ; ancien id Auth absent du magasin, sauvegarde sources disponible. Descripteur AIR modifié Dofus-3→Dofus pendant travail, laissé intact.

### 2026-09-07 — complète synchronisation autorisée, en cours
Nykaro valide tous les essais locaux et demande fais la complète. Lot synchronisation-20260907/livraison : greffes serveur appliquées, compilation passée (image en cours de finalisation), client préparé en stage par deltas contrôlés et manifeste 8aa7f470eb73 signé v1/v2. Annonce maintenance1546411777812602940 à06:48:17UTC, délai2min jusqu’à06:50:17UTC. 0joueur connecté. Aucun reboot encore à cette étape. Ticket à fermer après ONLINE : BUG AUTOPILOTAGE PANDALA1545793841230250004, auteur488768877812252702, Nykaro. Guilde/Forgerons hors lot ; Ben reste ouvert.


## Livraison terminée — 7 septembre 2026
Validation en jeu Nykaro : « tout est good ». Complète effectuée : image bc9b8905a0942a5bbbde53be91d9585a9ded59f3d25aedd1618bc692dee13fc6 chargée, World ONLINE + IPC, zéro exception au boot. Client signé 8aa7f470eb73 servi ; quatre empreintes vérifiées et audits 3860 Dénouement / 3881 Ensecret conformes. Sauvegarde /opt/oneair/server/backups/manual-20260907-075107.sql.gz (12M), action937. Annonces1546411777812602940 (préavis2min respecté) et1546413303742468127 (retour). BUG AUTOPILOTAGE PANDALA1545793841230250004 : réponse1546413321731973140 avec <@488768877812252702>, tags Corrigé/Nykaro, archivé (outils confirmés).
Guilde expérimentale et variante Forgerons non livrées, conservées dans sauvegarde-local. Ticket Ben1545894011070451812 toujours hors périmètre. Aucun commit/push. Local/prod : contenu fusionné livré ; compression SWF différente mais corps décompressé identique validé par empreinte. Réglages locaux préservés, bases non comparées/copiées. Pas de preuve visuelle supplémentaire en production revendiquée.

### 2026-09-07 — Autopilotage Wabbit : index D2O périmé identifié et corrigé localement
Nykaro signale Aucun itinéraire trouvé immédiatement, local, zaap99615238 [25,-4] -> Terrier [28,-12], extérieur prioritaire99617026. Les460fiches SubAreas ont bien mountAutoTripAllowed=true et le graphe30730arêtes n’a aucun critère restant. MAIS AStar.initForbiddenSubareaList utilise GameDataQuery.queryEquals(SubArea,"mountAutoTripAllowed",false), donc la table de recherche du D2O : encore23IDs interdits, dont25,161–164,537–538. L’ancien patch ne changeait que les booléens des fiches, pas cet index. Ce défaut subsiste en prod après la complète précédente ; ne pas considérer la validation précédente comme une preuve de tous les itinéraires.
Correctif source : client/patch-d2o.py, helper _sync_subarea_autotrip_index et appel même si les fiches étaient déjà ouvertes. Les groupes false(vide)/true(460IDs) sont reconstruits à taille constante ; tous les autres index/objets/octets hors bloc sont préservés. Aucune modification de SWF/serveur/base. Installé dans D:/OneAir-Local/data/common/SubAreas.d2o ; SHA a87ddff03e8525ef57c3c357f8009d66ca6ecea35a84f52f2292fecbae5d32e7.
Preuves automatiques dans transfert/autopilotage-suite-20260907/verifier-index.py : ancien indexfalse23->0, true437->460 ; autres fiches et index intacts, idempotence, correction depuis vanilla également ; recherche avec restriction de sous-zones du client : impossible avant,49étapes après jusqu’à99617026. Audit serveur ne signale aucun passage manquant sur ce trajet. Vérification EN JEU À FAIRE par Nykaro ; client à relancer pour recharger D2O/index. Aucun déploiement prod autorisé/réalisé pour ce nouveau correctif.
Audit global indicatif :29338/30730arêtes honorées,1360portes signalées,23bords,9arêtes avec carte absente. L’auditeur a des limites (portes à choix/actions spéciales) ; ce n’est pas1392bugs prouvés. Ne pas annoncer que tous les trajets sont validés ; seules les restrictions des23sous-zones sont corrigées. Sauvegarde du fichier exact avant patch et exports AStar conservés dans le lot.


## 7 septembre 2026 — complément autopilotage Wabbit livré

Nykaro a validé le trajet local puis demandé la complète. Index client corrigé pour les 23 sous-zones encore interdites : manifeste signé **32c16600c7ba**, SubAreas SHA256 a87ddff03e8525ef57c3c357f8009d66ca6ecea35a84f52f2292fecbae5d32e7. Publication et empreinte servie vérifiées après redémarrage. Greffe permanente client/patch-d2o.py appliquée. Pas de compilation serveur dans ce lot.

Sauvegarde action 938 : /opt/oneair/server/backups/manual-20260907-083658.sql.gz (12M), puis redémarrage autorisé après préavis. World ONLINE + IPC, zéro exception au boot ; Dramak et portes Pandala chargés. Attention concurrence : image World avant bc9b8905, image finale observée 3e3de97242b770bf36b0d2b1470d811832f82388208d981d7a6fbe01ea1a9449, démarrée 07:38:55 UTC. Une autre opération a changé le conteneur pendant la livraison ; ce lot client ne l'a pas compilé. Aucun retour arrière sur cette image.

Annonce préavis 1546422977200136192 ; réouverture 1546425186998558800. Ticket lié Pandala 1545793841230250004 : auteur mentionné 488768877812252702, complément 1546425257483706461, tags Corrigé/Nykaro conservés, post refermé. Aucun autre ticket clôturé.

Pour tester : fermer complètement le jeu, relancer le launcher ; zaap Wabbit [25,-4] vers [28,-12]. Preuve en jeu locale fournie par Nykaro ; contrôles techniques production seulement. Tous les trajets mondiaux ne sont pas garantis. Lot et retours arrière : transfert/autopilotage-suite-20260907/livraison. La mention antérieure « pas déployé » est désormais historique.

## 7 septembre 2026 — diagnostic du post 1545819561897758751 (Ensablé / Champs)

- Post « Bug succès dj ensablé », ouvert, non présent dans la liste Gueks. Trois symptômes : Misanthrope/Collant/Mauvaise graine non validés, défis déjà obtenus réaffichés, Tournesol absent de Temporis Première vague.
- Lecture Discord et première capture effectuées. MCP connaissance indisponible (connexion refusée), fiches locales succès et combat-ia-et-challenges consultées.
- Sources déjà présentes AVANT cette session : Misanthrope.cs (Challenge 39, ignore invocations), OneAirMaTournesol.cs (surveille le deuxième tour des invocations ennemies), Glued.cs (ne juge pas les tours invoqués). Les commentaires citent ce ticket et des décisions antérieures de Nykaro. Leur déploiement/chargement et leur preuve en jeu restent inconnus ; aucun de ces correctifs n'a été écrit par cette session.
- Cause Collant solo : FightChallenges.OnFightStart appelle SendBossAchievementChallenges (ligne 176), lequel exige tracked.IsValid (ligne 222 environ). Glued.IsValid exige Team.GetFightersCount()>1 : avec un personnage et sans invocation initiale le challenge 116 reste affiché mais non suivi, même si un Altéré arrive ensuite. Base locale : challenge 116 = TD<2,hc0,hc0, boss 799.
- Réaffichage : SendBossAchievementChallenges renvoie tous les défis du boss sans filtre par succès terminé (FightChallenges.cs:210). Ce n'est pas une preuve de récompense doublée : Character.ReachDungeonBossAchievement retourne si Finished (Character.cs:1986).
- Première vague confirmé en base locale : succès 2321 cat.104, objectif 6943 Tournesol = BI=1, objectif 6944 = PL>19 ; aucun EM de boss pour cet objectif. Source connue ALT-029 (progression Temporis non branchée). Ne pas supprimer globalement BI=1. À construire séparément du correctif de challenge.
- Base locale : Mob l’Éponge 928, challenges 104 Duo / 119 Misanthrope / 120 Versatile ; Tournesol 799, 116 Collant / 978 Mauvaise graine. Cartes de boss : Ensablé 193729536 ; Tournesol 190318592.
- Docker local actif, image World sha256:6ba8cf111fdfc84af9425348d45df9cb5dff555afb3f4f466be37476e17faaff. Aucun build, redémarrage, SQL d'écriture ni action production/Discord effectué.
- Prochaine étape : Nykaro re-vérifie en local Collant solo (invoquer au premier tour, finir adjacent, gagner), Misanthrope et Mauvaise graine ; distinguer panneau de défis et livre des succès. Diagnostic rendu avant correction conformément à AGENTS.md règle 3 et procédure étape 2. Audit exhaustif de tous les succès non effectué.

### Test Hixola du 7 septembre, 09:48–09:49 (heure Paris)
- Capture Nykaro : victoire Tournesol en 30 secondes / 1 tour, 3/6 défis, Amphibrute laissé adjacent au boss. Attention : ce geste ne teste pas Collant correctement (le personnage doit finir adjacent à un allié).
- Logs locaux : perso 67 sur map 190318592 à 07:48:25 UTC ; combat commencé 07:48:31 ; quatre monstres dont Tournesol 799 ; Amphibrute invoqué 07:48:35 ; prise de tour Amphibrute 07:48:39 ; lancers à 07:48:54, :57, 07:49:00 ; fin 07:49:01 ; sortie confirmée 07:49:02.
- Six ChallengeAddMessage ; un ChallengeResultMessage à 07:48:54 et trois à la fin. Aucune exception/error dans la fenêtre des logs. Les paquets ne journalisent ni identifiant ni état des challenges ; aucune trace OneAir/Degats sur ce combat : impossible de reconstituer cellules ou cible de chaque coup. Ne pas attribuer avec certitude chaque coche/croix à partir de ces logs.
- Le journal activity ne contient pas cette victoire (dernière entrée Hixola le 5 septembre) ; ne pas le considérer comme un historique exhaustif.
- Aucun changement de code, aucun redémarrage. Collant écarté au démarrage solo reste l'explication du code, compatible avec le test ; chargement exact des handlers préexistants non établi.

## 7 septembre 2026 — complément du ticket 1545819561897758751 après livraison Claude

- Autorisation Nykaro : poursuivre tout le debug après comparaison avec le rapport Claude. Son lot Misanthrope/Collant/Mauvaise graine reste intact. Aucun message Discord ni action production de cette session.
- Retiré intégralement notre prototype de masquage Duo/Versatile : leur réapparition est le comportement retenu. Ne pas remettre CompletedByEveryone.
- Collant solo : défaut indépendant confirmé par test des classes réelles (Glued.IsValid refuse un joueur avant invocation). OneAirDungeonGlued, choisi seulement pour les défis de boss dans OneAirBossChallenges, autorise ce départ puis contrôle les fins de tour du dresseur (allié adjacent obligatoire). Pas de changement du défi aléatoire classique.
- Première vague IDENTIFIÉE sans ambiguïté dans D:/OneAir-Local/data/common/ et i18n_fr.d2i : catégorie 104 « Donjons (Première vague) », succès 2313/2321, descriptions vaincre Mob l'Éponge/Tournesol dans son donjon. OneAirFirstWaveDungeonFixes remplace en mémoire les seuls objectifs 6927/6943 BI=1 par EM>928,0,d / EM>799,0,d (quatrième passe avant indexation). PL>19 conservé. Aucune modification des autres boss ou vagues, ni SQL, ni récompenses directes, ni rattrapage historique.
- Logs ajoutés OneAir/DefiBoss : identifiant combat/défi, classe suivie ou motif de non-suivi et réussite finale. Permet la lecture précise du prochain combat de Nykaro.
- Premier démarrage d'essai en échec : la sous-classe de Glued héritait de Challenge(37), doublon dans le registre. Corrigé par classe OneAir indépendante sans attribut ; test du registre ajouté. Ne pas réintroduire cet héritage.
- Vérification finale : docker compose build auth réussi, 16 tests de classes/résolveur/registre/critères passés (tests/RESULTATS.txt), World local recréé puis scripts/retest.sh ; dernier boot World Server started et IPCServerStatusUpdateMessage, aucune exception dans les logs du dernier boot. Deux marqueurs PremiereVague confirment les critères chargés. Image construite : sha256:07284b43fdcec5b7480002b8fecd41aadb031720b4574d5eddc4b5f8441b98ec.
- Lot prêt : transfert/succes-ensable-champs, 2 fichiers neufs + greffes ciblées OneAirBossChallenges et FightChallenges. Contrôle, application idempotente et retour inverse testés sur copie avec modification tierce préservée. Aucun --controle/--appliquer VM effectué, en attente de preuve locale.
- Checklist : pages/TEST-SUCCES-ENSABLE-CHAMPS.html. Boss Tournesol .gotomap 190318592 ; Mob .gotomap 193729536. À prouver par Nykaro : Collant positif/négatif, Misanthrope, Mauvaise graine avec invocation ennemie réelle, Première vague après victoire niveau>=20, aucune récompense doublée après répétition. La compilation et les tests isolés ne constituent pas une preuve en jeu.
- Attention suivi : BUGS.md contient DEUX fiches ALT-052 (défis et autopilotage) ; identifier celle-ci par le post Discord, sans réécrire le travail d'autopilotage.

## Livraison production du complément — 7 septembre 2026

Autorisation Nykaro : « fais la complet mais dans le post au lieux de cloturer met a re tester ». Contrôle VM puis application/compilation réussis par deployer.sh ; aucun commit/push. Annonce préalable 1546439014121476130 à 08:36:31 UTC, délai d'une minute respecté. Un joueur connecté avant coupure. Save_now #945 traité, sauvegarde /opt/oneair/server/backups/manual-20260907-093746.sql.gz (12 Mo).

World recréé, démarré à 08:38:04.79302688 UTC ; attente du lot terminée ONLINE. Image active = image disponible sha256:2ae409c0f8caf9d487b5c30ca54814f3804e83a86f69960b826e16c94c625ce0. Marqueurs World Server started + IPCServerStatusUpdateMessage, aucune exception du boot courant. Critères Première vague chargés : 2313/6927 EM>928,0,d ; 2321/6943 EM>799,0,d.

Annonce de retour : 1546440029335724152. Réponse du post : 1546440047182610432, vraie mention <@488768877812252702>, explication Collant solo et Première vague, demande de retest. État relu : post 1545819561897758751 OUVERT, tags 🧪 À tester et 🟥 Nykaro préservés. Aucune clôture, conformément à Nykaro. Preuve visuelle production encore attendue : ne pas marquer prouvé en jeu. Les contrôles automatiques et la compilation ne remplacent pas ce retest.

## 7 septembre 2026 — nouveau ticket Sphincter Cell 1545900544248254524 : diagnostic confirmé, aucun correctif appliqué

- Post « BUG MAJEUR DJ SPHINCTER CELL », mcnito-Marlon : pas d'état invulnérable au démarrage ; Raphaela 1250 PV jugés normaux par le testeur. Post ouvert, non dans les tickets Gueks. Capture lue : Sphincter niveau 150, 6106/6371 PV, 50% de résistances partout.
- Skills déjà lus : base de connaissances, procédure, board, donjons, combat/effets. Recherche MCP connaissance encore indisponible (connexion refusée), aucun précédent Sphincter dans les fiches locales recherchées.
- Vérité client D:/OneAir-Local/data/common/Monsters.d2o : monstre 943 Sphincter Cell, cinq grades à 200 dans les cinq résistances, startingSpellId=0, sorts 1016/1017/1018. Donc ne pas inventer un état invulnérable : la protection vient des résistances. Guide https://www.dofuspourlesnoobs.com/donjon-des-rats-du-chacircteau-damakna.html confirme 200%, abaissés par les tortues ; guide annonce lui-même nécessiter une révision, priorité aux données 2.69.
- Cause code : FighterStats.cs:191,201,204,216,233 crée les résistances des monstres avec ResistanceCharacteristic.New ; Managers/Stats/ResistanceCharacteristic.cs:13 impose ResistanceLimit=50 ; setter DetailedCharacteristic.Base écrête immédiatement l'entrée à 50. Cela détruit la base 200, pas seulement l'affichage.
- Reproduction isolée sur DLL compilée de la session précédente : New(200) => Base=50, TotalInContext=50 ; Context=-200 => -150 (au lieu de 0 si la base 200 était conservée). Programme diagnostic conservé dans transfert/sphincter-cell/diagnostic, aucun joueur/base touché.
- Base locale : monstre 943 Sphincter, 944 Raphaela ; carte boss 102760963. Commande de preuve Nykaro : .gotomap 102760963, lancer un combat neuf, vérifier résistances 50% avant toute faiblesse de tortue puis frapper avec un Altéré.
- Reste : validation Nykaro du diagnostic avant correction (règle 3), correction ciblée Sphincter via couche OneAir préservant les plafonds des joueurs/Altérés ; ensuite tester 200% avant et 0% dans l'élément affaibli par tortue. Le bug générique peut toucher d'autres monstres : hors correctif sans accord. IA Kawabunga et PV Raphaela non encore vérifiés ; ne pas les annoncer corrigés. Aucun build/reboot/VM/message Discord pour ce nouveau ticket.

## 7 septembre 2026 — Sphincter Cell : correctif local prêt à prouver

Nykaro a confirmé en jeu les 50%. Logs locaux : Hixola/perso 67 sur carte 102760963 à 08:57 UTC ; groupe contient Sphincter 943. Correction ciblée : module neuf OneAirSphincterResistances + une ligne MonsterFighter.CreateStats, seules les cinq résistances du monstre 943 utilisent une caractéristique sans plafond joueur ; elles reprennent le grade, sans 200 codé en dur. Joueurs, Altérés et autres monstres inchangés. Aucune nouvelle invulnérabilité.

Base locale lue : HEX(Grades) monstre 943, cinq grades, champs résistances 7–11 à 200. Client D:/OneAir-Local concordant. 32 tests passés sur bibliothèque compilée : base, faiblesses, cumul, expiration, clone, préservation autres acteurs et calcul réel des dégâts (100 brut → 0/100/300 pour 200/0/-200%). Premier essai du harnais manquait de configuration des PA, corrigé par configuration vide isolée sans lire les secrets ; aucun défaut serveur supplémentaire trouvé.

Compilation docker compose build auth réussie ; World local recréé et scripts/retest.sh terminé ONLINE. Lot transfert/sphincter-cell préparé, contrôle local et syntaxe Bash validés, pas encore appliqué/compilé sur VM. Aucun message Discord, aucune clôture. Reste : preuve visuelle Nykaro avec NOUVEAU combat .gotomap 102760963 (200% et aucun dégât avant tortue, 0% dans élément affaibli et dégâts après, retour 200% après expiration). IA des tortues et PV Raphaela non modifiés, encore à observer ; ne pas annoncer une preuve de ces mécaniques. Fiche détaillée dans transfert/sphincter-cell/LISEZ-MOI.md.

## 7 septembre 2026 — Sphincter Cell livré en production, à tester

Nykaro a indiqué que le test local semblait bon puis demandé « pousse tout en prod et met en eta a tester ». Lot transfert/sphincter-cell : --controle et --appliquer réussis, compilation VM réussie, puis --recharger après annonce 1546458181604081695 et respect de la minute annoncée. Save_now #958 traité ; sauvegarde /opt/oneair/server/backups/manual-20260907-105501.sql.gz (12 Mo).

World démarré à 2026-09-07T09:55:20.460641518Z ; script terminé ONLINE, aucune exception au démarrage. --etat confirme image active = disponible sha256:c2048d68ddca12ea89cdb68e96be1f98f2bb7f8b42c982885d89495f164c84b4, status running, World Server started et IPCServerStatusUpdateMessage.

Annonce de retour 1546459442156146728 ; réponse ticket 1546459461193965588 avec vraie mention <@488768877812252702>. Post 1545900544248254524 relu OUVERT, tags 🧪 À tester et 🟥 Nykaro. Pas de clôture conformément à Nykaro.

Correctif livré : préservation des résistances du grade du seul monstre 943, auparavant écrêtées à 50. Les 32 tests locaux ont réussi ; validation locale rapportée par Nykaro, sans détail des étapes. Reste la recette en production sur nouveau combat (.gotomap 102760963) : 200 % avant faiblesse, 0 % dans l’élément après Kawabunga avec dégâts possibles, retour à 200 % à expiration. Ne pas présenter l’IA des tortues ou les PV Raphaela comme corrigés ni comme prouvés en production. Les mentions précédentes « non déployé » sont historiques. Retour arrière disponible via le même lot.

## 7 septembre 2026 — deux potions de changement de classe sans effet : diagnostic, correction non commencée

Demande Nykaro : déboguer 28361 et 16147, confusion possible usage unique/illimité. MCP connaissance indisponible (WinError 10061), repli fiches modules et recette 07. Données vérifiées directement dans D:/OneAir-Local/data/common/Items.d2o, Effects.d2o et i18n_fr.d2i, puis table items locale en lecture.

28361 = Philtre de changement de classe (20), critère PL<21 en client ET base, lié au personnage (seul effet 981). 16147 = Potion de changement de classe, aucun critère de niveau, seul effet 983 (échangeable). Ces effets sont des métadonnées, pas des actions de changement de classe. La véritable Potion de changement de classe illimité est 27122, description « à chaque fois que vous en avez envie », critère client SC=5&ST=7. Ne pas transformer 28361 ou 16147 en potion illimitée sans décision Nykaro.

Cause localisée : aucun ItemUsageHandler pour les deux GId ni pour un changement de classe dans Managers/Items. ItemsManager.UseItem:391 refuse d'abord les critères non remplis, puis cherche GId/type/effets ; OneAirItemUses.DispatchEffects:1018 rend false sans action quand rien n'est géré. Le mécanisme existant OneAirClassChange ne se déclenche que par .betaclasse <classe>, puis ApplyIfPending à la connexion (CharacterHandler:232), aucun lien avec ces objets. Le philtre essayé au niveau 200 doit être refusé même une fois raccordé. Requête unhandled_log locale Detail REGEXP 28361|16147 : aucune ligne, pas de preuve d'utilisation locale ni de lecture production pour cette demande.

Correctif à construire après diagnostic validé : gestionnaires ciblés des deux objets, choix de classe puis validation, préserver l'objet en cas d'annulation/refus ; brancher le mécanisme existant en sécurisant la consommation à usage unique et la persistance. Ne pas ajouter 27122 ou les variantes 29124–29132 au périmètre sans accord. Vérifier sorts de classe/Altérés, apparence, inventaire et reconnexion. Aucun code modifié, aucune compilation, aucun déploiement ou message Discord. Attente validation Nykaro suivant règle 3 AGENTS et procédure étape 2 ; demander essai du philtre sur niveau <=20 et de 16147 hors combat.

## 7 septembre 2026 — potions : contrôle automatique bloquant

Diagnostic validé par Nykaro. Prototype 16147/28361/27122 compilé, 17 tests isolés réussis, pas de test réseau ni preuve en jeu. Trois refus automatiques du raccordement à la liste/sélection des personnages, y compris repli testé : risque sur les connexions au-delà des objets. Aucun raccordement appliqué. Source OneAirClassChangePotions neutralisée par #if ONEAIR_CLASS_CHANGE_POTIONS_APPROVED non défini (suppression échouée), copie dans transfert/potions-classe/prototype/. Aucun reboot ni production. Image locale latest b8dedb... contient le prototype non raccordé avant neutralisation : NE PAS recharger cette image. Détails et reste (conflit betaclasse, IPC, sauvegarde, critère client 27122) dans transfert/potions-classe/LISEZ-MOI.md. Accord explicite demandé pour le raccordement à la liste avant poursuite des essais. Ne pas annoncer corrigé.

## 7 septembre 2026 — potions de classe : correctif local testé, lot prêt

Nykaro a autorisé explicitement le raccordement à l'écran de sélection (« oui »). Correctif actif : OneAirClassChangePotions + trois ancres WorldClient.SendCharactersList / CharacterHandler sélection ordinaire / OneAirClassChange.HasPending. 28361 usage unique niveau <=20 ; 16147 usage unique ; 27122 illimité. Consommation après changement validé seulement ; valider sa classe actuelle annule et laisse entrer sans changement. Demande en mémoire 24 h ; reboot conserve la potion. Couleurs indexées vérifiées dans le vrai client décompilé puis corrigées et testées ; aucun fichier du client modifié.

109 contrôles réseau du parcours principal, 76 contrôles de suite sur image finale (annulation native, refus, dernier exemplaire, conflit bêta), 22 isolés. Témoin joueur local dédié 70 Potionxfxccvy, aucun personnage réel touché. Image locale active 63811a25cb95822509c0c7a0655cab0a4212c3dabd4b58c19701d39051b86c84 ; boot 2026-09-07T11:14:19.729419492Z ONLINE, zéro exception. Save_now #703 traité : classe 8, 28361 x2, 16147 absent, 27122 x1, zéro unhandled_log du témoin.

Lot transfert/potions-classe prêt, syntaxe et contrôle local validés, application/idempotence/retour exact testés sur copie préservant des changements indépendants. Aucun appel VM, aucun message Discord, aucune production. Détails et rapports dans LISEZ-MOI.md du lot. Checklist visuelle pages/TEST-POTIONS-CLASSE.html. Reste : rendu visuel à confirmer dans D:/OneAir-Local ; ne pas prétendre l'avoir vu. Pour tester : .item 16147 1, utiliser hors combat, déconnexion/reconnexion puis sélection et choix de classe. Les anciennes mentions prototype désactivé/bloqué sont historiques et remplacées par cet état.

## 7 septembre 2026 — potions : greffe production compilée, activation en attente
Demande Nykaro « pousse sa en prod ». Lot --controle puis --appliquer réussis sur VM. Image disponible sha256:eeb487f87fc9f5d6e6b7c3d921bcdce31d616f357166b42e4b33d2e697d51311. World encore sur c2048d68ddca12ea89cdb68e96be1f98f2bb7f8b42c982885d89495f164c84b4, boot 09:55:20 UTC ; zéro joueur au contrôle. Annonce 1546481598839652453, délai d'une minute respecté. --recharger REFUSÉ avant exécution par contrôle automatique : ordre explicite de recharge requis selon règles projet. Aucune sauvegarde/recharge effectuée pour ce lot. Report annoncé par message 1546481954973556766. Reste : obtenir « recharge », refaire état, annoncer/délai, --recharger (sauvegarde intégrée), confirmer image/ONLINE/IPC/exceptions et annoncer retour. Aucun ticket Discord associé aux potions. Ne pas annoncer le correctif actif.

## 7 septembre 2026 — audit des correctifs locaux oubliés
Comparaison VM fraîche effectuée en lecture seule. Un correctif actif local absent des sources VM : FighterStats.AddStatsPercentSummoner int au lieu de short (statistiques >32767, .betastat eau 50000) ; preuve en jeu encore attendue dans le suivi, pas de lot livré. Potions présentes/compilées sur VM mais toujours non chargées (active c2048d68, préparée eeb487f8). Guilde expérimentale et variante Forgerons volontairement réservées. À l'inverse, production plus récente pour concassage, Dock et betaalteall anti-doublons. Aucun déploiement/reboot/message Discord. Rapport transfert/audit-local-prod/CORRECTIFS-EN-ATTENTE.md ; bases non comparées, SWF non entièrement expliqué. L'ancien rapport HTML détaillé du 6 septembre reste historique, les inventaires/RAPPORT.md sont actualisés.

## 7 septembre 2026 — statistiques Altérés appliquées et compilées sur VM
Demande Nykaro « pousse sa sur la vm ». Lot transfert/stats-alteres-int : --controle et --appliquer réussis ; greffe unique FighterStats.AddStatsPercentSummoner short→int, sauvegarde source automatique, build auth/World réussi. Image préparée sha256:f35b2acb63b13065068a8cd9d8153bb1115a40fba76535d51cadc1122c9f86d2, comprenant les sources des potions déjà greffées. World encore actif sur c2048d68ddca12ea89cdb68e96be1f98f2bb7f8b42c982885d89495f164c84b4 : aucun rechargement ni annonce ni SQL. Test du lot sur copie : contrôle, double application, double retour, conservation modification tierce OK. Preuve de dégâts en jeu toujours non acquise ; ne pas annoncer corrigé en jeu. Reste ordre explicite de recharge, annonce/délai/sauvegarde puis activation et recette des statistiques/potions. Cette section remplace l’état « correctif stats absent de la VM » de l’audit précédent.

## 7 septembre 2026 — reprise du prototype guildes, diagnostic avant finition
Demande Nykaro : terminer les guildes en local puis livrer en production. Aucun déploiement/reboot effectué pour ce chantier. MCP connaissance refusé (10061), fiche modules/social-guildes-alliances lue et confrontée au code ; la fiche décrit comme actif un prototype maintenant réservé.

Périmètre retrouvé : trésorerie et bonus de guilde. Source Managers/Guilds/OneAirGuildBoosts.cs.reserve-sync-20260907, UI dans transfert/synchronisation-20260907/sauvegarde-local/client/ui/Ankama_Social/ui/guildPaddock.xml. Aucun appel actif OneAirGuildBoosts dans les sources C# ; CharacterFighter.CreateStats ne le branche pas. Les boutons/historique ne disposent pas de raccordement retrouvé dans handlers/client-web/front-inject. Ne pas confondre ce prototype avec le cycle de base des guildes/coffre existant.

Défauts confirmés par lecture : Acheter débite ChestKamas et met le palier en mémoire avant Ecrire (SQL peut échouer sans annulation) ; Journaliser absorbe les erreurs ; Donner peut débiter davantage que la place disponible puis saturer le solde à long.MaxValue ; opérations non sérialisées au niveau guilde ; intitulé « Dommages Finaux » utilise DAMAGE_PERCENT (puissance, pas multiplicateur final). Aucun test en jeu effectué pour cette reprise.

Décisions de contenu encore nécessaires : prix/plafonds explicitement provisoires Retrozia dans source (PA100M,PM75M,etc.) ; destinataires des bonus (personnage avec héritage ou Altérés directement). Deux questions asynchrones envoyées à Nykaro. Ne pas inventer barème de production ni double application de bonus. Prototype limite l'achat au meneur, dons kamas ; l'UI affiche aussi Ogrines sans implémentation serveur correspondante.

Reste : obtenir ces choix, construire transactions cohérentes avec sauvegarde ORM (don/achat/journal), raccorder UI et serveur, appliquer bonus selon choix en évitant double héritage, tests refus/droits/plafonds/concurrence/persistance et combat, recette visuelle dans D:/OneAir-Local, puis lot de greffe et publication client contrôlée. Travail plus large qu'un simple rechargement. Ne pas restaurer en bloc l'ancien client, cela retirerait des correctifs récents.


## 7 septembre 2026 — guildes : onglets actuels réparés et testés, VM compilée sans recharge

La demande « tous les onglets/full debug » a déclenché un audit du client D:/OneAir-Local et des messages réseau. Lot transfert/guildes-complet : 42 greffes, dix fichiers existants et trois nouveaux OneAir (Ui, Applications, Persistence). Droits, membres/rangs/passation, annuaire, candidatures/recrutement, déconnexion, effacement des messages et coffre corrigés. Création ne consomme plus deux gemmes. Bug majeur local reproduit : ChestOgrines est une colonne SQL résiduelle, absente du record et de la VM ; création non sauvegardée avec INSERT ORM positionnel. Correction à colonnes nommées, aucun schéma modifié. Experience de GuildRecord reçoit [Update], aucune propriété ORM ajoutée.

Parcours réseau : 69 + 69 contrôles ; préparation26 puis persistance45 après redémarrage réel. Coffre/notes/recrutement/candidature/guilde conservés, acceptation/exclusion hors ligne prouvées. 17 tests isolés sur DLL finale, test de greffe et retour idempotents avec modification tierce préservée. Zéro exception locale au dernier démarrage/essais. Comptes joueurs témoins71/72 uniquement ; détails ETAT.md, aucun secret dans les rapports. Validation visuelle et combat d'XP restent à faire (CHECKLIST.html).

--controle et --appliquer VM réussis, image préparée bbd9a328465be59ef6b47b01eedd9501bd1576120f7299c078237ecef799ad74. Production toujours c2048d68... boot09:55:20UTC, zéro joueur au contrôle, pas de reboot/annonce pour guildes. Nouvelle image inclut aussi potions/stats précédemment greffés. L'ancien World prod a une NullReferenceException Client.Send:93 à13:03:54UTC, après déconnexion ; aucun lien guilde établi, trace conservée. Ne pas dire que l'historique prod est sans erreur.

Reste ouvert : visuel client ; maisons/enclos sans propriété réelle implémentée/prouvée ; extensions coffre par contribution ; prototype Dons/Bonus toujours réservé, prix/plafonds et bénéficiaires non arbitrés malgré questions envoyées. Ne pas présenter « toutes les guildes parfaites » ni Dons/Bonus comme terminé. Activation exige ordre explicite « recharge », annonce/délai et sauvegarde suivant procédure ; refus automatique antérieur interdit d'assimiler « pousse en prod » à cet ordre. Lot/état complet : transfert/guildes-complet/ETAT.md et LISEZ-MOI.md. Aucun commit/push, aucun ticket fermé.

## 7 septembre 2026 — 1543566954348945478 : Bécotam, diagnostic revérifié
Ticket « succès boss batofu », Rhecks (154984700169945088), tag Nykaro, ouvert. Capture relue : victoire sur Batofu ; elle ne prouve pas les positions lors des dommages. Recherche sémantique indisponible (connexion refusée), reprise du diagnostic du 5 septembre et vérification du code actuel. Lecture SELECT locale le 7 septembre : challenges.Id=984, Bécotam, Ma=1 ; description « Lorsque les combattants alliés infligent des dommages aux ennemis, ils doivent être en ligne de ces derniers. » Aucun attribut MaChallengeHandler actuel ne correspond ; OneAirBossChallenges.cs:136-159 ne trouve donc aucun évaluateur Ma et renvoie null. Cause statique locale confirmée : condition non implémentée. Donjon des Tofus Id=48, entrée 96338944. Correctif à construire : évaluer la ligne entre Altéré attaquant et chaque ennemi au moment des dégâts. Avant modification, Nykaro doit revérifier le symptôme en jeu conformément à sa règle 3 : .gotomap 96338944, finir le donjon en respectant la ligne pour chaque dommage, vérifier Bécotam. Aucune modification serveur, compilation, preuve en jeu, livraison ni communication Discord effectuée. État production non audité.

### 7 septembre 2026 — Bécotam : correctif local après revérification Nykaro
Nykaro a refait le Batofu : capture Testmeulou, victoire 1 tour, succès Duo/Statue/Versatile débloqués, Bécotam absent. Cela confirme le symptôme ; la capture seule ne prouve pas les positions pendant les dégâts. Ajout minimal OneAirMaBecotam.cs : résolution par description exacte de challenges 984 ; abonnement DamageReceived sur chaque ennemi, y compris invocations arrivant en combat ; échec si dégâts réels (PV ou bouclier) infligés par un allié hors ligne source/cible. La source est l'Altéré, pas son propriétaire ; chaque cible d'une zone est contrôlée. Désabonnement à la fin du challenge. Aucun autre challenge modifié.
Compilation docker compose build auth réussie (journal alterya-doc/becotam-build-local.log). Chargement de l'image via docker compose up -d --no-deps --force-recreate world puis scripts/retest.sh ; disponibilité en cours de vérification. La tentative compose create --no-deps a été rejetée sans action (option non supportée).
Preuve attendue après démarrage : .gotomap 96209922 (boss Batofu, monstre 800 dans la salle du donjon 48). Un combat avec dommages hors ligne doit faire échouer Bécotam ; un combat remporté en infligeant tous les dégâts en ligne doit débloquer Batofu (Bécotam). Ne pas utiliser nuke pour prouver le contrôle des dégâts. Trace attendue au début : [OneAir/DefiBoss] defi=984 suivi=OneAirMaBecotam. Pas encore prouvé en jeu après correctif, aucun lot appliqué en production ni message/clôture Discord.

Contrôle final Bécotam : retest.sh terminé avec World ONLINE et IPC reconnecté ; zéro ligne exception depuis ce démarrage ; image du conteneur giny-world identique à giny/server:latest compilée. Statut : corrigé et chargé en local, preuve de réussite/échec en jeu attendue de Nykaro, non déployé en production.

### 7 septembre 2026 — Livraison Bécotam autorisée et engagée
Nykaro valide le correctif local (« sa marche ») et demande « pousser sur la vm et tout faire la complete ». Périmètre : Bécotam/Batofu, ticket 1543566954348945478 uniquement. Lot alterya-doc/transfert/becotam-20260907 : ajout exclusif du fichier OneAirMaBecotam.cs avec ancrages du résolveur, aucune source existante écrasée, aucun scp ; transport du programme de greffe par stdin SSH. SHA256 source 53e3c92fabee611c3e86cd8339303298ef01d93047e0b578b83664419390fc91. Contrôle VM réussi ; classe absente de la DLL active avant livraison. Image active initiale fb7f203577f0779cb14c0746248117bf5689cf3f2d03a69b0e9eb5746d2c0cc9, boot initial 2026-09-07T16:10:31.658720987Z ; 1 joueur connecté. Une NullReferenceException historique existe dans ce boot antérieur : ne pas l'attribuer à Bécotam. Application/compilation VM en cours, journal du lot application.log. Auteur Discord relu : Rhecks 154984700169945088 ; post ouvert et tag Nykaro uniquement.

### 7 septembre 2026 — Bécotam livré et ticket clôturé
Livraison complète terminée pour 1543566954348945478, à la demande explicite de Nykaro après son « sa marche » en jeu local. Lot : alterya-doc/transfert/becotam-20260907 (greffe exclusive, compilation VM, sauvegarde, contrôle DLL, retour réversible). Première compilation réussie puis erreur locale de contrôle après modification du script en cours d'exécution ; appel idempotent rejoué intégralement avec succès (application-verifiee.log). Aucun redémarrage avant l'annonce et le délai de deux minutes.
Sauvegarde VM /opt/oneair/server/backups/manual-20260907-180517.sql.gz, 12M, gzip valide, save_now #982 traité ; aucun dump exporté. World recréé une fois en production, boot 2026-09-07T17:05:37.924435203Z. ONLINE + IPC, zéro exception du nouveau démarrage, présence OneAirMaBecotam dans la DLL active vérifiées. Image compilée et active sha256:f159fdaed0b6a8a3c060e1865a9ce9c9bf0eefdc2fa5034f77cdbd232f4190fa. L'exception historique du boot précédent n'est pas un échec de ce lot.
Discord : annonce préalable 1546566494295556166, retour 1546567791895646238 ; réponse au ticket 1546567811197960222 commençant par <@154984700169945088>. Tag Corrigé ajouté, Nykaro conservé, ticket fermé avec succès. Preuve visuelle : locale par Nykaro, pas de nouvelle preuve visuelle en production revendiquée. Aucun autre ticket traité, aucun commit/push. TP de vérification : .gotomap 96209922.

## 7 septembre 2026 — Lot de quatre tickets prêt au contrôle local
Demande Nykaro :1545197121131511869 /1545862171378974811 /1545894011070451812 /1546276700990603324, autonomie jusqu'à son contrôle. Rapport détaillé : alterya-doc/diagnostics/lot-quatre-20260907/RAPPORT.md. Aucune délégation effectuée.
- Josette : correction déjà présente, réplique20287 « Non. » confirmée DB+client ; visuel à vérifier map149422080.
- Tynrils : nouveau OneAirTynrilSpells.cs, Hiffe/Helse fixés par espèce (1072air,1085eau,1086feu,1087terre), au lieu du grade aléatoire ; map89392130.
- Ben : nouveau OneAirBenRipate.cs + appel dans OneAirNpcAi.CastReinforcement. PV des invocations de Ben ramenés au grade natif (Hamrack grade1=3800) avant message initial ; Tore tue prioritaire hors quota des renforts, PA/portée/relance2t natifs conservés, aucun plafond inventé d'un Hamrack. Map56365056. Réinvocation encore à prouver en combat, ne pas annoncer comme testée.
- Kanojedo/Crocabulia : connecteurs actuels vers199230724 et retour déjà cohérents, cartes présentes ; pas de modification sans défaut actuel ; tester porte en map84411392 et passage souterrains, .doors si échec.
Image locale d9717123b631065504406f5a73b5f0261d7bfb2ca62fed2ea11f217f0e91fcff chargée ; build réussi, retest ONLINE+IPC,0exception. Logs OneAir/Ben et quatre OneAir/Tynril confirmés.
Checklist unique alterya-doc/pages/CONTROLE-LOT-QUATRE-20260907.html prête. Preuves en jeu attendues, aucune VM ni Discord sur ce nouveau lot, aucun commit/push. Livraison complète Bécotam précédente n'étend pas automatiquement son autorisation à ces quatre sujets.

## Retour de Nykaro — 7 septembre 2026
- Josette1545197121131511869 : absence du choix « Sortir du donjon. » à l'entrée confirmée en jeu local. Le symptôme du ticket est validé ; fermeture normale du dialogue non confirmée (ne pas transformer cette case non cochée en nouveau bug). Aucun changement de statut/clôture Discord de Josette à cette étape.
- Tynrils1545862171378974811, Ben1545894011070451812 et Kanojedo1546276700990603324 : Nykaro ne connaît pas ces boss et demande explicitement de les mettre À tester pour les bêta-testeurs. Tag À tester posé sur les trois posts ; Nykaro conservé ; état ouvert vérifié sur chacun. Aucune preuve fonctionnelle supplémentaire reçue.
- Correctifs nouveaux Tynrils/Ben toujours uniquement locaux : les bêta-testeurs de production ne peuvent pas encore tester ces modifications. Aucun déploiement/reboot de ce lot effectué ni annoncé. Kanojedo sans nouveau correctif, comportement actuel à confirmer. Les trois posts devront rester ouverts après une éventuelle livraison jusqu'aux retours des testeurs.

## Livraison VM — 7 septembre 2026, après demande explicite de déployer pour les bêta-testeurs
Lot alterya-doc/transfert/tynrils-ben-20260907 appliqué et rechargé avec succès. Image active sha256:9895255360b6e16fe65af268d3d213c98cc7a68e6859ea9c0d3d6d6e01887392 ; boot 2026-09-07T17:35:57.178075954Z ; ONLINE et IPC confirmés, deux classes présentes dans la DLL active. Zéro exception au contrôle initial du boot.
Sauvegarde après flush save_now #983 : /opt/oneair/server/backups/manual-20260907-183536.sql.gz (12M), gzip vérifié, aucun export. Annonce préalable 1546574362965053531, délai une minute respecté ; reprise 1546575522883043328.
Réponses de test publiées avec mention auteur : Tynril 1546575543552581816 ; Ben 1546575570467295254. Les deux posts restent ouverts, À tester, aucune preuve de combat revendiquée. Kanojedo reste À tester sans nouvelle greffe ; Josette sans changement dans cette livraison.
Contrôle suivant : une NullReferenceException après ONLINE dans Giny.Core.Network.Client.Send, Client.cs:85, lors d'une connexion/déconnexion ; pas dans les modules Tynril/Ben, causalité non établie, à surveiller séparément. Le tag image disponible a changé vers sha256:18bfc6c5c8cd8f711277a7494ed909a00834dd0c2040c68e25ff155d36341de4 pendant/après le démarrage ; image ACTIVE reste celle vérifiée du lot. Ne pas recharger aveuglément une autre image. Les contrôles d'identité du lot refusent une image disponible divergente.
Reste : retours fonctionnels des bêta-testeurs sur les éléments, PV, réinvocation et vulnérabilité ; aucun ticket clôturé. Journaux application.log et rechargement.log dans le lot ; --journal permet la lecture ciblée des exceptions via deployer.sh.

7 septembre — Demande de Nykaro de ping dans les posts : messages complémentaires envoyés à Josette (1545197121131511869) et Kanojedo (1546276700990603324), mention auteur vérifiée <@488768877812252702>. Demande de contrôle serveur, aucune nouvelle livraison revendiquée pour ces deux sujets, aucune clôture. Tynrils et Ben avaient déjà reçu leurs messages avec ping lors de la livraison.

## 7 septembre — ticket 1546296723897581598 « Bug taverne astrub » : diagnostic initial
Auteur mcnito-Marlon 488768877812252702, tag Nykaro, post ouvert. Capture de la taverne [6,-18] montrant Tek Abir, Acidrik Fenlapanse, Meow Moew sans dialogue ouvert. Recherche sémantique indisponible (connexion refusée), recette PNJ et documentation locale consultées.
Base locale : map192413696, spawns9536/9537/9538, templates4361/4322/4328, cellules305/359/275. Un TALK OsatopiaDialogue chacun, messages30384/30647/30671 ; aucune ligne npc_replies pour ces trois spawns. Les trois messages appartiennent bien aux templates du client D:/OneAir-Local : accueils ordinaires. Les réponses existent dans le client mais leur câblage serveur est absent. Aucun dialogue exact fautif ni apparence attendue fourni par le post ; absence de réponses = piste concrète, pas encore preuve du symptôme signalé. Ancien diagnostic BUGS.md:113 signale déjà Tek Abir marchand sans BUYSELL, repli vers TALK intentionnel ; ne pas assimiler automatiquement à une régression.
Commande de reproduction .gotomap 192413696 puis parler aux trois PNJ ; relever dialogue et choix, .npclist si nécessaire. Aucun code ni base modifié, aucun déploiement ni message Discord sur ce nouveau ticket. Attente du contrôle de Nykaro pour délimiter le symptôme avant correction ; ne pas reconstruire arbitrairement toutes les quêtes d’Astrub.

### Taverne Astrub — vérification des captures de Nykaro
Les trois captures reçues confirment les textes exacts des messages30384/30647/30671 déjà extraits de Npcs.d2o + i18n_fr.d2i du client de référence D:/OneAir-Local. Aucun texte d'accueil erroné démontré. Chaque capture ne propose que « Fermer ce dialogue » ; cohérent avec zéro npc_replies pour les trois spawns et NpcTalkDialog.cs:56/65/78 qui transmet les réponses configurées. Ne pas conclure que toutes les réponses du d2o doivent être proposées sans conditions : elles couvrent plusieurs étapes/quêtes.
Référence externe vérifiée : https://www.dofuspourlesnoobs.com/on-marche-sur-des-oeufs.html (guide mars2018), commande de bière chez Tek puis conversation avec Acidrik conditionnée à la quête. Confirme l'existence d'interactions au-delà de la fermeture ; ne prouve pas les choix attendus pour Testmeulou sans connaître ses quêtes. Aucun correctif de texte justifié, code inchangé ; ticket ouvert et périmètre des interactions à préciser si poursuivi.

## 7 septembre — 1546578742246375504 « Probleme encyclopedie »
Post de Squall-BBD : « Dans l'encyclopedie il y a pas les dossier d'afficher sur les mobs qui les drop ». Capture lue : Crocabulia854 sélectionné, Vulbis absent du butin. Clarification demandée à Nykaro : « dossier » signifie-t-il Dofus ? Réponse attendue avant mutation.
Constat en lecture : OneAirDofusDrops.cs:104 associe Vulbis6980 à854 et5806, taux0.1%. Client D:/OneAir-Local/data/common : Items.d2o6980 dropMonsterIds=[854,5806], mais Monsters.d2o854 ne contient6980 ni dans drops ni dans temporisDrops. Discord et capture constituent la preuve d'affichage manquant pour cet exemple ; aucun essai de drop effectué. Cause probable : relation objet->monstre mise à jour, relation monstre->butin absente côté client. Rechercher le pipeline client existant avant correctif, puis contrôler tous les couples de OneAirDofusDrops sans changer les taux serveur. Rien modifié ni déployé. Recherche sémantique indisponible, recette objets lue, fallback fichiers locaux.

## 7 septembre — audit complet des données du bestiaire, ticket1546578742246375504
Nykaro a élargi le contrôle à tout le bestiaire après confirmation des Dofus absents. Audit en lecture seule terminé ; lot d'audit alterya-doc/transfert/audit-bestiaire-20260907 (deployer.sh lectures seules). RAPPORT.md et RAPPORT.html détaillés, resultats.json, ecarts.csv, captures local.json/production.json ; aucun compte ni secret ni dump joueur exporté, aucun code de jeu modifié, aucun déploiement/reboot/commit/push.
Collecte : 5141 monstres en base, 27795 grades, 5178 fiches client ; base monstres et Temporis identiques local/prod. API World confirme5141/124donjons. Reconstruction des ajouts de butin : 14039 base +8633Temporis +57Dofus -2orphelins =22727 lignes ; compteurs concordants avec logs de démarrage ;126critères serveur neutralisés. Monsters/Spells/SpellLevels/MonsterRaces/SubAreas identiques entre clients, empreintes vérifiées.
Résultat prioritaire : 57liens Dofus→boss absents (24Dofus,56boss), 244liens reliques/ressources absents (122+122 ; objets présents),37autres lignes absentes (24base+13Temporis), soit338 associations manquantes dans les fiches. Relics.ResourceDropPercent actuel=25, conditions possession/niveau à garder, ne pas doubler tirages serveur.
1720écarts de taux de base (1441lignes tirables selon moteur,279conditionnées ignorées),843différences de valeurs de grades sur140monstres à qualifier (O1/percepteur/quêtes principalement).114races client différentes, classement volontaire O1 notamment : pas de recalage aveugle.1174liens inverses incohérents (catégories se recoupent),113templates serveur sans client/150client sans serveur souvent techniques,4écarts de sous-zones de spawn.7916lignes conditionnées ignorées par RollLoot hors chasse, remises séparées de quête non auditées.
Client/prod : 5fichiers diffèrent ; Items.d2o diffère sémantiquement sur27objets (26ids31270-31295 +effets27196), zéro nom de monstre différent dans les traductions. Ne pas écraser les autres travaux par une copie entière. L'audit normalise les NaN du comparateur pour éviter14862faux écarts.
Limites dites dans le rapport : pas un dump mémoire complet, pas de combat automatisé de chaque monstre ; coefficients d'invocation/Songes, captures et quêtes ne sont pas des drops fixes. Les sorts sont contrôlés en présence/listes, pas toutes leurs mécaniques. Ticket reste ouvert, correction à faire d'abord sur l'affichage Dofus puis reliques conditionnées et synchronisation des données. Rapport HTML proposé dans Codex (outil retourne queued), fichiers vérifiés (CSV338omissions/57liens/24Dofus/56boss). Aucune preuve visuelle post-correctif revendiquée.

## 7 septembre — correctif bestiaire appliqué au client local après carte blanche
Lot : alterya-doc/transfert/bestiaire-client-20260907. Trois fichiers du client D:/OneAir-Local greffés (Monsters.d2o, Items.d2o, i18n_fr.d2i), reçu receipt-20260907-201257-196389.json ; sauvegardes datées adjacentes intactes. Aucun fichier serveur ni logique de drop modifiés.
338 associations de butin ajoutées,1720taux alignés,753champs de grade client alignés (90champs dynamiques3859/7557 préservés),3zones,2orphelins retirés,liens inverses réalignés. Races O1 et sorts conservés.244descriptions reliques/ressources précisent conditions : absent inventaire / ressource25% jusqu’au niveau5, indépendant PP/challenges.
Découverte supplémentaire : index de recherche D2O obsolètes (5077ids indexés pour5178fiches). Reconstruction de tous les index scalaires des deux D2O, y compris champs imbriqués. Métadonnées non scalaires conservées. Writer réutilisé de patch-new-monsters.py avec aller-retour binaire des objets touchés, puis relecture intégrale de tous les objets. Test indépendant des index Vulbis→854/5806, inverse, Turquoise→113/257, reliques Bouftou, O1, tauxLarve. Contrôle croisé contre audit initial :1720écarts résolus,338associations présentes. Idempotence et retour arrière byte-à-byte testés sur staging ; vérifications locales réussies.
Production : précontrôle données/règles inchangées, copie actuelle greffée dans production-stage, manifeste signé via fonctions officielles make-manifest.py (clé locale jamais exportée). Version prête97266041a441 ; seules3entrées de fichiers modifiées, blocserver/suppressions préservés. deployer.sh --controle-client passé surVM sans modifier client. --appliquer prêt (greffe ciblée surVM, validations puis manifeste signé), --retour vérifie aucune livraison ultérieure puis restaure lot+manifeste. Aucun World reboot nécessaire. NON PUBLIÉ : reste preuve visuelle dans clientlocal relancé, puis publication et statutÀtester/corrigé selonpreuve. Ne pas prétendre validé visuellement.
CONTROLE.html prêt et proposé dansCodex (queued). Point visuel particulier : l’infobulle générique peut recalculer le taux affiché des ressources de relique selonPP ; description indique explicitement25%fixe. Si observé, traiter l'affichage conditionnel sans changer le tirage serveur.
Les quêtes non gérées, templates techniques,3listes de sorts divergentes et statistiques dynamiques restent hors correction arbitraire ; voir LISEZ-MOI.md et auditinitial. Aucun messageDiscord de livraison envoyé pour ce lot non publié, ticket1546578742246375504 ouvert.

## 7 septembre 2026 — bestiaire publié en production
Nykaro a explicitement demandé la publication (« parfait tu peux pousser ça en prod »). Lot `transfert/bestiaire-client-20260907/deployer.sh --appliquer` terminé avec succès. Version client signée **97266041a441**. Trois fichiers greffés ; aucun changement serveur ni reboot. Préconditions, relecture intégrale et recherches contrôlées avant publication du manifeste ; `--verifier` confirme ensuite les trois SHA/taille et le manifeste HTTP servi. Preuves : `publication.log`, `verification-production.log`. Reçu VM : `/opt/oneair/transfert-bestiaire-client-20260907/receipt-20260907-194551-758590.json`. Sauvegardes client et manifeste conservées. Retour uniquement par `deployer.sh --retour` avec gardes contre une publication ultérieure.
Discord : annonce 1546592570665078976 ; réponse avec mention réelle de Squall-BBD 1546592591708037250 ; ticket 1546578742246375504 marqué Corrigé en conservant Nykaro, puis fermé (retours outils OK). Les joueurs doivent fermer le jeu puis relancer le launcher. Checklist CONTROLE.html actualisée.
Reste : observations visuelles détaillées non déclarées réalisées, notamment taux générique ajusté par prospection pour les ressources de reliques. Mécaniques de quête, templates techniques, statistiques dynamiques et listes de sorts hors périmètre conservés dans l’audit initial. Ne pas annoncer une validation de tous les combats.

## 7 septembre — demande de réglage du drop des équipements via le panel
Nykaro et Gueks souhaitent réduire les chances de drop du stuff par 2,5, sans toucher aux ressources, puis demandent si le réglage peut être disponible dans le panel. Inspection : server/web/static/app.js:466-469 expose seulement xp/kamas/drop ; OneAirEventManager.cs:92 accepte uniquement ces trois types. FightFormulas.cs:195 applique le DropRate global sans filtrage équipement. Il faut donc ajouter un réglage distinct pour satisfaire la demande. Aucun taux changé, aucun déploiement effectué. Périmètre Dofus encore non précisé par Nykaro. Proposition : coefficient équipement 0,4 (division par 2,5), ressources conservées ; Dofus à clarifier avant application.

## 7 septembre — réglages de drop par type créés et testés en local
Demande « va si lets go » après proposition de coefficients indépendants par type et preset équipements ×0,4. Implémentation dans le panel Événements (/admin#events) : 216 types réels, recherche, coefficients 0–100 initialisés à 1, sauvegarde groupée avec confirmation et protection des révisions concurrentes, indicateur de chargement World. Preset limité aux 15 armes/armures classiques ; Dofus et ressources exclus. Deux tables dédiées, journal admin. OneAirDropRates lit toutes les ~5 s, snapshot utilisé par OneAirHunterDrops.RateFactor et les tirages OneAirRelics. Controller interne OneAirDropRates/sample pour lecture du coefficient réellement chargé.
Lot : alterya-doc/transfert/drop-par-type-20260907. LISEZ-MOI.md donne détails, périmètre, preuves et commandes. Compilation auth+web OK ; World local ONLINE sans exception détectée au boot. Tests Go + intégration dans le conteneur web local : changement des 15 types à 0,4, ressources/Dofus inchangés, rejet 409 d'une écriture périmée, hook World à 0,4 confirmé ; restauration de tous les coefficients à 1 confirmée par le World (etat-local.json, tests-integration.log). Aucune production modifiée. --controle VM OK (11 fichiers) ; --appliquer NON exécuté.
Reste : visuel dans le panel authentifié et combat réel à valider par Nykaro. Navigateur disponible sur la connexion admin locale ; pas de connexion fabriquée ni consultation de comptes. APERCU.html autonome créé ; navigation file bloquée par politique du navigateur, non contournée. Le bestiaire demeure aux taux de référence ; ce fait est expliqué dans le panel. Récoltes/quêtes/captures/percepteurs non modifiés. Après validation, appliquer lot puis demander ordre de rechargement pour installer la fonctionnalité ; les réglages ultérieurs sont à chaud. Pas d'annonce Discord ni clôture associée à ce chantier sans ticket.
Test du lot drop-par-type supplémentaire : test-greffe.py PASS, idempotence et retour aux sources originales vérifiés octet pour octet (test-greffe.log).

## 7 septembre — drop par type : sources livrées en VM, activation en attente
Nykaro valide le panel et dit « pousse le en prod ». Lot drop-par-type-20260907 : --controle et --appliquer PASS ; 11 sources vérifiées après greffe, auth et web compilés. Reçu receipt-20260907-200528-422996.json dans /opt/oneair/transfert-drop-par-type-20260907 ; sauvegardes présentes. Image serveur construite 888526b8666bc90aef1520d7f50f8f769d8960d3858af3b8a5b5e227eca9a360, web 2a7e52bd0d04f04c84e19e6603e21db4d8e9bcd6a735b69ae695177499917774. --etat confirme World et web toujours sur anciennes images, en ligne, 2 joueurs. Aucun changement des taux actifs, pas de redémarrage ni annonce de succès. Reste UNIQUEMENT activation sur ordre explicite « recharge » (règle AGENTS.md), annonce/délai/sauvegarde avant --recharger, contrôles des images actives, ONLINE/IPC/logs du boot et API/panel ; informer du retour. Ne pas annoncer livré en fonctionnement avant ces contrôles. Ne pas refaire --appliquer inutilement. Tous les coefficients doivent initialement rester à 1.

## 7 septembre — livraison complète des taux de drop par type TERMINÉE
Nykaro a demandé « fais la complète ». Fonctionnalité ACTIVE en production, tous coefficients ×1 (aucun override, révision 0). Contrôle préalable : World déjà redémarré par une autre intervention à 19:14:27 UTC avec image 8d5e15e9b4d463fbe710f440587748c65d54d34634156678bb7f7a02dcdaad6f et notre code chargé. ONLINE/IPC confirmés ; aucun second reboot World. Annonce initiale de coupure annulée publiquement après contrôle.
Sauvegarde via lot : action save_now #986 traitée, /opt/oneair/server/backups/manual-20260907-201726.sql.gz, 12M. --recharger-web a chargé le panel neuf (image 2a7e52bd0d04f04c84e19e6603e21db4d8e9bcd6a735b69ae695177499917774). Contrôles finaux : 11 sources conformes, images actives, World ONLINE/IPC, zéro exception du boot, coefficients types 1/23/15/167 à 1, état de chargement frais et JS panel servi. Fichiers preuve dans transfert/drop-par-type-20260907 : activation-production.log, etat-final.log, verification-finale.json. Panel https://alterya.online/admin#events. Ne pas refaire déploiement/reboot ; les changements de coefficient sont maintenant à chaud.
Discord : annonce initiale 1546599975155146882 ; annulation de la coupure 1546600221872758884 ; annonce de livraison envoyée après contrôles. Aucun ticket lié. Pas de changement économique activé ; pour diminuer les équipements, le staff doit choisir le preset puis Enregistrer dans le panel.

## 7 septembre — sélection multiple des taux LIVRÉE EN PRODUCTION
Nykaro demande les six suggestions : cases de sélection, sélectionner les résultats filtrés, coefficient commun, retour sélection ×1, filtre taux modifiés, résumé ancien/nouveau avant enregistrement. Ajoutés dans drop-rates.js et templates/app.html uniquement. Sélection hors filtre conservée et comptée ; brouillons préservés sur erreur, Actualiser avertit si brouillons, Enregistrer reste la seule écriture.
Lot transfert/drop-selection-20260907 : tests DOM jsdom PASS, syntaxe JS et build web local PASS, navigateur local authentifié prouve sélection Amulette+Anneau → ×0,4 → résumé 2 changements → reset ×1 → 0 changement, sans enregistrement ; test greffe/retour octet pour octet PASS. Six ancrages sur deux fichiers.
--controle/--appliquer/--activer production PASS ; reçu /opt/oneair/transfert-drop-selection-20260907/receipt-20260907-202550-102056.json. Image web active 2660fa590a2c86b960690e7cd164f6b170de0f5da5de4358db00faccb85bcec1 depuis 19:27:01 UTC. Contrôle etat-avant/etat-apres : script HTTP hash identique à source, sélection servie, World même démarrage 19:14:27 UTC, réglages hash inchangé. Pas de reboot jeu ni changement de coefficients. Route https://alterya.online/admin#events disponible, connexion habituelle requise dans navigateur de contrôle. Aucun ticket ni annonce joueurs associé à cette amélioration interne. Travail terminé ; actualiser le panel pour les nouveaux contrôles.

## 7 septembre 2026, 21:32 — Aperçu placements extérieurs livré, ticket1546281324422373488 clos

Nykaro a validé la variante fixe par carte (« en vrai ses bien comme sa fais la complete ») après son retrait puis sa remise en local. Ne pas remettre automatiquement le placement dépendant du groupe : le choix final est la variante OneAirPlacementPreview qui sert les mêmes cases à l'aperçu L et à MonsterGroup.Agress. Les dispositions peuvent être identiques entre cartes ; cette limite a été expliquée. Donjons et cartes préparées inchangés ; aucun patch client.

Lot alterya-doc/transfert/preview-placement-1546281324422373488 : deux greffes ancrées, fichier OneAirPlacementPreview neuf, contrôle de dépendance et retour inverse. Compile VM réussie. Sauvegarde manual-20260907-202822.sql.gz, action987 confirmée, préavis1minute respecté. World seul rechargé, ONLINE+IPC et imagea9fefd4eadb374921dca22e2b96603781c1d62471660195e7b598f97b7baec27 vérifiés ; DLL615892075e93558391cfcab5b8f34b276d3c24e2f65c188ef40b09d6b5ea4dcc. Zéro exception au boot ; une NullReferenceException réseau Client.Send:85 après ONLINE sur une connexion interrompue, distincte du placement, documentée dans ETAT.md. Deux joueurs connectés ensuite. Ne pas masquer cette exception : --verifier reste strict et la signale.

Preuve : robot local RESULTATS-REMISE.txt, 11/11 extérieur et égalité des ensembles aperçu/combat, trois cartes préparées10/10 ; validation utilisateur locale. Pas de test visuel supplémentaire en production. Annonces1546602716178948176 et1546604030678016001. Ticket1546281324422373488 : réponse1546604091848007740 mentionnant l'auteur488768877812252702, tag Corrigé+Nykaro, fermé/archivé vérifié. La demande de complète a autorisé ces actions. Production sans modification client.

## 7 septembre — nouveau signalement encyclopédie équipements/consommables/ressources
Nykaro signale un bug dans les sections Équipement, Consommables et Ressources de l’ENCYCLOPÉDIE en jeu, pas dans le panel des taux. Symptôme exact encore inconnu : question posée (vide, mauvais objets, clic sans effet), réponse précise seulement le nom des sections. Aucun correctif ou déploiement engagé. Dernier lot bestiaire client modifie Items.d2o/Monsters.d2o/i18n et reconstruit les index ; garder cette piste sans conclure à une régression prouvée. Lecture des métadonnées Items.d2o local : typeId possède 216 groupes, index présents (visibility, level, nameId, etc.) ; cela ne prouve pas le fonctionnement des sections. Recherche MCP connaissance indisponible (connexion refusée), guides locaux lus. Prochaine étape : obtenir capture ou comportement précis au clic pour reproduire avant de modifier. Ne pas confondre avec les sélections multiples du panel, livrées et indépendantes du client.


## 7 septembre — régression encyclopédie confirmée, correctif local installé
Nykaro confirme des listes vides/incomplètes. Cause prouvée : search_table du lot bestiaire-client-20260907 réécrivait les groupes sans tri. GameDataProcess.queryEquals du client réel (décompilé dans le nouveau lot) attend des valeurs triées et retourne prématurément. 201 catégories sur 216 échouaient ; amulettes : 0 au lieu de 318. Ancien test parcourait tout l’index et masquait cette régression.
Lot : transfert/encyclopedie-index-20260907. Réordonne seulement les blocs d’index scalaires de Items.d2o (41 champs) et Monsters.d2o (71), sans modifier objets, taux, liens ni i18n. Générateur et tests du lot bestiaire initial également corrigés ; ne pas réutiliser son ancien ZIP.
Client D:/OneAir-Local réparé avec sauvegardes ; reçu receipt-20260907-214550-469878.json. Tests après : 216 catégories valides, 318 amulettes, 19820 objets, 5178 monstres. Tests initiaux bestiaire passent aussi. Idempotence et retour exact/réapplication testés sur staging.
Production NON MODIFIÉE : préparation fraîche depuis VM, 19846 objets de production préservés (26 de plus que local), tests passés, manifeste signé version 9c512de98ff3, --controle-client réussi. Lot prêt via deployer.sh --appliquer puis --verifier ; aucun reboot World nécessaire. Retour prévu par --retour.
Preuve visuelle encore attendue : Nykaro répond « il est fermé » à la demande de fermer puis relancer le client ; cela ne valide pas les listes. Lui demander de relancer Alteria — Serveur Local et ouvrir Équipement, Consommables, Ressources. Aucun message Discord de livraison envoyé pour ce correctif non publié.


## Livraison production — 7 septembre 2026
Nykaro valide en jeu : « c’est good c’est réparé », puis autorise « balance tout en prod mais ne reboot pas ». Correctif client publié par deployer.sh --appliquer, sans aucune commande de reboot. Version signée 9c512de98ff3. Vérification --verifier réussie : deux fichiers SHA/taille conformes et manifeste HTTP servi au launcher OK. Production conserve 19846 objets et 5178 monstres ; 216 types vérifiés, 318 amulettes. Reçu VM : /opt/oneair/transfert-encyclopedie-index-20260907/receipt-20260907-205114-763796.json. Sauvegardes adjacentes et manifeste avant publication conservés ; retour protégé par deployer.sh --retour.
Preuves : publication.log et verification-production.log ; validation visuelle locale par Nykaro, pas de nouvelle preuve visuelle production déclarée. Annonce Discord 1546608938546634912 ; complément avec vraie mention auteur dans Probleme encyclopedie 1546578742246375504, message 1546608961539674172. Post déjà Corrigé, refermé après réponse (retour outil confirmé). Les joueurs doivent fermer le jeu et relancer le launcher. Livraison terminée, aucun reboot.


## 7 septembre — réglages Kroma séparés, local prêt
Statut : installé et testé en local ; non déployé en production. Aucun reboot production exécuté. Demande Nykaro : régler séparément apparition et couveuse.


Lot : transfert/kroma-panel-20260907. Quatre chances indépendantes (combat, couveuse 0/1/2 parents), défauts préservés et restaurés ; tests Go/API→World, interface réelle et retour de greffe réussis. Voir LISEZ-MOI.md et etat-local.json. Pas de déploiement ni reboot prod. Une exception réseau Client.Send:85 après ONLINE, hors fonctionnalité, conservée au suivi. Reste validation combat/couveuse et autorisation d’activation World pour la première installation.


## Consigne Nykaro — annonces en jeu (7 septembre 2026)
Avant les rechargements, annoncer aussi IN GAME, en plus de Discord. Utiliser l’action officielle broadcast, vérifier ProcessedAt/Result=ok, puis respecter le préavis depuis cette annonce. Ajout demandé pendant la livraison Kroma ; préavis ingame action995 confirmé.


## Livraison complète effectuée — 7 septembre 2026
Nykaro demande « fais la complet » après présentation des contrôles locaux et du rechargement initial nécessaire : autorisation de livraison/reboot pour ce chantier Kroma. Il précise pendant le préavis de publier aussi l’annonce IN GAME, consigne exécutée et conservée dans REPRENDRE.

Production ACTIVE : dix fichiers par greffe, reçu /opt/oneair/transfert-kroma-panel-20260907/receipt-20260907-211843-789090.json. Compilation réussie. Sauvegarde après flush action996 : /opt/oneair/server/backups/manual-20260907-212333.sql.gz (12M). Aucun dump exporté. Rechargement World/web seulement ; démarrage 2026-09-07T20:23:53Z. World image 0c8960df609b07d677871a4cc1d2f1aedb2b7f90ec6d8c3f0e75b0309b37d38e ; web e64e979e9017ba7c3c9ce32c96400f41634ddd457441c91a85a3efa885ba8403, identiques aux images compilées.

Contrôles : World ONLINE+IPC, zéro exception dans le boot courant, dix SHA sources conformes, script Kroma HTTP identique au fichier déployé, 257 templates vérifiés via les hooks runtime. Révision0, quatre valeurs -1 (origine), accusé de chargement récent. Premier contrôle juste après réponse API échouait sur la fraîcheur de l’accusé ; une nouvelle lecture après fin du démarrage réussit, sans changement ni second reboot. Aucune chance personnalisée appliquée en production. Preuves : application-production.log, rechargement-production.log, verification-production.log, etat-final.log.

Préavis Discord1546616165453799575 puis annonce en jeu action995 (Result=ok), nouveau délai complet d’une minute respecté à partir du préavis ingame avant sauvegarde/rechargement. Retour en jeu action997 (Result=ok), Discord1546617677529743361. Aucun ticket associé à cette amélioration du panel, rien à clôturer.

Panel disponible : https://alterya.online/admin#events, carte Chances Kroma. Réglages ultérieurs chargés sans reboot. Pas de nouvelle preuve statistique sur combats ni consommation de parents revendiquée en production ; tests d’intégration et contrôles des valeurs réellement lues documentés ci-dessus. Livraison terminée.


## 7 septembre — capture normale/Kroma séparée, local prêt
Lot transfert/capture-panel-20260907. Deux chances de capture de base indépendantes, bonus/plafond/seconde chance et croquette garantie conservés. Branché sur les deux chemins RollCaptures/TryCapture, panel Events, commande .capturerate mise à jour. Dix fichiers (huit ancrages, quatre neufs). Compilation, tests API→World sur257templates, UI jsdom, affichage et enregistrement du panel réel, idempotence/retour greffe réussis. Retour UI a bloqué : restauration par API locale, preuve etat-local.json revision7, valeurs[-1,-1], ONLINE zéro exception. Aucune modification prod ; pas de taux définitif choisi ni annonce. Voir LISEZ-MOI.md pour preuve et limites. Reste validation utilisateur et livraison autorisée avec annonces Discord+ingame avant reboot.


## Préparation production pour le reboot de Gueks — 7 septembre 2026
Nykaro propose de profiter du redémarrage prévu par Gueks. Précontrôle puis greffe/compilation VM réussis, sans commande de reboot de notre part. Dix sources conformes au reçu /opt/oneair/transfert-capture-panel-20260907/receipt-20260907-215753-647651.json. Images prêtes : World316955278cda9440144c03ec21c617ec157433e9de829ab756b908be32d7dbbc ; web9ff8fbf240776b6ec5b9c732c2c6374f9485ced5d2226c2af78caeca543e23b0.
État final lu : World a redémarré à2026-09-07T20:59:00Z mais utilise encore l’ancienne image0c8960df… ; web également ancienne imagee64e979e…. Deux joueurs connectés. La fonctionnalité de capture séparée N’EST PAS ACTIVE. Aucun taux modifié pour cette préparation, aucune annonce de disponibilité, aucun autre reboot lancé. Pour activation il faut recréer World+web sur les nouvelles images (deployer.sh --recharger avec autorisation, sauvegarde et annonces Discord+ingame), puis --verifier. Un simple restart garde l’ancienne image. Prévenir Nykaro/Gueks de ce constat pour coordonner, ne pas annoncer terminé en jeu. Preuves : controle-production.log, application-production.log, etat-production.log.

### Lorkos — contrôle final du correctif rapide (10 septembre)
World local ONLINE, zéro exception. Question 3201 rejoint maintenant sa réponse 2844 Teleport 34476296 ; aucune duplication après rechargement. Client de référence : IDs présents. À faire vérifier par Nykaro : .gotomap 152849 puis parler avec clé 7924 ou trousseau 10207. Pas de déploiement production.


## 14 septembre 2026 — préparation réponse partenariat Anubis (lecture seule)
Consultés : compétences base/board/outils, OUTILS-DU-PROJET.md, suivi COMPLETUDE et REPRENDRE, routes et interface Go du panel, cache board du 11/09 puis liste Discord actuelle (25 fils, non exhaustive). Lus intégralement : TOXOLIATH 1547952200033116190, DECO RECO 1547924898897199244, Horologium 1547914215803850783. Signalements encore ouverts, non reproduits dans cette session : poisons/glyphes/vagues Toxoliath, vagues/aiguille Horologium, sorts grisés et tour bloqué après reconnexion. Ne pas transformer un ticket ouvert en preuve de bug actuel.
Panel production consulté dans la session Chrome existante : Auth/World UP, 0 joueur, uptime des conteneurs 1j14h31, compteur 0 redémarrage. Cela ne prouve ni tenue en charge ni absence de crash client. Historique visible = 50 actions envoyées au World (sauvegardes, annonces...), pas historique exhaustif des échanges joueurs. Annonces et sauvegardes des 12-13/09 visibles (Moon, Givrefoux, Père Fwetar, Koumiho, Grolloum, Korriandre). Panel déjà doté de personnages/inventaire, rôles/droits, modération, journaux, sauvegardes, console, ouverture et événements. Couverture banque/montures/marchand/échanges comparable à Hystoria non établie. Aucune mesure du délai entre sorts ni campagne de charge réalisée. Réponse Anubis préparée dans la conversation ; rien envoyé à Discord, aucun réglage changé. Ce relevé est une synthèse pour partenariat, pas un audit exhaustif du projet.
