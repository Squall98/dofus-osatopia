<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:47 a partir du squelette de Servers/Giny.World/Managers/Quests,Servers/Giny.World/Records/Quests (21 fichiers) ; relue par Claude avant usage -->

# Module : quetes

## Role en une phrase

Gestion du cycle de vie des quêtes (déclenchement, étapes, objectifs, récompenses) et hébergement des mécaniques OneAir custom (portes, ferrys, chaines d'objets, NPCs de ligue/Otomai).

## Fichiers cles

| Fichier | Rôle |
|---|---|
| `Managers/Quests/QuestManager.cs` | Singleton central : création de `CharacterQuestRecord`, dialogue NPC, application des récompenses |
| `Records/Quests/QuestRecord.cs` | Mapping table `quests` ; chargement au startup (priorité SixthPath) |
| `Records/Quests/QuestStepRecord.cs` | Mapping table `quest_steps` ; agrège objectifs et récompenses par étape |
| `Records/Quests/QuestObjectiveRecord.cs` | Mapping table `quest_objectives` ; paramètres blob (NPC, cartes, coords) |
| `Records/Quests/QuestStepRewardRecord.cs` | Mapping table `quest_step_rewards` ; kamas, XP, items, métiers, titres |
| `Records/Quests/CharacterQuestRecord.cs` | État joueur : liste d'objectifs, méthodes `Finished()`, `NextStep()`, `Available()` |
| `Managers/Quests/OneAirQuestLine.cs` | Orchestrateur OneAir : connect, quest start/finish, marqueurs NPC, récompenses guide |
| `Managers/Quests/OneAirQuestNpcs.cs` | Handlers `OneAirQuestObjective` et `OneAirQuestFight` (actions génériques sur NPC) |
| `Managers/Quests/OneAirQuestChainKit.cs` | Utilitaire interne : classe `ChainStep` pour les enchaînements multi-objectifs |
| `Managers/Quests/OneAirAstrubDoors.cs` | Portes d'Astrub déclenchées au passage de case (`OnCellReached`) |

## Points d'entree

- **QuestManager.OnNpcTalk** — appelé lors de chaque dialogue NPC, lance/débloque des quêtes.
- **OneAirQuestLine.OnCharacterConnected** — point d'entrée au login, rafraîchit les marqueurs.
- **OneAirQuestLine.OnQuestStarted / OnQuestFinished** — hooks post-création et post-clôture.
- **GenericActionHandler** (`OneAirQuestObjective`, `OneAirQuestFight`, `OneAirFerry`, `OneAirBridgeAnswer`) — actions clic-NPC custom.
- **OneAirAstrubDoors.OnCellReached** — déclenchement par déplacement.

## Tables et donnees touchees

- `quests` (1937 lignes) — définition statique des quêtes.
- `quest_steps` — étapes, niveau optimal, durée.
- `quest_objectives` (15477 lignes) — objectifs typés, paramètres blob.
- `quest_step_rewards` — ratios kamas/XP, items, métiers, titres.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

- **OneAirQuestLine** — cœur logique : détection de starter, refresh marqueurs, récompenses guide, free-form objectives.
- **OneAirQuestNpcs** — bridge entre les NPCs et les actions génériques (objectif / combat).
- **OneAirQuestChainKit** — structure `ChainStep` pour séquencer plusieurs étapes dans un même NPC.
- **OneAirAstrubDoors / OneAirIslandFerries** — mobilités custom (portes, ferrys) liées au monde OneAir.
- **OneAirLeagueNpcs / OneAirOtomaiNpcs** — placement des NPCs de ligue et des vagues pirates d'Otomai.
- **OneAirQuest2492-2497 Npcs** — placement dédié des NPCs pour les quêtes 2492 à 2497 (chaine spécifique).

## Ce qu'il faut savoir pour deboguer ici

- Les bugs ALT-011, ALT-012, DOF-034, DOF-036, DOF-037 sont référencés dans `registre alterya-doc/suivi/BUGS.md` ; ils concernent ce module.
- Vérifier en base que les `quest_objectives` pointent vers des `stepId` existants dans `quest_steps` (orphan rows possibles).
- `OneAirQuestLine.TryGetGuideReward` est le point où les récompenses guide sont calculées — logger les valeurs `experience`/`kamas` sorties.
- Les `GenericActionHandler` sont statiques et n'ont pas de log natif ; ajouter un trace dans `HandleQuestObjective` / `HandleQuestFight` pour suivre les clics.
- `QuestManager.ApplyRewards` utilise `QuestStepRewardRecord` avec `kamasScaleWithPlayerLevel` ; un ratio mal importé donne des récompenses anormales.
- Les classes `OneAirQuest249xNpcs` n'ont aucun handler visible : le déclenchement passe par `OneAirQuestLine.OnNpcTalk` ou `OnEnterMap`.

## Commandes de chat exposees

Aucune annotation `[ChatCommand]` visible dans le squelette fourni. À vérifier dans le code complet si des commandes `/quest` ou `/questline` existent ailleurs.
