# Carte des modules du serveur Alteria (Dofus 2.69, émulateur Giny + couche OneAir)

*Relevé du 5 septembre 2026. Racine du code : `D:\Dofus Osatopia\serveur-alteria\oneair\server\giny\Sources\`.
Les fiches détaillées sont dans `modules/` (rédigées par l'IA locale à partir du squelette du code, relues).
Les tables sont dans `TABLES-ET-RECORDS.md`, les commandes dans `COMMANDES.md`, les procédures dans `recettes/`.*

## Vue d'ensemble

| Projet | Fichiers .cs | Rôle |
|---|---:|---|
| `Giny.Core` | 58 | socle : réseau, journaux, pool, temps, commandes |
| `Giny.ORM` | 24 | l'ORM maison : `[Table]`, `[Primary]`, `[Update]` ; chaque propriété publique d'un record devient une colonne |
| `Giny.IO` | 359 | lecture des fichiers du client : d2o (299 classes générées), d2p, dlm (cartes), ele, swl |
| `Giny.Protocol` | 1 706 | le protocole 2.69 : 1 182 messages et 354 types **générés**, plus `Custom/` (énumérations maison) et `IPC/` |
| `Servers/Giny.Auth` | 25 | authentification, liste des serveurs, liste blanche bêta, version du client |
| `Servers/Giny.World` | 773 | le jeu : 624 managers, 84 records, 39 handlers |

Convention : tout ce qui est ajouté par l'équipe porte le préfixe **`OneAir`** (178 fichiers `OneAir*.cs` dans le World, 92 fichiers `.bak-*` à côté : **les ignorer**). Le code Giny d'origine est vendoré (`UPSTREAM.md`). Les tables maison n'ont pas de préfixe, sauf les plus récentes (`oneair_*`).

## Giny.World, module par module

| Fiche | Dossiers | Fichiers | Tables principales | Recettes | Fiches ALT/DOF |
|---|---|---:|---|---|---|
| `combat-moteur` | `Managers/Fights` (cœur) | 304 au total | en mémoire ; `challenges` | 06, 08 | ALT-002, ALT-027, ALT-044, DOF-013 |
| `combat-cast-et-effets-de-sort` | `Managers/Fights/Cast`, `Managers/Effects` | 24 + Cast | `spells`, `spell_levels`, `spell_states`, `spell_variants`, `effects` | 08 | ALT-030 à ALT-033, ALT-039 |
| `combat-lecteurs-d-effets` | `Managers/Fights/Effects` (Buffs, Damages, Movements, Marks, Debuffs, Summons, Cast, Other…) | 147 | `spells`, `spell_states`, `effects` — les **362 lecteurs** `[SpellEffectHandler]` | 04, 08 | ALT-024, ALT-034, ALT-035, ALT-040 à ALT-043 |
| `combat-buffs-et-etats` | `Managers/Fights/Buffs` | — | `spell_states` | 08 | ALT-035, ALT-040, ALT-041, ALT-042 |
| `combat-ia-et-challenges` | `Managers/Fights/AI`, `Managers/Fights/Challenges` | — | `challenges` (738) | 05, 08 | ALT-044, DOF-016, DOF-031, DOF-045 |
| `alteres-coeur` | `Managers/Alteres`, `Records/Alteres` | 39 | `alteres_templates` (301), `characters_alteres`, `characters_alteres_deck`, `alteres_breeding`, `alteres_evolutions`, `alteres_zones` | 08 | ALT-016, ALT-019, ALT-020, ALT-036 |
| `alteres-import-et-sorts` | `Managers/Alteres` (imports O1/O2, états, passifs) | — | `spells`, `spell_states` | 08 | ALT-030, ALT-032, ALT-033, ALT-039 |
| `alteres-monde-et-progression` | `Managers/Alteres` (hub, saison, songes, reliques, Osatons), `Managers/Alterations` | — | `oneair_season`, `oneair_songes`, `oneair_reliques`, `alterations`, `character_alterations`, `starter_choice` | — | ALT-029 |
| `criteres` | `Managers/Criterions` | 36 | — | 03, 05 | — |
| `objets` | `Managers/Items`, `Records/Items` | 24 | `items` (19 714), `character_items`, `item_sets`, `weapons`, `initial_items` | 04, 07 | ALT-005, ALT-010, DOF-020, DOF-024 |
| `entites-personnages-monstres-pnj` | `Managers/Entities`, `Managers/Monsters`, `Managers/Npcs` | 22 + 3 + 1 | `characters`, `monsters`, `monster_spawns`, `npcs`, `npc_spawns`, `npc_actions`, `npc_replies`, `npc_manual_poses` | 03, 06 | ALT-004, ALT-007, ALT-009, ALT-045 |
| `cartes-et-interactifs` | `Managers/Maps`, `Records/Maps` | 20 | `maps`, `map_positions`, `map_scroll_actions`, `interactive_skills` (19 139), `waypoints`, `subareas` | 01, 02 | ALT-006, ALT-046, ALT-048 |
| `echanges-boutiques-hdv` | `Managers/Exchanges`, `Managers/Bidshops` | 18 + 3 | `bidshops`, `bidshop_items`, `recipes` | — | ALT-023, DOF-064, DOF-081 |
| `quetes` | `Managers/Quests`, `Records/Quests` | 14 | `quests` (1 937), `quest_steps`, `quest_objectives` (15 477) | — | ALT-011, ALT-012, DOF-034 |
| `stats-et-formules` | `Managers/Stats`, `Managers/Formulas`, `Managers/Experiences` | 13 + 5 + 1 | `experiences`, `breeds` | 06 | DOF-009, DOF-052 |
| `dialogues-pnj` | `Managers/Dialogs` | 13 | `npc_replies`, `npc_actions` | 03, 05 | ALT-004 |
| `donjons` | `Managers/Dungeons` | 10 | `dungeons` (124), `dungeon_progress`, `dungeon_keyring` | 05 | ALT-014, ALT-046 |
| `raccourcis-et-presets` | `Managers/Shortcuts`, `Managers/OneAir` | 9 + 1 | `character_presets` | — | — |
| `pont-web-et-audit` | `Managers/Web`, `Web`, `Api` | 7 + 4 + 3 | `actions`, `unhandled_log`, `staff_rights`, `oneair_settings` | 04, 06 | ALT-025, ALT-037, ALT-047 |
| `metiers-et-ateliers` | `Managers/Jobs` | 6 | `recipes` (4 566), `skills` | 02 | — |
| `social-guildes-alliances` | `Managers/Guilds`, `Managers/Alliances`, `Managers/Social`, `Managers/Parties` | 6 + 3 + 1 + 3 | `guilds`, `guild_chest_items`, `oneair_guild_*`, `oneair_percos`, `friends_book` | — | — |
| `commandes-de-chat` | `Managers/Chat` | 6 | `command_catalog` (220) | toutes | ALT-013, ALT-019 |
| `succes` | `Managers/Achievements` | 5 | `achievements` (4 062), `achievement_objectives`, `achievement_rewards` | 05 | ALT-016 |
| `classes-et-sorts-de-classe` | `Managers/Breeds`, `Managers/Spells` | 4 + 2 | `breeds`, `spells` | 08 | ALT-021, ALT-022 |
| `beta` | `Managers/Beta` | 4 | `beta_whitelist` (auth) | — | — |
| `havre-sac` | `Managers/HavenBag` | 3 | `havenbag_*`, `oneair_pen_level` | 02, 06 | ALT-001, DOF-053, DOF-058 |
| `gestionnaires-reseau` | `Handlers` (Roleplay 27, OneAir 5, Fights 2, Approach 2), `Network` | 39 + 5 | — | 04, 06 | ALT-003, ALT-008 |

Managers non couverts par une fiche (petits) : `Generic` (5), `Scripting` (1, les commandes `.csx` rechargeables), `Regen` (1), `Hardcore` (1), `Events` (1), `Skills` (1), `Modules` (4), `Logging` (1).

## Hors du World

| Fiche | Dossiers | Rôle |
|---|---|---|
| `auth` | `Servers/Giny.Auth` | connexion, `accounts` (mots de passe en clair : ne jamais exporter), liste blanche bêta, version du client |
| `protocole` | `Giny.Protocol/Custom`, `IPC` | énumérations maison (`EffectsEnum` : piège de namespace), messagerie auth↔world |
| `lecture-des-donnees-client-d2o` | `Giny.IO/D2O`, `D2P`, `DLM`, `ELE` | comment le serveur lit le client ; outils Python équivalents dans `oneair/client/` (`d2o.py`, `d2p.py`, `analyser-map.py`) |
| `socle-core-et-orm` | `Giny.Core`, `Giny.ORM` | l'ORM et ses pièges (un seul `[Primary]`, pas de propriété publique en trop) |

Et, en dehors de `giny/` :

| Composant | Où | Langage | Ce qu'il faut savoir |
|---|---|---|---|
| Site public et panel admin | `server/web/` | Go, `go:embed` (pas de rechargement à chaud) | `/admin`, `/admin#unhandled`, APIs `/api/*`, distribution du client |
| Site React | `client-web/` (source chez Gueks, `dist/` sur la VM dans `/opt/oneair/spa/`) | TypeScript | modifié via le dépôt Git de Gueks depuis le 1er septembre |
| Client | `client/` | SWF patché (`patch-swf.py`), launcher WPF, `zaap-server` Go | tout patch client = signature du manifeste (clé obtenue le 21 août) |
| Commandes scriptées | `commands/*.csx` (12 : `betaheal`, `poutch`, `carte`, `panneau`, `viderinv`…) | C# script | rechargées par `.reloadcmds` sans recompiler |
| Scripts d'exploitation | `scripts/` | bash | `reload-now.sh`, `save-world.sh`, `retest.sh`, `create-account.sh`, `restore-backup.sh` |
| Données Osatopia | `server/init-sql/osatopia-data/o2/*.json` | JSON | source des sorts, effets et porteurs d'Osatopia 2 |

## Comment s'en servir
1. Un ticket arrive : trouver la **recette** (par symptôme) avant le module.
2. La recette renvoie aux tables (`TABLES-ET-RECORDS.md`), aux commandes (`COMMANDES.md`) et à une ou deux fiches de module.
3. La fiche de module dit où entrer dans le code et quels pièges le code contient.
4. Les fiches de bug (`alterya-doc/suivi/BUGS.md`) donnent l'exemple résolu le plus proche.
