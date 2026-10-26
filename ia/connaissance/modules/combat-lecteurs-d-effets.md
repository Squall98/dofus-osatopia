<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:57 a partir du squelette de Servers/Giny.World/Managers/Fights/Effects (147 fichiers) ; relue par Claude avant usage -->

# Module : combat-lecteurs-d-effets

## Role en une phrase

Résout chaque effet de sort en combat vers sa classe `SpellEffectHandler` dédiée via l'attribut `[SpellEffectHandler(EffectsEnum.X)]`, puis applique l'effet (buff, dégât, mouvement, marque, invocation, etc.) sur les cibles.

## Fichiers cles

| Chemin | Rôle |
|--------|------|
| `Effects/SpellEffectManager.cs` | Singleton qui indexe tous les handlers par `EffectsEnum` et les instancie au cast. |
| `Effects/EffectRelator.cs` | Cartographie `EffectsEnum` → `CharacteristicEnum` (pour les stats). |
| `Effects/SpellAppearanceManager.cs` | Applique un apparence ID sur le `ServerEntityLook` d'un fighter. |
| `Effects/SpellAppearances.cs` | Registre des apparances (mammon, Pandawa, Bouftou…) via `[SpellAppearance(id)]`. |
| `Effects/OneAirPoisonDescriptors.cs` | Détecte les descripteurs de poison Alteria sur une liste d'effets. |
| `Effects/Buffs/StatsBuff.cs` | Lecteur multi-attributes pour tous les `Effect_Add*` (plus de 50 enum). |
| `Effects/Damages/DirectDamage.cs` | Dégâts élémentaires bruts ; méthode statique `GetEffectSchool`. |
| `Effects/Cast/TargetExecuteSpell.cs` | Lance un sous-sort sur la cible (effet « exécute sort »). |

## Points d'entree

- **`SpellEffectManager.GetSpellEffectHandler(Effect, SpellCastHandler)`** — point d'entrée principal, appelé par le moteur de cast quand un effet doit être appliqué.
- **`SpellEffectManager.Exists(EffectsEnum)`** — vérifie qu'un lecteur existe avant de tenter l'application.
- **`SpellAppearanceManager.Apply(Fighter, int)`** — appelé par les lecteurs d'apparence (ex. `ChangeAppearance`).

## Tables et donnees touchees

- **effects** — contient les valeurs d'`EffectDice` (min/max/element) que chaque handler lit.
- **spells** / **spell_levels** — contextes parentaux consultés via `SpellCastHandler`.
- **spell_states** — lu/écrit par les lecteurs `AddState` / `DisableState`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

| Fichier | Rôle |
|---------|------|
| `OneAirGlyphPower.cs` | Bonus de dégâts de glyphes ; expose `OneAirGetBonus(Damage)`. |
| `OneAirHealWhenDamaged.cs` | Soigne le porteur quand il subit des dégâts (`Effect_HealWhenAttack`). |
| `OneAirProvocation.cs` | Provocation custom Alteria (`Effect_1072`). |
| `OneAirPunishment.cs` | Punition cumulative ; classe `OneAirPunishmentBuff` avec `OneAirAccumulate`. |
| `OneAirTransmitCharacteristic.cs` | Transfert de caractéristique entre fighters. |
| `OneAirTurnWaitingTime.cs` | Modifie le temps d'attente de tour ; classe `OneAirTurnTimeBuff`. |
| `OneAirAllSpellsBaseDamage.cs` | Boost du dégât de base de tous les sorts. |
| `OneAirSpellModifiers.cs` | Lecteur multi-enum pour modificateurs de sort (cooldown, portée, cast max…). |
| `OneAirSplashElement.cs` | Logique de splash élémentaire Alteria (classe statique). |
| `OneAirPoisonDescriptors.cs` | Détection des descripteurs de poison. |
| `OneAirReviveLastDeadAlly.cs` | Résurrection du dernier allié mort (`Effect_ReviveAlly_1034`). |
| `OneAirAddAlteration.cs` | Ajout d'une altération custom (`Effect_OneAirAddAlteration`). |

## Ce qu'il faut savoir pour deboguer ici

- **Effet sans lecteur** : si `SpellEffectManager.Exists()` retourne false, l'effet est silencieusement ignoré. Vérifier l'enum dans `EffectsEnum` et l'absence d'un fichier correspondant. Les bugs ALT-034/035/040/041/042/043 sont liés à des effets non résolus ou mal résolus.
- **Logger** : ajouter un log dans `SpellEffectManager.GetSpellEffectHandler` (avant/après la lookup) pour tracer quel enum est demandé et si un handler est trouvé. C'est le point de convergence de tous les effets.
- **StatsBuff / StatsDebuff** : ces deux classes couvrent >50 enums chacune. Un bug de signe (Add vs Sub) ou d'`EffectDice` erroné en base produit un symptôme « caractéristique fausse » sans erreur visible.
- **OneAirPunishment** : la méthode `OneAirAccumulate` est appelée hors du cycle normal `Apply` ; si le buff est dissipé avant le tick, la punition est perdue (ALT-024).
- **Apparences** : `SpellAppearanceManager` est initialisé en `FourthPass` ; si un ID n'est pas dans `SpellAppearances`, le fighter garde son look par défaut sans log.
- **Bugs ALT-043** : lié aux effets de cast (`TargetExecuteSpell*`) — vérifier que le `SpellCastHandler` passé est celui du sous-sort et non du parent.

## Commandes de chat exposees

Aucune commande `[ChatCommand]` n'est visible dans le squelette de ce module.
