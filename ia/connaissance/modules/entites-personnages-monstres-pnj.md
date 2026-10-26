<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:45 a partir du squelette de Servers/Giny.World/Managers/Entities,Servers/Giny.World/Managers/Monsters,Servers/Giny.World/Managers/Npcs (26 fichiers) ; relue par Claude avant usage -->

# Module : entites-personnages-monstres-pnj

## Role en une phrase
Gestion du cycle de vie des entités du monde (personnages, groupes de monstres, PNJ) : création, spawn, interaction, combat et options cosmétiques.

## Fichiers cles

| Fichier | Rôle |
|---------|------|
| `Managers/Entities/Characters/Character.cs` | Classe principale du joueur : kamas, quêtes, sorts, échanges, dialogues, déplacement |
| `Managers/Entities/Characters/CharacterManager.cs` | Singleton de création/suppression de personnage avec validation |
| `Managers/Entities/Monsters/MonstersManager.cs` | Singleton de spawn des groupes (aléatoire, statique, donjon) |
| `Managers/Entities/Monsters/MonsterGroup.cs` | Base des groupes : aggro, promotion leader OneAir, création de fighters |
| `Managers/Entities/Monsters/ModularMonsterGroup.cs` | Groupe dynamique adapté au niveau du joueur |
| `Managers/Entities/Npcs/Npc.cs` | PNJ : dialogue, actions, interaction |
| `Managers/Entities/Look/ServerEntityLook.cs` | Représentation serveur du look (os, skins, couleurs, sous-entités) |
| `Managers/Entities/Characters/HumanOptions/HumanOptionsManager.cs` | Singleton qui fabrique les options (titre, guilde, ornement) |
| `Managers/Entities/Entity.cs` | Classe abstraite commune : cell, direction, refresh look/actor |

## Points d'entree

- `CharacterManager.CanCreateCharacter` / `CreateCharacter` — pipeline de création
- `MonstersManager.SpawnMonsterGroups` — appelé au chargement de chaque map
- `MonstersManager.SpawnStaticMonsters` — spawn fixe via `monster_static_spawns`
- `Npc.InteractWith` / `ContinueDialoging` — déclenchés par les messages réseau du client
- `HumanOptionsManager` — interrogé par `Character.CreateHumanOptions`
- `MonsterGroup.CreateFighters` — appelé par le système de combat au démarrage d'un PVM

## Tables et donnees touchees

`characters`, `monsters`, `monster_spawns`, `monster_static_spawns`, `npcs`, `npc_spawns`, `npc_actions`, `npc_replies`, `npc_manual_poses`

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

- **OneAirDropFixes.cs** — corrige les tables de drops héritées de Giny vanilla
- **OneAirDofusDrops.cs** — définit les drops de Dofus par saison/tier
- **OneAirTemporisDrops.cs** — drops spécifiques de la saison Temporis
- **OneAirSeasonalSpawns.cs** — filtre les spawn par saison active (`Keep`)
- **OneAirBankNpcs.cs** — garantit la présence des replies bancaires dans `npc_replies`
- **MonsterGroup.OneAirPromoteLeader** — promotion du monstre leader (bonus de grade/drops)

## Ce qu'il faut savoir pour deboguer ici

- Les bugs ALT-004, ALT-007 et ALT-009 touchent les drops : vérifier `OneAirDropFixes` et les tables `monsters` pour les champs de drop override.
- `Character.CanRequestFight` contient une vérification de cellule annotée « pokefus, companions » : si un combat refuse injustement, inspecter la cellule partagée.
- `MonstersManager.GetAdaptativeGrade` détermine le grade effectif ; un grade mal calculé fausse les drops (DOF-021, DOF-023).
- `Npc.ContinueDialoging` dépend de `npc_replies` : une ID manquante ou un message-id incohérent provoque un dialogue bloqué (ALT-045).
- `ServerEntityLook.Rescale` utilise `[CustomDeserialize]`/`[CustomSerialize]` : un désérialisation corrompue casse l'affichage sans erreur serveur.
- Les classes `OneAir*` s'initialisent via `[StartupInvoke(..., FifthPass)]` : si un fichier de config est absent, le serveur démarre mais les drops reviennent à vanilla (DOF-080).

## Commandes de chat exposees

Aucune annotation `[ChatCommand]` visible dans le squelette fourni. A verifier dans les dossiers handlers non inclus ici.
