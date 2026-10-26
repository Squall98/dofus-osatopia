<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:40 a partir du squelette de Servers/Giny.World/Managers/Fights/Buffs (29 fichiers) ; relue par Claude avant usage -->

# Module : combat-buffs-et-etats

## Role en une phrase

Gère l'application, la durée et la suppression des effets de buff/debuff (stats, états, modifications de sorts, boucliers, triggers) pendant un combat.

## Fichiers cles

| Fichier | Rôle |
|---|---|
| `Buff.cs` | Classe abstraite de base : durée, déclenchement, dispellabilité, action ID. |
| `StateBuff.cs` | Applique un état (sort étatique) via `SpellStateRecord`. |
| `DisableStateBuff.cs` | Supprime un état existant (mirror inverse de StateBuff). |
| `TriggerBuff.cs` | Gère le délai (delay) et les conditions de déclenchement d'un effet à déclencheur. |
| `SpellBoostBuff.cs` | Abstraite pour les boosts ciblée sur un sort précis (damage, AP, range, LOS). |
| `SpellModifiers.cs` | Conteneur par Fighter qui cumule les modifications de sort (add/sub). |
| `OneAirProvocationBuff.cs` | Buff custom Alteria : provocation (cible forcée). |
| `OneAirHealWhenDamagedBuff.cs` | Buff custom Alteria : soin réflexe à chaque dégât subi. |

## Points d'entree

- `Buff.Apply()` / `Buff.DecrementDuration()` : appelés par le moteur de tour (FightManager, a verifier le call-site exact).
- `SpellModifiers.ApplySpellModification()` : point d'entrée pour tout boost de sort.
- `StateBuff.Execute()` : écrit dans la table `spell_states` (ou a verifier si c'est une écriture en mémoire seulement).
- Les handlers d'effets de sort (`SpellEffectHandler`) construisent l'instance du buff approprié puis l'ajoutent au Fighter.

## Tables et donnees touchees

- **`spell_states`** : consultée/écrite par `StateBuff` (champ `record` de type `SpellStateRecord`).

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

| Classe | Fonction custom |
|---|---|
| `OneAirProvocationBuff` | Force la cible des sorts de mêlée sur le porteur (logique d'élite/paladin). |
| `OneAirHealWhenDamagedBuff` | Restaure un montant fixe de PV à chaque prise de dégâts. |
| `OneAirSpellModifierBuff` | Extension de `SpellBoostBuff` pour des modifications de sort non couvertes par le vanilla (a verifier le champ `spellId`). |

## Ce qu'il faut savoir pour deboguer ici

- **Pile de buffs dupliqués** : `Buff.IsSimilar()` sert à éviter les doublons ; si un buff s'empile, vérifier que l'override est correct (cf. bugs ALT-041, ALT-042).
- **Durée qui expire trop tôt** : `DecrementDuration()` est appelé une fois par tour ; un `FightDispellableEnum` mal renseigné peut faire disparaitre le buff au dispel.
- **States non retirés** : `DisableStateBuff.Execute()` doit bien appeler la suppression dans `spell_states` ; si des résidus restent en base, le Fighter hérite d'états fantômes au combat suivant.
- **SpellBoost cumulation** : `SpellModifiers` utilise `GetModifierBoost` (additive) vs `GetModifierSet` (override) ; confondre les deux donne des résultats aberrants (bug ALT-040).
- **TriggerBuff et delay** : `DecrementDelay()` doit être appelé au bon moment (début de tour) ; un oubli laisse le trigger jamais prêt (`CanTrigger()` retourne toujours false).
- **Logger** : placer des logs dans `Buff.Apply()` et `Buff.Dispell()` avec l'ID du buff et le `Fighter.Id` pour tracer la vie complète d'un effet.

## Commandes de chat exposees

Aucun `[ChatCommand]` visible dans le squelette fourni.
