<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:41 a partir du squelette de Servers/Giny.World/Managers/Fights/AI,Servers/Giny.World/Managers/Fights/Challenges (39 fichiers) ; relue par Claude avant usage -->

# Module : combat-ia-et-challenges

## Role en une phrase
Gère les décisions de combat des monstres (MonsterBrain) et des Alteres de dresseur (OneAirNpcAi), ainsi que le cycle complet des challenges (proposition, suivi, résolution) pendant un combat.

## Fichiers cles

| Chemin | Role |
|--------|------|
| `Managers/Fights/AI/AIAction.cs` | Classe abstraite de toutes les actions IA (cible, spells, positions). |
| `Managers/Fights/AI/MonsterBrain.cs` | Orchestre le choix d'action d'un monstre à chaque tour. |
| `Managers/Fights/AI/OneAirNpcAi.cs` | Profils et comportements spécifiques aux Alteres de dresseur (renforcement, cast par cellule, invulnérables). |
| `Managers/Fights/Challenges/Challenge.cs` | Classe abstraite de tout challenge (bind/unbind, cibles, validité). |
| `Managers/Fights/Challenges/ChallengesManager.cs` | Singleton qui enregistre les classes via `[Challenge(id)]` et propose des défis. |
| `Managers/Fights/Challenges/FightChallenges.cs` | Orchestration par combat : proposition, validation, bonus drop/XP. |
| `Managers/Fights/Challenges/OneAirBossChallenges.cs` | Résout les challenges boss par préfixe (SW, SO, CK, SA, ST, Sd, Ta). |
| `Managers/Fights/Challenges/OneAirMaChallenges.cs` | Challenges MA (Monstres Ambulants) par mot-clé (santé, déplacement, limites d'attaque). |

## Points d'entree

- **`MonsterBrain.Play()`** — appelé à chaque tour d'un monstre pour choisir une action (move, cast, heal, flee, summon, buff, mark).
- **`OneAirNpcAi.GetProfile(AIFighter)`** — détermine le profil IA d'un Altered (spells, aggro, range).
- **`OneAirNpcAi.CastReinforcement(AIFighter)`** — déclenchement du renforcement de dresseur.
- **`ChallengesManager.Initialize()`** — startup, enregistrement des `[Challenge(id)]`.
- **`OneAirBossChallenges.Resolve(ChallengeRecord, FightTeam)`** — instanciation des challenges boss via `[BossChallengeHandler(prefix)]`.
- **`FightChallenges.OnWinnersDetermined()`** — évaluation finale du résultat des challenges.
- **`ChallengeProposal.ValidateChallenge(int)`** — le joueur valide un challenge via le protocole.

## Tables et donnees touchees

- **`challenges`** — définition des challenges (id, nom, description, préfixe boss ou mot-clé MA).
- Les `ChallengeRecord` sont chargés depuis cette table et passés en paramètre à chaque classe `Challenge`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

| Fichier | Role |
|---------|------|
| `OneAirNpcAi.cs` | Profils IA des Alteres : choix de spells, renforcement, annonce des invulnérables. |
| `OneAirBossChallenges.cs` | Résolveur générique des challenges boss par préfixe alphabétique. |
| `OneAirBlitzkriegChallenge.cs` (SW) | Challenge boss Blitzkrieg. |
| `OneAirDuelChallenge.cs` (SO) | Challenge boss Duel. |
| `OneAirFirstKillChallenge.cs` (CK) | Challenge boss First Kill. |
| `OneAirSprintChallenge.cs` (ST) | Challenge boss Sprint. |
| `OneAirVersatileChallenge.cs` (SA) | Challenge boss Versatile. |
| `OneAirCleanHandsChallenge.cs` (Sd) | Challenge boss Clean Hands. |
| `OneAirNoStealChallenge.cs` (Ta) | Challenge boss No Steal. |
| `OneAirMaChallenges.cs` / `2.cs` / `3.cs` | Ensemble des challenges MA (≥ 20 sous-classes, mot-clés en français). |
| `OneAirMaKardorim.cs` | Challenge spécifique à Kardorim (pas au corps à corps). |

## Ce qu'il faut savoir pour deboguer ici

- **Trois chemins de résolution distincts** : `[Challenge(id)]` → `ChallengesManager` (challenges classiques), `[BossChallengeHandler(prefix)]` → `OneAirBossChallenges.Resolve`, `[MaChallengeHandler(keywords)]` → résolution par mot-clé. Un challenge non résolu = pas de challenge actif, pas d'erreur visible.
- **`BindEvents` / `UnbindEvents`** : chaque challenge s'abonne à des événements du combat. Si `UnbindEvents` n'est pas appelé (ex. combat annulé sans fin), les événements restent actifs → crash ou double déclenchement.
- **`OneAirNpcAi.GetProfile`** : si le profil renvoyé est nul ou inattendu, l'Altered ne joue aucun spell. Logger ici pour les bugs ALT-044 / DOF-016.
- **`MonsterBrain.Play()`** : le choix d'action dépend de `GetSpells()`, `GetMaxAgressiveRange()` et `EnumeratePossiblePosition()`. Un `IEnumerable` vide à l'une de ces étapes = action non jouée.
- **Table `challenges`** : vérifier que le préfixe ou le mot-clé correspond exactement à l'attribut (casse, accents). Un écart de frappe = challenge introuvable.
- **`FightChallenges.GetChallengesDropRatioBonus()` / `GetChallengesExpRatioBonus()`** : si un challenge est « succeeded » mais que le bonus n'apparaît pas, le lien entre `OnChallengeResulted` et ces méthodes est le point de contrôle.

## Commandes de chat exposees

Aucune commande `[ChatCommand]` n'est visible dans ce squelette. Les challenges sont gérés via le protocole de combat (validation par `ChallengeProposal`), non par chat.
