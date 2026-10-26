<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:45 a partir du squelette de Servers/Giny.World/Managers/Items,Servers/Giny.World/Records/Items (34 fichiers) ; relue par Claude avant usage -->

# Module : objets

## Role en une phrase
Gère le cycle de vie des objets (inventaire, banque, coffre de guilde), leur utilisation via dispatch par effet/GID, l'application des effets d'équipement, et les mécanismes Alteria spécifiques (Shigekax, Tempofus, Dofus, Starter Kit).

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)
- `Managers/Items/ItemsManager.cs` — singleton central : `UseItem` dispatche vers un handler, gère les UID, les runes.
- `Managers/Items/Collections/Inventory.cs` — inventaire du personnage : equip/unequip, refresh poids/kamas, apparences, stacking passif.
- `Managers/Items/Collections/ItemCollection.cs` — classe abstraite générique : add/remove/stack, tri par effets, container interne.
- `Managers/Items/ItemEffectsManager.cs` — enregistre les méthodes `[ItemEffect]` au startup, applique/retire les deltas sur le personnage.
- `Managers/Items/ItemUses.cs` — handlers vanilla d'utilisation (apprendre sort, téléport, kamas, etc.).
- `Managers/Items/OneAirItemUses.cs` — handlers Alteria (Dofus, Shigekax, Tempofus, coffres, ordres, certificats).
- `Managers/Items/OneAirItemEffects.cs` — effets passifs Alteria (poids, apparence wrapper, sort temporaire, échangeabilité).
- `Managers/Items/OneAirItemEffectGaps.cs` — comble les effets manquants du vanilla (sub-bonus de dégâts élémentaires, sub-PA).
- `Managers/Items/OneAirEquipmentSpellModifiers.cs` — modificateurs de sorts liés à l'équipement (range, coût PA, cooldown, critique).
- `Managers/Items/OneAirShigekax.cs` — système de bonbons : `Eat`, `ApplyToSheet`, `OnFightEnd`.
- `Managers/Items/OneAirTempofus.cs` — gestion du Tempofus (vérif GID, ouverture).
- `Managers/Items/WeaponManager.cs` — lie les armes aux sorts de la feuille de combat.

## Points d'entree (classes/methodes par lesquelles on arrive : handlers, managers, commandes)
- `ItemsManager.UseItem` — point d'entrée unique : parcourt les effets du `CharacterItemRecord`, cherche la méthode annotée `[ItemUsageHandler]` correspondant à l'effet ou au GID.
- `Inventory.ApplyEquipementItemsEffects` — appelé au login/refresh, délégué à `ItemEffectsManager.AddEffects`.
- `Inventory.UnequipAll` / `Inventory.Unequip` — retiré les effets via `RemoveEffects`.
- `LivingObjectManager` — association, alimentation, changement de skin des objets vivants.
- `WeaponManager.CreateWeaponSpellLevel` — injecte le sort d'arme dans le `CharacterFighter`.

## Tables et donnees touchees
- `items` (19 714 lignes) — référentiel statique.
- `character_items` — inventaire/bag du joueur, position, quantité, effets, apparence.
- `item_sets` — bonus de set calculé selon le nombre d'articles équipés.
- `weapons` — données de sort d'arme (range, critique, coût PA).
- `living_objects` — skins et humeurs des objets vivants.
- `bank_items` — banque du compte.
- `initial_items` — kit de départ (`OneAirStarterKit.Ensure`).
- `bidshop_items` — visible via `[Table]` sur `BidshopItemRecord`.
- `guild_chest_items` — visible via `[Table]` sur `GuildChestItemRecord`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role
- `OneAirItemUses.cs` — extends le dispatch vanilla avec ~40 handlers spécifiques (Dofus 31001-31006, Shigekax 9635-9643, Tempofus, coffres Songes, ordres d'exécution, parchemins).
- `OneAirItemEffects.cs` — effets passifs propres (wrapper apparence, sort temporaire, verrou échange).
- `OneAirItemEffectGaps.cs` — patch des effets que le vanilla ne résout pas (sub-dégâts élémentaires, sub-PA).
- `OneAirEquipmentSpellModifiers.cs` — modificateurs de sorts par équipement, appliqués via `ApplyToFighter`.
- `OneAirShigekax.cs` — logique de consommation et de fin de combat.
- `OneAirTempofus.cs` — ouverture et vérification.
- `OneAirBadges.cs` — chargement au startup.
- `OneAirItemAppearanceFixes.cs` — corrections d'apparences au login.
- `OneAirStarterKit.cs` — garantit le kit de départ.

## Ce qu'il faut savoir pour deboguer ici
- **Dispatch silencieux** : si aucun `[ItemUsageHandler]` ne matche l'effet ni le GID, `UseItem` ne retourne rien de spécial — vérifier le log avant/après l'appel pour confirmer qu'aucun handler n'est invoqué.
- **Ordre des effets** : `ItemEffectsManager` itère les effets du `CharacterItemRecord` dans l'ordre stocké ; un effet mal formé (delta = 0) passe inaperçu.
- **Poids et kamas** : `Inventory.RefreshWeight` et `RefreshKamas` sont appelés après chaque ajout/retrait ; un objet avec `realWeight` nul dans `items` ne compte pas.
- **Sets** : `Inventory.MaximumItemSetCount` compte les articles du même `itemSetId` équipés ; si le set n'est pas dans `item_sets`, le bonus est absent sans erreur.
- **Shigekax / Tempofus** : les handlers Alteria retournent un bool ; un `false` signifie action refusée — vérifier les préconditions dans la méthode.
- **Piege stacking** : `CheckPassiveStacking` dans `Inventory` peut fusionner des items distincts si leurs `EffectCollection` sont égaux ; un objet avec effets vides est toujours stackable.

## Commandes de chat exposees
Aucune annotation `[ChatCommand]` visible dans le squelette fourni — à vérifier dans les managers de chat ou les handlers de message.
