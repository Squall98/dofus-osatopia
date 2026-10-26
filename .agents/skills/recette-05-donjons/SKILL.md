---
name: recette-05-donjons
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes : Le PNJ d'entrée ne propose pas « Entrer », ou laisse entrer sans clé, ou propose « Reprendre » alors que le donjon est fini. ; Une salle est vide, ou pleine alors qu'elle devrait être vide (salle de choix du Clos des Blops), ou le boss manque, ou « on se tape deux fois le boss ». ; Les salles s'enchaînent dans le désordre (Meulou, septembre 2026). ; Le joueur qui a fini le donjon reste enfermé (PNJ de sortie sans réplique). ; « Combat impossible sur cette carte » dans une salle. ; L'entrée par objet (Œuf de Larve Dorée, 7423, Donjon des Larves) ne fait rien — ouvert. Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 05 — Donjons : entrée, clé, reprise, salles, boss, sortie

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\05-donjons.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : donjons et progression. Fréquence : élevée depuis la bêta. Difficulté pour l'IA locale : moyenne (beaucoup de données, peu de code).*

## Symptômes reconnaissables
- Le PNJ d'entrée ne propose pas « Entrer », ou laisse entrer sans clé, ou propose **« Reprendre » alors que le donjon est fini**.
- Une salle est vide, ou pleine alors qu'elle devrait être vide (salle de choix du Clos des Blops), ou le boss manque, ou **« on se tape deux fois le boss »**.
- Les salles s'enchaînent dans le désordre (Meulou, septembre 2026).
- Le joueur qui a fini le donjon **reste enfermé** (PNJ de sortie sans réplique).
- « Combat impossible sur cette carte » dans une salle.
- L'entrée par objet (Œuf de Larve Dorée, 7423, Donjon des Larves) ne fait rien — **ouvert**.

## Les données
| Table / fichier | Rôle |
|---|---|
| `dungeons` (124) | `Id`, `Name`, `EntranceMapId`, `ExitMapId`, `Rooms` (liste des salles), niveau |
| `map_positions.Name` | le nom des salles (« Première salle », « X - Sortie ») : l'ordre de progression se lit ici |
| `dungeon_progress` | `CharacterId`, `DungeonId`, `LastRoomMapId`, `UpdatedAt` : la salle où reprendre |
| `dungeon_keyring` | l'état du trousseau (objet 10207) : recharge de 24 h par donjon |
| `monster_spawns` | le pool officiel de monstres par sous-zone, utilisé pour peupler les salles vides |
| `npc_replies` | les répliques d'entrée (`RemoveItem` + `Teleport`, critère `PO=<clé>`) et de sortie |
| `Managers/Dungeons/OneAirDungeonResumeData.cs` | carte d'entrée → donjon, template du PNJ, ids des répliques Entrer / Reprendre / Sortir (généré depuis les d2o) |
| `Managers/Dungeons/OneAirDungeonExitData.cs` | répliques de sortie générées par `client/build-dungeon-exits.py` (81 posées, marqueur `Param3 = OneAirExitSeed`) |

## Ce qui tourne au démarrage (tout est en mémoire, les lignes `dungeons` ne sont jamais réécrites)
- `OneAirDungeonFixes` (troisième passe) : répare 3 `ExitMapId` morts, réaligne les salles des donjons 42 et 43 (`RoomRealignments`), **peuple les salles vides** depuis le pool de la sous-zone (tirage déterministe, 4 à 8 monstres, jamais la salle « … - Sortie »), pose le boss (`DungeonBosses`, à compléter à la main : 17 donjons sans boss identifiable), `EnsureBossInLastRoom`, et `FixBranchingDungeons` pour le Clos des Blops (`BlopRoomsToEmpty`, `NextRoomOverride`).
- `OneAirDungeonResume.EnsureEntranceNpcs` : remet le **vrai template vanilla** du gardien (le client filtre les répliques par template).
- `OneAirDungeonExits.Ensure` : seed idempotent des répliques de sortie, destination `dungeons.EntranceMapId`.
- `OneAirDungeonKeys` : « Donner la clé et entrer » exige et consomme la clé (120 donjons sur 124 ; 4 sans clé, c'est voulu : 24, 31, 33, 96).

## Étapes selon le symptôme
1. **Identifier le donjon** : `SELECT Id, Name, EntranceMapId, ExitMapId, Rooms FROM dungeons WHERE Name LIKE '%…%';` puis les noms des salles : `SELECT Id, Name FROM map_positions WHERE Id IN (<Rooms>);`
2. **« Reprendre » après la fin** : `SELECT * FROM dungeon_progress WHERE CharacterId = <id>;` La progression doit être **purgée à l'entrée sur `ExitMapId`** (et conservée après une défaite). Si elle reste : regarder `OneAirDungeonCompletion.OnEnterMap` et `OneAirDungeonResume.ClearProgress`, et vérifier que la carte de fin est bien reconnue comme la sortie (`ExitMapId` désigne 7 fois la salle interne, 114 fois la carte extérieure). Pour un test : vider la progression **d'un personnage** avec `DELETE … WHERE CharacterId = …` après OK de Nykaro.
3. **Entrée sans clé ou clé non consommée** : `SELECT * FROM npc_replies WHERE NpcSpawnId = <spawn du gardien>;` la réplique d'entrée doit porter `Criteria = PO=<clé>` et deux lignes (`RemoveItem`, `Teleport`). Le trousseau ajoute sa réplique **dynamiquement** (`OneAirKeyring`, pas en base) ; `.trousseau` remet ses donjons à disponible.
4. **Salle vide, boss absent, boss en double** : lire `OneAirDungeonFixes` (`FillEmptyDungeons`, `DungeonBosses`, `EnsureBossInLastRoom`). Un boss n'est ajouté que s'il est **officiel et identifié** ; sinon on laisse le pool. Un donjon à embranchement (choix par PNJ) est invisible au moteur linéaire : signature = plusieurs salles « boss » enchaînées par `GetNextMapId`.
5. **Salles dans le désordre** : comparer `Rooms` à l'ordre de `map_positions.Name`. Ne réaligner que si la donnée pointe dans le vide (62 donjons divergent du client et fonctionnent : on n'y touche pas).
6. **Enfermé à la fin** : `npc_replies` du PNJ de la salle « … - Sortie ». La réplique doit venir des `dialogReplies` du template dans `Npcs.d2o` (le client n'affiche rien d'autre). Régénérer `OneAirDungeonExitData` avec `client/build-dungeon-exits.py` si un cas manque.
7. **« Combat impossible sur cette carte »** : la carte n'est pas reconnue comme salle (`IsDungeonMap`/`MonsterRoom` nuls) ou n'a pas de placements de combat (`OneAirPlacementFixes` : le dump 2.68 est faux partout).
8. **Preuve** : `.gotomap <EntranceMapId>`, parler au gardien, entrer avec la clé, `.nuke` pour traverser chaque salle par le vrai chemin de mort (butin, XP, écran de fin), reparler au gardien à la sortie : il ne doit plus proposer « Reprendre ». Donner ces commandes à Nykaro.

## Pièges connus
- Avant de seeder un `MessageId` ou un `ReplyId` : vérifier qu'il figure dans le template (`client/d2o.py`). Même règle pour les effigies de boss.
- Le donjon 42 (Garde-manger du Rat Blanc) n'a pas d'entrée dans les d2o 2.69 : accès par `.gotomap 218628096`. Le 24 (Gelaxième) s'ouvre par succès chez Ankama. Le 33 (Larves) n'a pas de vrai gardien posé.
- Le respawn des monstres en donjon a été rendu instantané le 23 août (`OneAirDungeonRespawn`) ; les succès de donjon et l'affichage des challenges sont dans la fiche « combat-ia-et-challenges » et la section « Succès de donjon » de `oneair/CLAUDE.md`.
- Un compte de bêta-testeur peut valider à ta place : dire quoi vérifier (chaque salle, chaque boss, le « Reprendre » après la fin).

## Références
- `oneair/CLAUDE.md` : « Reprise de donjon », « Rattrapage des données de donjon », « La sortie des donjons », « Les clefs de donjon », « Clos des Blops ».
- Fiches : ALT-014 (fausse alerte sur « Reprendre »), ALT-046 (trousseau), DOF-025 ; journaux `2026-08-20.html` (14 donjons sans boss), `2026-09-03.html` (quatre donjons qui bouclaient) ; lots `transfert/4-donjons-boss`, `sortie-donjons`, `trousseau`, `blop-resume`, `clos-des-blops`, `dragon-cochon`.
- Sessions des 3 et 4 septembre : reprise après la fin, Blop salles 5 et 6, Dragon Cochon salle 11, Larves, Meulou.
