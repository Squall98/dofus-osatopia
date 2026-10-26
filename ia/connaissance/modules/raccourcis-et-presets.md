<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:48 a partir du squelette de Servers/Giny.World/Managers/Shortcuts,Servers/Giny.World/Managers/OneAir,Servers/Giny.World/Records/OneAir (11 fichiers) ; relue par Claude avant usage -->

# Module : raccourcis-et-presets

## Role en une phrase

Gere la barre de raccourcis generale et la barre de sorts du personnage, y compris les presets d'equipement rapides OneAir persistes en base.

## Fichiers cles

| Chemin | Rôle |
|--------|------|
| `Managers/Shortcuts/CharacterShortcut.cs` | Classe abstraite de base ; declare les sous-types via ProtoInclude (slotId commun) |
| `Managers/Shortcuts/ShortcutBar.cs` | Logique commune d'ajout, swap, removal, refresh et calcul de slot libre |
| `Managers/Shortcuts/GeneralShortcutBar.cs` | Barre du personnage ; initialise les raccourcis et gere le nettoyage au retrait d'objet |
| `Managers/Shortcuts/SpellShortcutBar.cs` | Barre dedicate aux sorts ; gere les variants et la suppression par spellId |
| `Managers/Shortcuts/CharacterItemShortcut.cs` | Raccourci pointant sur un item (itemUId + itemGId) |
| `Managers/Shortcuts/CharacterSpellShortcut.cs` | Raccourci pointant sur un sort (spellId) |
| `Managers/Shortcuts/OneAirPresetShortcut.cs` | Raccourci OneAir ; porte presetId, flag entities, bar (index optionnel) |
| `Managers/OneAir/OneAirPresets.cs` | Manager statique : schema, suppression, application, envoi global au client |
| `Records/OneAir/OneAirPresetRecord.cs` | Entite ORM mapped sur `character_presets` ; colonnes mediumtext pour le contenu serialise |

## Points d'entree

- **`GeneralShortcutBar` / `SpellShortcutBar`** : instanciees lors de la connexion du personnage ; exposes via le character object.
- **`OneAirPresets.Use`** : appele quand le joueur active un preset (via le raccourci OneAirPresetShortcut ou via un handler non visible ici — *a verifier* quel handler de connexion le declenche).
- **`OneAirPresets.EnsureSchema`** : execute au startup avec `StartupInvokePriority.Initial` ; cree la table si absente.
- **`GeneralShortcutBar.OnItemRemoved`** : hook appele quand un objet est retire du sac ; nettoie les slots orphelins.

## Tables et donnees touchees

- **`character_presets`** : unique table connue pour ce module. Colonnes : id (PK), characterId, presetId, contenu serialise (3 colonnes mediumtext), flags/metadata (colonnes [Update]).

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

- **`OneAirPresets.cs`** : encapsule le cycle de vie des presets (create implicit via record, use, delete, send-all). C'est le point d'ancrage entre le systeme de raccourcis vanilla et la fonctionnalite Alteria.
- **`OneAirPresetRecord.cs`** : persistance ; le pattern `NextId()` suggere une generation d'ID autonome (pas de sequence DB).
- **`OneAirPresetShortcut.cs`** : represente le slot qui, lorsqu'active par le client, declenche l'application du preset correspondant.

## Ce qu'il faut savoir pour deboguer ici

- **ProtoInclude(7)** dans `CharacterShortcut` mappe `OneAirPresetShortcut` : tout changement d'ordre de sous-types casse la deserialisation client/serveur.
- **`EnsureSchema`** est idempotent mais execute tres tot ; si la table existe deja avec un schema divergent, la creation est un no-op — verifier la structure manuellement en cas d'anomalie.
- **`OnItemRemoved`** ne gere que le cas item ; un preset OneAir qui reference un objet retire du sac n'est *pas* automatiquement invalide — a verifier si une validation existe cote client.
- **`RemoveOneAirPresetShortcuts(short presetId)`** dans `ShortcutBar` : a appeler apres `OneAirPresets.Delete` pour eviter les slots orphelins.
- **Log recommandé** : dans `OneAirPresets.Use` (avant/apres application) et dans `GeneralShortcutBar.OnItemRemoved` pour tracer les suppressions de slots.
- **Piege** : `GetFreeSlotId` retourne `byte?` — un `null` non gere cote appelant peut planter silencieusement.

## Commandes de chat exposees

Aucun attribut `[ChatCommand]` visible dans le squelette fourni. La gestion des presets passe par les raccourcis (interface client) et non par une commande de chat. *A verifier* si un handler de chat existe ailleurs dans le codebase.
