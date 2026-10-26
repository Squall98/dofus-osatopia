<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:46 a partir du squelette de Servers/Giny.World/Managers/Maps,Servers/Giny.World/Records/Maps (30 fichiers) ; relue par Claude avant usage -->

# Module : cartes-et-interactifs

## Rôle en une phrase

Gère l'instanciation des maps, la résolution des éléments interactifs (soleils, portes, zaaps, récoltes), le spawn des PNJ et les corrections Alteria spécifiques (banques, arènes, Sufokia, poses PNJ).

## Fichiers clés

| Chemin | Rôle |
|--------|------|
| `Managers/Maps/Instances/MapInstance.cs` | Instance live d'une map : entités, combats, cellules, éléments interactifs |
| `Records/Maps/MapRecord.cs` | Données statiques (cellules, obstacles, InteractiveElementRecord) |
| `Managers/Maps/MapsManager.cs` | Singleton qui crée les instances au boot et gère les bords de map |
| `Managers/Maps/Elements/MapInteractiveElement.cs` | Résolution de la skill d'un élément interactif |
| `Managers/Maps/Elements/MapStatedElement.cs` | Logique état Collect/Grow (soleils, récoltables) |
| `Managers/Maps/Teleporters/TeleportersManager.cs` | Enregistrement et résolution des téléporteurs/zaaps |
| `Managers/Maps/Npcs/NpcsManager.cs` | Spawn, déplacement, actions PNJ |
| `Managers/Maps/Paths/Pathfinding.cs` | A* sur grille pour le déplacement |
| `Records/Maps/InteractiveSkillRecord.cs` | Définition des skills attachées aux éléments |
| `Records/Maps/DungeonRecord.cs` | Chaînage des maps de donjon (entrance → exit) |

## Points d'entrée

- **`MapsManager.CreateInstances`** — boot, priorité FourthPass.
- **`MapInstance.UseInteractive(character, elemId, skillInstanceUid)`** — appelé quand un joueur clique sur un élément.
- **`NpcsManager.HandleNpcAction`** — routage vers `NpcActions` (BUYSELL, TALK, EXCHANGE, BUY2).
- **`TeleportersManager.Intialize`** — boot, SixthPath ; enregistrement des destinations.
- **`OneAirBankDoors.OnCellReached`** — hook déclenché à l'arrivée sur une cellule.
- **`OneAirDualSkills.TryUse`** — intercepte la résolution de skill avant `MapInteractiveElement`.

## Tables et données touchées

`maps` (7889), `map_positions`, `map_scroll_actions`, `map_references`, `interactive_skills` (19139), `waypoints`, `known_zaaps`, `areas`, `subareas`, `dungeons`, `skills` (visible via `[Table("skills")]` sur `SkillRecord`).

## Fichiers OneAir (couche Osatopia/Alteria)

| Fichier | Rôle |
|---------|------|
| `OneAirNpcPoses.cs` | Écrase les positions de spawn PNJ (pin/unpin par spawnId) |
| `OneAirArenaFixes.cs` | Corrections de placement des arènes (ThirdPass) |
| `OneAirBankDoors.cs` | Assure la présence des portes de banque sur les maps concernées |
| `OneAirDualSkills.cs` | Permet une deuxième skill sur un même élément (ex. soleil + récolte) |
| `OneAirGuildChestInteractives.cs` | Ajoute les coffres de guilde manquants |
| `OneAirPlacementFixes.cs` | Corrections génériques de placement (ThirdPass) |
| `OneAirSufokiaDoors.cs` | Spécifique aux portes Sufokia |

## Ce qu'il faut savoir pour déboguer ici

- **Interception dual skill** : `OneAirDualSkills.TryUse` court-circuite la résolution normale ; si un élément ne répond pas, vérifier s'il est listé dans `GetSecondaries` avant de chercher dans `MapInteractiveElement`.
- **États de récolte** : `MapStatedElement.Collect()` / `Grow()` dépendent du champ `StatedElementState` ; un soleil bloqué = état non ramené à `Collect`.
- **Poses PNJ** : `OneAirNpcPoses.IsPinned` override la position ; si un PNJ apparaît au mauvais endroit, checker d'abord le pin, puis `NpcsManager.AddNpc`.
- **Bords de map** : `MapsManager.FindNearMapBorder` + `MapScrollActionRecord` ; un bug de téléportation au bord = vérifier les 4 `*MapId` dans `map_scroll_actions`.
- **Bugs référencés** : ALT-006, ALT-046, ALT-048 — consulter `alterya-doc/suivi/BUGS.md` avant de modifier la logique de doors/arenas.
- **Pathfinding** : `Pathfinding.FindPath` utilise A* avec `SortedNodeList.AddDichotomic` ; une boucle infinie = heuristique mal initialisée (`SetHeuristic`).

## Commandes de chat exposées

Aucune directive `[ChatCommand]` visible dans le squelette fourni.
