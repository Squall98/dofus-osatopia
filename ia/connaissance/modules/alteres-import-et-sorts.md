<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:43 a partir du squelette de Servers/Giny.World/Managers/Alteres (39 fichiers) ; relue par Claude avant usage -->

# Module : alteres-import-et-sorts

## Role en une phrase

Charge les données Osatopia (O1 et O2) en base, catégorise les sorts par type d'effet et applique les états/passifs d'altères aux combats et aux personnages au sol.

## Fichiers cles (5 à 12 max, chemin + ce qu'il fait en une ligne)

| Fichier | Rôle |
|---|---|
| `Managers/Alteres/OneAirO1Import.cs` | Import des données Osatopia 1 (startup ThirdPass) |
| `Managers/Alteres/OneAirO2Import.cs` | Import Osatopia 2 + création du schéma quest (Initial + ThirdPass) |
| `Managers/Alteres/OneAirStateCriterions.cs` | Évalue les critères d'état attachés aux niveaux de sorts au runtime |
| `Managers/Alteres/OneAirModsterPassiveData.cs` | Dictionnaire statique `monsterId → effet passif` |
| `Managers/Alteres/OneAirModsterStateData.cs` | Dictionnaire statique `monsterId → effet d'état` |
| `Managers/Alteres/OneAirSpellCategorizer.cs` | Balise les effets « référence de sort » lors de la catégorisation |
| `Managers/Alteres/OneAirCroquetteSpells.cs` | Pont deck d'altères → états actifs en combat et sync au sol |

## Points d'entrée

- `OneAirO1Import.Initialize()` — hook ThirdPass, charge les fichiers O1.
- `OneAirO2Import.EnsureQuestSchema()` — hook Initial ; `Initialize()` — ThirdPass, charge O2.
- `OneAirSpellCategorizer.Run()` — invoqué après import, balise les effets.
- `OneAirStateCriterions.Evaluate(SpellLevelRecord, Fighter)` — appelé à chaque résolution d'effet d'état.
- `OneAirCroquetteSpells.GrantAltereStates(Fight)` — à l'entrée d'un combat.
- `OneAirCroquetteSpells.Sync(Character)` / `OnAfterEnterMap` — au changement de map.

## Tables et données touchées

- `spell_levels` — `MarquerPose`, `Evaluate` y opèrent directement.
- `spell_states` — cible des critères et des données ModsterState.
- `spells` — balisage par `SpellCategorizer`, écriture par les imports O1/O2.
- `alteres_templates` — liée via `CroquetteSpells` pour les états altère.

## Fichiers OneAir (couche Osatopia/Alteria) et leur rôle

Tous les sept fichiers ci-dessus **sont** la couche OneAir. Ils forment un pipeline : import (O1, O2) → catégorisation (`SpellCategorizer`) → mapping passifs/états (`ModsterPassiveData`, `ModsterStateData`) → évaluation runtime (`StateCriterions`) → application en combat/au sol (`CroquetteSpells`).

## Ce qu'il faut savoir pour déboguer ici

- **Imports O1/O2** : si des données manquent en base, vérifier d'abord que le répertoire source est résolu (`ResolveDirectory` dans O2). Les tiers de startup (Initial/ThirdPass) doivent être respectés.
- **États qui ne se déclenchent pas** : logger dans `StateCriterions.Evaluate` le `levelId` et le `Fighter` ; un `null` sur le dictionnaire Modster signifie simplement absence, pas d'erreur.
- **Effets ignorés en aval** : `SpellCategorizer.IsSpellReference` est un garde-fou ; un effet non balisé est traité comme non-sort et silencieusement ignoré.
- **CroquetteSpells en combat** : `GrantAltereStates` s'exécute une seule fois à l'entrée du combat ; un état absent après entrée = le deck ou le template ne contient pas l'effet attendu.
- **Bugs liés** : ALT-030, ALT-032, ALT-033, ALT-039 (registre `alterya-doc/suivi/BUGS.md`) — croiser avec les sections import et évaluation d'état.

## Commandes de chat exposées

Aucun des sept fichiers ne porte d'attribut `[ChatCommand]`. Les commandes chat des altères sont dans d'autres fichiers du module (hors périmètre de cette fiche).
