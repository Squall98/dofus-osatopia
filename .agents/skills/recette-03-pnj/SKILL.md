---
name: recette-03-pnj
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes : Au clic : « No (TALK) action linked to this npc...(<spawnId>) » ou « No (BUYSELL) action… ». ; Dans le chat : « Multiple actions (TALK) for npc N » (le serveur en prend une au hasard). ; Le PNJ est visible mais pas cliquable, ou invisible. ; Le PNJ est au mauvais endroit, revient à sa place après un redémarrage, ou existe en double (deux banquiers empilés). Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 03 — PNJ muet, mal placé, manquant ou en double

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\03-pnj.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : câblage du monde. Fréquence : élevée. Difficulté pour l'IA locale : faible.*

## Symptômes reconnaissables
- Au clic : **« No (TALK) action linked to this npc...(<spawnId>) »** ou « No (BUYSELL) action… ».
- Dans le chat : **« Multiple actions (TALK) for npc N »** (le serveur en prend une au hasard).
- Le PNJ est visible mais **pas cliquable**, ou invisible.
- Le PNJ est au mauvais endroit, revient à sa place après un redémarrage, ou existe en double (deux banquiers empilés).

## Les tables
| Table | Rôle | Colonnes utiles |
|---|---|---|
| `npcs` (5 933) | les templates (nom, look) | `Id`, `Name` |
| `npc_spawns` (3 461) | les poses : quel template, quelle carte, quelle cellule | `Id` (= spawnId), `TemplateId`, `MapId`, `CellId`, `Direction` |
| `npc_actions` (3 692) | ce qu'on peut faire avec un spawn | `NpcSpawnId`, `Action` (TALK, BUYSELL, BUY2…), `Param1..3`, `Criteria` |
| `npc_replies` (1 175) | les lignes de dialogue et leurs effets | `NpcSpawnId`, `MessageId`, `ReplyId`, `ActionIdentifier` (Teleport, RemoveItem…), `Param1..3`, `Criteria` |
| `npc_manual_poses` | les poses **fixées à la main** par `.mvnpc` | ids de spawn |

## Les commandes (administrateur)
- `.npclist` : les PNJ de la carte avec spawnId, template, cellule.
- `.mvnpc <spawnId>` : pose le PNJ sur ta cellule, dans ta direction, écrit en base **et fixe la pose** (elle survit au démarrage). `.unpinnpc <spawnId>` rend la main au code.
- `.mvnpccell <spawnId> <cellId>` : pose sur une cellule précise, même non marchable (derrière un comptoir). La cellule se repère avec `client/analyser-map.py <mapId>` (carte SVG numérotée) ou avec le cartographe.
- `.addnpc <templateId>` : pose un nouveau spawn là où tu es. `.addnpcshop <templateId> <itemType>` : avec une boutique.
- `.rmnpc` : suppression, **geste de Nykaro en jeu** (jamais par l'IA).

## Étapes selon le symptôme
1. **Muet (« No (TALK) action… »)**
   - `SELECT * FROM npc_actions WHERE NpcSpawnId = <spawnId>;` puis `SELECT * FROM npc_replies WHERE NpcSpawnId = <spawnId>;`
   - Pas d'action TALK : en ajouter une (`Action = 'TALK'`, `Param1` = messageId) et ses réponses. **Règle absolue** : le `MessageId` et chaque `ReplyId` doivent figurer dans `dialogMessages` / `dialogReplies` du template dans `Npcs.d2o` du client, sinon le client n'affiche rien (vérification en trente lignes avec `client/d2o.py`).
   - PNJ purement marchand cliqué « Parler » : depuis août 2026 le serveur ouvre sa boutique tout seul ; l'inverse aussi (BUY2 sans catalogue ouvre le dialogue). Si le message apparaît quand même, l'action manque vraiment.
   - Entrée de donjon muette : recette 05.
2. **Plusieurs actions TALK** : garder **une seule** action TALK sans critère par spawn (`DedupeAmbiguousTalks` le fait au démarrage pour les cas connus). Supprimer les autres = `DELETE` avec OK de Nykaro.
3. **Visible mais pas cliquable** : le template n'existe pas dans `Npcs.d2o` du client 2.69. Réutiliser un template vanilla neutre (660, Soukawa) ou un template existant au bon rôle. Un template ajouté seulement en base ne sera jamais cliquable.
4. **Mal placé** : `.mvnpc` ou `.mvnpccell`. Pourquoi il revenait : huit modules OneAir posent leurs PNJ par `OneAirStarterNpcs.SpawnIfMissing(templateId, mapId, cell)` et recalent la cellule au démarrage ; le registre `npc_manual_poses` fait gagner la pose manuelle. Sur les 3 074 PNJ posés au centre de leur carte (ALT-045) : les sources d'emplacement officiel sont épuisées, ne pas relancer une recherche, placer à la main au fil des retours.
5. **En double** : `SELECT TemplateId, MapId, COUNT(*) FROM npc_spawns GROUP BY TemplateId, MapId HAVING COUNT(*) > 1;` puis `.npclist` sur la carte et `.rmnpc` par Nykaro. Attention aux nettoyages au démarrage qui supprimaient des PNJ légitimes (ALT-007, DOF-083).
6. **Manquant** : `.addnpc` pour un cas isolé ; pour un PNJ qui doit exister sur toute installation, un seed dans un fichier `OneAir*Npcs.cs` sur le modèle de `OneAirStarterNpcs.SpawnIfMissing`.

## Preuve
Cliquer : le dialogue ou la boutique s'ouvre ; `.npclist` montre la cellule ; redémarrer le World local et revérifier la pose.

## Pièges connus
- Le joueur ne voit jamais `spawnId` : il colle « Id: 523031 Cell:338 Bones:-1 Gfx:44035 » (élément) ou le nom du PNJ. Toujours repasser par `.npclist`.
- Un PNJ « custom » ajouté par Gueks peut être muet volontairement (Jean Balle, banquiers d'Astrub) : lire `oneair/CLAUDE.md`, section « Un PNJ ne doit avoir QU'UNE action TALK ».
- `npc_spawns_avant_20260823` est une **sauvegarde** de la table avant le replacement du 23 août : ne pas la confondre avec la table vivante.

## Références
- Fiches : ALT-004, ALT-007, ALT-009, ALT-045, DOF-021, DOF-023, DOF-080.
- Code : `Managers/Entities/Npcs/Npc.cs` (`InteractWith`), `Managers/Maps/Npcs/NpcsManager.cs` (`MoveNpc`), `Managers/Maps/Npcs/OneAirNpcPoses.cs`, `Managers/Alteres/OneAirStarterNpcs.cs`, `Managers/Npcs/OneAirBankNpcs.cs`.
- Journal des non-gérés : catégorie `npc_action` (recette 04).
