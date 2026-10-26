<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:44 a partir du squelette de Servers/Giny.World/Managers/Criterions (36 fichiers) ; relue par Claude avant usage -->

# Module : criteres

## Role en une phrase

Moteur d'évaluation de conditions (critères) utilisées par les dialogues, quêtes, sorts et objets pour déterminer si un personnage ou un combattant satisfait une expression logique.

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)

| Chemin | Rôle |
|--------|------|
| `Managers/Criterions/CriteriaExpression.cs` | Parse l'expression de critère et orchestre l'évaluation via le tree de nodes |
| `Managers/Criterions/CriteriasManager.cs` | Singleton registre : mappe un identifiant (`"cs"`, `"PO"`…) vers sa classe handler |
| `Managers/Criterions/Handlers/Criterion.cs` | Classe abstraite de base : `Eval()`, `GetCurrentValue()`, `ArithmeticEval()` |
| `Managers/Criterions/CriterionNode.cs` | Node feuille : instancie le handler via `CriteriasManager` et appelle `Eval` |
| `Managers/Criterions/OperatorNode.cs` | Node binaire : évalue gauche/droite puis applique l'opérateur (`&&`, `||`, `!`) |
| `Managers/Criterions/Handlers/OneAirQuestCriterions.cs` | Critères spécifiques Alteria pour l'état d'avancement des quêtes |
| `Managers/Criterions/ICriteriaTarget.cs` | Interface commune pour les cibles évaluables (client ou fighter) |
| `Managers/Criterions/EmptyNode.cs` | Node neutre retournant `true` (cas d'expression vide) |

## Points d'entree

- `CriteriaExpression.Eval(string, WorldClient)` / `Eval(string, Fighter)` — appelés depuis les systèmes de dialogue, quêtes, sorts (conditions d'usage) et objets.
- `CriteriasManager.GetCriteriaHandler(string)` — résolution d'identifiant → instance handler.
- Initialisation : `CriteriasManager.Intialize()` via `[StartupInvoke(FourthPass)]`, scanne l'assembly pour les attributs `[CriterionHandler]`.

## Tables et donnees touchees

À vérifier. Le squelette ne référence aucune table via `[Table(...)]`. Les expressions de critères sont stockées côté base (colonnes de tables dialogues, quêtes, sorts), mais les noms exacts ne sont pas visibles ici.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

- **`Handlers/OneAirQuestCriterions.cs`** — ajoute 4 critères propriétaires : `Qf` (quête terminée), `Qa` (quête active), `Qo` (objectif achevé), `Qc` (objectif courant). Permet de conditionner dialogues et sorts sur l'état du système de quêtes custom d'Alteria.

## Ce qu'il faut savoir pour deboguer ici

- **Logger dans `CriterionNode.Eval`** : loguer l'identifiant, la valeur courante (`GetCurrentValue`) et le résultat booléen pour tracer les échecs.
- **`UnknownCriterion`** : si un identifiant n'est pas enregistré dans `CriteriasManager`, le fallback retourne un `UnknownCriterion` (retourne `false` silencieux). Vérifier la casse et le format de l'expression en base.
- **`CriteriaExpression.Eval` statique** : l'expression est re-parsée à chaque appel ; aucun cache. Sur un dialogue à 20 branches, ça peut être coûteux.
- **Opérateurs logiques** : `OperatorNode` utilise `char` (`&`, `|`, `!`). Une expression mal formée en base (espace en trop, opérateur manquant) produit un `EmptyNode` → `true`, ce qui masque le bug.
- **`Eval(Fighter)` vs `Eval(WorldClient)`** : certains handlers (ex. `HasStateCriterion`) ont deux implémentations distinctes. Vérifier quel overload est appelé selon le contexte (sort en combat vs dialogue en mondes).

## Commandes de chat exposees

Aucun `[ChatCommand]` visible dans le squelette de ce module.
