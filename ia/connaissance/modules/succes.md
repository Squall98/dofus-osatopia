<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:51 a partir du squelette de Servers/Giny.World/Managers/Achievements (5 fichiers) ; relue par Claude avant usage -->

# Module : succes

## Role en une phrase
Gere le cycle de vie des succes (detection d'objectifs, validation, recompense) et la diffusion des notifications au client via la couche OneAir.

## Fichiers cles
| Chemin | Role |
|--------|------|
| `Managers/Achievements/AchievementManager.cs` | Singleton central ; ecoute les evenements joueur (niveau, combat, items, zone) pour declencher les succes. |
| `Managers/Achievements/CharacterAchievement.cs` | Etat par personnage (id, niveau, recompense) ; serialise en ProtoBuf. |
| `Managers/Achievements/OneAirAchievementNotifier.cs` | Envoie les messages reseau de notification au client via une file par client. |
| `Managers/Achievements/OneAirFriseFixes.cs` | Patch garantissant la presence des actes d'adoption sur la frise. |
| `Managers/Achievements/OneAirLevelAchievements.cs` | Attribue les succes de palier de niveau specifiques Alteria. |

## Points d'entree
- `AchievementManager.Initialize()` — startup pass six.
- `OnPlayerChangeLevel`, `OnPlayerReachObjective`, `OnPlayerFightEnding`, `OnItemsChanged`, `OnPlayerChangeSubarea` — hooks d'evenements appeles par le systeme d'actions.
- `CharacterAchievement.Achieve()` / `ReachObjective()` — appeles par le manager lors de la validation.
- `OneAirLevelAchievements.Grant()` — au startup, pass dernier.
- `OneAirFriseFixes.EnsureAdoptionAct()` — au startup, pass quatre.

## Tables et donnees touchees
- `achievements` (4062 lignes) — catalogue des succes.
- `achievement_objectives` — conditions de reussite par succes.
- `achievement_rewards` — recompenses a distribuer a la validation.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role
- **OneAirAchievementNotifier** — adapte le canal de notification OneAir pour les succes ; encapsule une file de messages par client.
- **OneAirFriseFixes** — corrige l'absence d'actes d'adoption sur la frise OneAir (patch de coherence).
- **OneAirLevelAchievements** — injecte les paliers de niveau propres a Alteria, independamment du systeme de base.

## Ce qu'il faut savoir pour deboguer ici
- Logger dans `AchievementManager.OnPlayerReachObjective` : verifier que l'evenement est bien emis par le sous-systeme source (combat, items, zone). Un `IsUnmeasurable = true` signifie que l'objectif n'est pas trackable automatiquement.
- Croiser `achievement_objectives.objective_id` avec les evenements emis en base ; un id absent de la table fait silencieusement echouer la validation.
- `CharacterAchievement` etant serialise ProtoBuf, un champ mal initialise a la construction produit des valeurs par defaut (0/false) cote client sans erreur visible.
- `OneAirAchievementNotifier` utilise une file par client : un client deconnecte fait perdre les messages en attente (pas de rejeu).
- Les patches OneAir tournent au startup ; si la table `achievements` a ete modifiee apres une synchronisation, les ids peuvent exister mais les rewards etre incoherentes.
- BUG lie : **ALT-016** (registre `alterya-doc/suivi/BUGS.md`).

## Commandes de chat exposees
Aucune `[ChatCommand]` visible dans le squelette fourni.
