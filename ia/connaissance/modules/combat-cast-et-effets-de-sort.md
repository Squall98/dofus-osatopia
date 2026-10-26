<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:40 a partir du squelette de Servers/Giny.World/Managers/Fights/Cast,Servers/Giny.World/Managers/Effects (35 fichiers) ; relue par Claude avant usage -->

# Module : combat-cast-et-effets-de-sort

## Role en une phrase
Résolution complète du lancer de sort en combat : de la validation des conditions à l'application des effets sur les cibles, via une chaîne de 362 handlers spécialisés par type d'effet.

## Fichiers clés

| Fichier | Rôle |
|---|---|
| `DefaultSpellCastHandler.cs` | Orchestrateur : initialise puis exécute les handlers d'effets dans l'ordre |
| `SpellCast.cs` | Contexte de cast : source, cible, parent/children, conditions bypassées |
| `SpellEffectHandler.cs` | Classe de base des 362 effets ; gère cibles, buffs, summons, triggers |
| `SpellCastHandler.cs` | Abstrait : liste des handlers, telefrags, révélation invisibilité |
| `Effect.cs` | Définition abstraite d'un effet (zone, cibles, type), sérialisation protobuf |
| `EffectDice.cs` | Effet à valeur aléatoire min/max ; cœur des calculs de dégâts et soins |
| `TargetCriterion.cs` | Abstrait de validation de cible ; 14 implémentations concrètes |
| `EffectCollection.cs` | Collection ordonnée des effets d'un sort, avec génération aléatoire |

## Points d'entrée

- `DefaultSpellCastHandler.Initialize()` / `Execute()` — appel principal lors d'un tour de combat
- `SpellEffectHandler.Execute()` — exécution de chaque effet individuel
- `InitialSpellHandler.Execute(CharacterFighter)` — sorts actifs au début du combat
- `SpellCastHandler.GetEffectHandlers()` — retourne la liste des handlers à traiter

## Tables et données touchées

- `spells` — définition des sorts (id, nom, type)
- `spell_levels` — paliers de grade et valeurs de base
- `spell_states` — états (statuts) applicables par les sorts
- `spell_variants` — variantes de sort
- `effects` — effets associés (type, zone, critères de cible)

## Fichiers OneAir (couche Osatopia/Alteria)

Aucun fichier OneAir visible dans ce squelette. Les extensions Alteria (Pokefus, triggers custom) s'interfacent via `EffectPokefus`, `EffectPokefusLevel` et `ITriggerToken`, mais leur implémentation concrète côté Osatopia est **à vérifier**.

## Ce qu'il faut savoir pour déboguer

- Logger dans `SpellEffectHandler.Execute()` en affichant le `ToString()` du handler : c'est le seul point où l'effet résolu et la cible effective sont visibles ensemble.
- Un effet sans handler enregistré passe silencieusement : vérifier que l'enum `EffectsEnum` correspondante possède bien un handler via `SpellEffectHandlerAttribute`.
- `EffectDice.Generate()` accepte un paramètre `perfect` : si un sort ne fait jamais le max, vérifier qu'on ne force pas ce flag.
- Les `TargetCriterion` sont chainés : un seul refus filtre la cible. Logger dans chaque `IsTargetValid` quand un sort ne touche pas la cible attendue.
- `SpellCast.GetDeep()` permet de suivre la récursion des sorts en cascade ; indispensable pour détecter les boucles infinies entre sorts déclencheurs.
- Les bugs ALT-024 à ALT-043 concernent des effets spécifiques : croiser l'`EffectsEnum` concerné avec `SpellEffectHandlerAttribute` pour identifier le handler fautif.

## Commandes de chat exposées

Aucune commande `[ChatCommand]` visible dans ce squelette.
