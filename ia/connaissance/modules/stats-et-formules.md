<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:47 a partir du squelette de Servers/Giny.World/Managers/Stats,Servers/Giny.World/Managers/Formulas,Servers/Giny.World/Managers/Experiences (19 fichiers) ; relue par Claude avant usage -->

# Module : stats-et-formules

## Role en une phrase
Gère le calcul des caractéristiques d'entité (PV, initiative, résistances…), les formules de récompense (XP, kamas, drops, artisanat) et la conversion XP → niveau pour personnages, métiers et guildes.

## Fichiers cles (5 à 12 max)

| Fichier | Rôle |
|---|---|
| `Stats/Characteristic.cs` | Racine de l'hierarchia, définit `Total()`, `TotalInContext()`, `GetCharacterCharacteristic()`. |
| `Stats/DetailedCharacteristic.cs` | Ajoute `TotalWithoutLimit()`, hérite de Characteristic, point de départ de tous les sous-types. |
| `Stats/LifeCharacteristic.cs` | Gère les PV avec interaction Vitalité/Erosion (`Bind`, `GetErodedLifeCharacteristic`). |
| `Stats/EntityStats.cs` | Agrégat : stocke toutes les caractéristiques, expose `GetCharacteristic`, `New(short level)`, meilleur/pire élément. |
| `Formulas/FightFormulas.cs` | Calcule l'XP de combat, ajuste les kamas et les chances de drop. |
| `Formulas/JobFormulas.cs` | Quantité de récolte et XP d'artisanat. |
| `Formulas/TeleporterFormulas.cs` | Coût du Zaap entre deux cartes. |
| `Formulas/AchievementsFormulas.cs` | Récompenses kamas/XP des quêtes et accomplissements. |
| `Experiences/ExperienceManager.cs` | Singleton `[StartupInvoke]` : charge les paliers XP et fournit `GetCharacterLevel`, `GetJobLevel`, `GetGuildLevel`. |

## Points d'entree

- **`EntityStats.New(short level)`** — appelé à la création/désérialisation d'un personnage ou monstre.
- **`ExperienceManager.GetCharacterXPForLevel / GetCharacterXPForNextLevel`** — appelés par le système de niveau et le client.
- **`FightFormulas.GetExperiencePvM`** — invoqué à la fin d'un combat PvM.
- **`FightFormulas.AdjustDroppedKamas / AdjustDropChance`** — appelés lors du looting.
- **`JobFormulas.GetCollectedItemQuantity / GetCraftExperience`** — appelés par les actions de récolte/artisanat.
- **`TeleporterFormulas.GetZaapCost`** — appelé par le manager de déplacement.
- **`AchievementsFormulas.GetKamasReward / GetExperienceReward`** — appelés par le manager de quêtes.

## Tables et donnees touchees

- **experiences** — paliers XP par niveau (chargés par `ExperienceManager.Initialize`).
- **breeds** — caractéristiques de base par race (utilisées via `EntityStats.New(level)` +种族 data).

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

Aucun fichier spécifique Osatopia/Alteria n'apparaît dans le squelette fourni. Les singletons Giny sont utilisés tels quels par la couche OneAir ; la personnalisation éventuelle passe par la configuration des tables `experiences` et `breeds` en base. **À vérifier** si des overrides existent hors de ce squelette.

## Ce qu'il faut savoir pour deboguer ici

- **Logger dans `FightFormulas.GetExperiencePvM`** : vérifier `xpSolo`, `xpGroup`, `mapRewardRate`, les bonus idoles — c'est le point le plus fréquent de plainte (bugs DOF-009, DOF-052).
- **Vérifier la table `experiences`** : si un niveau saute ou qu'un palier est manquant, `GetCharacterLevel` renvoie un niveau incorrect ; comparer avec les valeurs officielles 2.69.
- **Piège `LifeCharacteristic.Bind(vitality)`** : si la Vitalité n'est pas bindée avant le calcul de `Total()`, les PV seront erronés (manque le bonus vitalité).
- **Piège `TotalInContext()` vs `Total()`** : certains contextes (bottes, effets temporaires) utilisent `TotalInContext` ; s'assurer que le contexte est bien propagé depuis `EntityStats`.
- **`ExperienceManager` est un singleton chargé au 6e path du startup** : si une exception se produit pendant `Initialize`, tout le système de niveaux est indisponible silencieusement.
- **Vérifier `breeds`** : les caractéristiques de base par race et par niveau alimentent `EntityStats.New(level)` ; une erreur ici impacte tous les PV/PM d'une race.

## Commandes de chat exposees

Aucune commande `[ChatCommand]` n'est visible dans le squelette fourni. **À vérifier** si des commandes administratives (ex. `/setxp`, `/stat`) existent dans la couche OneAir.
