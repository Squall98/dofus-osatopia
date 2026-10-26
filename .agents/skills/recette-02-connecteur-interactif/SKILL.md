---
name: recette-02-connecteur-interactif
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes : Une porte, un soleil, un escalier « ne fait rien » au clic, ou téléporte au mauvais endroit. ; .doors sur la carte rend « aucun élément interactif (aucun skill attaché) », ou l'élément est listé avec [0 activé(s) / 1 désactivé(s)]. ; Un atelier ouvre le mauvais métier (postes de forgemagie dans le désordre). ; Un bâtiment est un îlot sans entrée ni sortie (banques de Bonta et de Brâkmar, août 2026). Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 02 — Connecteur interactif : soleil, porte, escalier, zaapi, atelier

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\02-connecteur-interactif.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : câblage du monde. Fréquence : très élevée. Difficulté pour l'IA locale : faible à moyenne.*

## Symptômes reconnaissables
- Une porte, un soleil, un escalier « ne fait rien » au clic, ou téléporte **au mauvais endroit**.
- `.doors` sur la carte rend « aucun élément interactif (aucun skill attaché) », ou l'élément est listé avec `[0 activé(s) / 1 désactivé(s)]`.
- Un atelier ouvre le mauvais métier (postes de forgemagie dans le désordre).
- Un bâtiment est un îlot sans entrée ni sortie (banques de Bonta et de Brâkmar, août 2026).

## Comment ça marche dans le serveur
- Les **éléments** (décor cliquable) viennent du fichier de carte du client. Le serveur ne peut attacher une action qu'à un élément qui existe dans le décor : sinon `.sun` répond **« Unable to add element »**.
- L'action attachée est une ligne de **`interactive_skills`** (record `InteractiveSkillRecord`) : `MapId`, `Identifier` (id de l'élément), `ActionIdentifier` (Teleport, Craft, Zaap, Zaapi…), `Type` (type d'interactif), `SkillId` (par exemple `USE114`, `SMITHMAGE113`), `Param1` = carte d'arrivée, `Param2` = cellule d'arrivée, `Param3`, `Criteria`.
- `.sun <elementId> <mapId> <cellId>` appelle `MapsManager.AddInteractiveSkill(map, elementId, Teleport, type 0, USE114, mapId, cellId)`, écrit la ligne en base et **recharge l'instance de la carte** : ça persiste au redémarrage, sans reboot.
- `.craft <elementId> <skillType>` attache un atelier ; `.addzaap` et `.addzaapi` un zaap ou un zaapi.
- Un même élément peut porter **deux actions** (Concasseur : briser + fusionner) grâce à `Managers/Maps/OneAirDualSkills.cs`.

## Lire un relevé du sniffeur (procédure complète dans `alterya-doc/outils/sniffeur/PASSATION-IA.md`)
- Bloc **« element interactif »** = porte cliquable → à recréer :
  ```
  .gotomap <Map de départ>
  .sun <Element interactif> <Map d'arrivée> <Cellule d'arrivée>
  ```
  Réponse attendue : « Sun added on element <id> ».
- Bloc **« connecteur de bord de map »** → rien à faire (voir recette 01 si le bord est cassé).
- **« Cellule d'arrivée : non observée »** : Nykaro n'a pas fait de pas après le passage. Demander de refaire avec un pas, ou déduire de l'aller-retour symétrique en le disant. **Jamais une cellule inventée** : le joueur arriverait dans un mur.

## Étapes
1. `.gotomap <carte>` puis `.doors` : noter l'id de l'élément, sa cellule, `(marchable)` ou `(bloquée)`, `STATÉ`, l'action et sa cible `→ map:cell`, et surtout `[n activé(s) / m désactivé(s)]` — c'est ce dernier qui décide si le client accepte le clic.
2. Lire la base : `SELECT * FROM interactive_skills WHERE MapId = <carte> AND Identifier = <élément>;`
3. Choisir le cas :
   - **pas de ligne** → `.sun` (porte) ou `.craft` (atelier) ;
   - **ligne avec mauvaise cible** → `.sun` la remplace, ou `UPDATE interactive_skills SET Param1 = <map>, Param2 = <cell> WHERE MapId = … AND Identifier = …` ;
   - **atelier au mauvais métier** → `UPDATE … SET SkillId = '<bon skill>'` (les noms de skills sont dans la table `skills` : SMITHMAGE113, COSTUMAGE166, SHOEMAGE164, JEWELMAGE168, SCULPTMAGE118…) ; après SQL direct, rechargement du World ;
   - **élément absent du décor** (« Unable to add element ») → vérifier la carte, puis que l'élément existe dans le client (`client/d2p.py`). Les banques de Bonta et Brâkmar ont été câblées par un seed au démarrage : `Managers/Maps/OneAirBankDoors.cs` est le modèle à suivre pour un bâtiment orphelin.
4. **Preuve** : cliquer, vérifier carte et cellule d'arrivée, refaire `.doors` : `[1 activé(s)]`.

## Pièges connus
- **Étoile de sortie au sol** (type `POINT_OUT_AN_EXIT`, ligne `(marchable) STATÉ`, souvent `0 activé / 1 désactivé`) : on la franchit **en marchant**, pas en cliquant. **Ne jamais poser un `.sun` dessus** : ça casse le mécanisme. Correction en base + rechargement, à confier à Claude ou à faire avec Nykaro.
- **ALT-048** (1er septembre 2026) : un `sun` correct en base, « Sun added » à la commande, et pourtant une arrivée **dont la cellule change à chaque essai** sur une carte du même point du monde. Cause : le squelette (`BonesId`) de l'élément était inscrit dans `havenbag_interactives` avec le type `exit`, et `OneAirHavenBagPatch.HandleTeleportInteraction` sortait du bâtiment sans lire la destination. Corrigé (une destination explicite prime), mais la signature reste à connaître : `SELECT * FROM havenbag_interactives WHERE BonesId = <bones>;`
- Une cellule **bloquée** peut porter une porte (banques) ; une cellule **non marchable** peut recevoir un PNJ avec `.mvnpccell`.
- Sur le serveur de référence (Otopia, Retrozia, Arcadia) Nykaro n'est pas admin : `.doors` n'y marche pas, seul le sniffeur donne l'information.

## Références
- Fiches : ALT-046 (trousseau, entrée de donjon), ALT-048, DOF-056 ; journaux `2026-08-31.html`, `2026-09-02.html`.
- Sessions : arène de Brâkmar (30-31 août), arbre Hakam (1er septembre), ateliers de forgemagie de Bonta et Brâkmar (23-24 août).
- Code : `ChatCommands.AddSunCommand`, `OneAirChatCommands.OneAirElementsCommand` (`.doors`), `MapsManager.AddInteractiveSkill`, `OneAirDualSkills`, `OneAirBankDoors`, `OneAirSufokiaDoors`, `OneAirArenaFixes`, `OneAirHavenBagPatch`.
