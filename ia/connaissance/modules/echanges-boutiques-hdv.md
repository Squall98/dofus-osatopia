<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:46 a partir du squelette de Servers/Giny.World/Managers/Exchanges,Servers/Giny.World/Managers/Bidshops (21 fichiers) ; relue par Claude avant usage -->

# Module : echanges-boutiques-hdv

## Role en une phrase
Gère l'ensemble des flux d'échange (banque, achat/vente, troc joueur-NPC, recyclerie, jobs) et la mise à jour des prix moyens des boutiques en ligne (bidshops).

## Fichiers cles

| Chemin | Rôle |
|--------|------|
| `Managers/Exchanges/Exchange.cs` | Classe abstraite de base (hérite de `Dialog`), définit les verbes communs |
| `Managers/Exchanges/BuyExchange.cs` | Achat dans une bidshop ; contient une annotation de bug sur les UID/quantités |
| `Managers/Exchanges/SellExchange.cs` | Vente d'items dans une bidshop (`AddSelledItem`) |
| `Managers/Exchanges/Trades/TradeExchange.cs` | Abstraction troc (transfert bidirectionnel inventaire ↔ collection de troc) |
| `Managers/Exchanges/Jobs/SmithmagicExchange.cs` | Forgemagie ; classe interne `Jet` non documentée |
| `Managers/Exchanges/Jobs/OneAirSmithmagicPool.cs` | Singleton pool forgemagie (statique `Get`/`Set`/`Copy`) |
| `Managers/Bidshops/BidshopsManager.cs` | Singleton central bidshop ; calcul prix moyens, `AddItem`/`RemoveItem` |
| `Managers/Bidshops/AveragePriceScheduler.cs` | Tâche récurrente rafraîchissant les prix moyens au démarrage |
| `Managers/Bidshops/OneAirMarketplaces.cs` | Assure l'existence des catégories et compteurs Alteria |

## Points d'entree

- **`Exchange`** (abstraite) — toute session d'échange passe par ici.
- **`BidshopsManager`** (`[StartupInvoke]`) — singleton chargé au boot ; point d'accès aux données bidshop.
- **`AveragePriceScheduler.CreateTask()`** (`[StartupInvoke]`, priorité `Last`) — planificateur périodique.
- **`OneAirMarketplaces.EnsureCategories()`** (`[StartupInvoke]`, priorité `ThirdPass`).
- Les sous-classes concrètes (`BankExchange`, `PlayerTradeExchange`, `BuySellExchange`, `CraftExchange`, etc.) sont instanciées par les handlers NPC / commandes réseau amont (à vérifier dans la couche handlers).

## Tables et donnees touchees

- **`bidshops`** — enregistrement de la boutique (identifiant, nom, vendeur).
- **`bidshop_items`** — items mis en vente/achetés ; cible directe de `BidshopsManager.AddItem` / `RemoveItem`.
- **`recipes`** — consommée par `CraftExchange.SetRecipe` via `SkillRecord`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

- **`OneAirSmithmagicPool`** — pool de jetons forgemagie spécifique Alteria (statique, singleton).
- **`OneAirBetaShopExchange`** / **`OneAirCosmeticShopExchange`** / **`OneAirOsatonShopExchange`** — sous-classes de `BuySellExchange` avec logique `Buy`/`Sell` surchargée pour chaque boutique Alteria.
- **`OneAirRecycleExchange`** — recyclerie Alteria ; collection dédiée `OneAirRecycleItemCollection` avec callbacks de stack/unstack.
- **`OneAirMarketplaces`** — seed des catégories et compteurs au démarrage.

## Ce qu'il faut savoir pour deboguer ici

- **ALT-023, DOF-028, DOF-064, DOF-081** sont listés dans `registre alterya-doc/suivi/BUGS.md` ; croiser avec ce module avant toute modification.
- L'annotation dans `BuyExchange.Buy` signale un problème historique sur les UID/quantités ; vérifier l'intégrité de `bidshop_items` après tout achat.
- `OneAirSmithmagicPool` est **statique** : état en mémoire, non persisté — un redémarrage le remet à zéro (comportement attendu ? à vérifier).
- La classe interne `Jet` dans `SmithmagicExchange` n'est pas documentée ; c'est le point de tirage des runes, suspect en cas de résultat incohérent.
- `BidshopsManager` utilise un `ConcurrentDictionary` pour les prix moyens ; en cas de désynchro, vérifier la séquence `RefreshAveragePrices` vs `AveragePriceScheduler`.
- Les `TransferXxx` de `TradeExchange` sont les vrais points de mouvement d'items entre inventaire et collection de troc : logger ici pour tracer les fuites.

## Commandes de chat exposees

Aucun attribut `[ChatCommand]` n'est visible dans ce squelette. À vérifier dans la couche handlers/network amont.
