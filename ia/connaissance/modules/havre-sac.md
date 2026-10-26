<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:53 a partir du squelette de Servers/Giny.World/Managers/HavenBag (3 fichiers) ; relue par Claude avant usage -->

# Module : havre-sac

## Role en une phrase
Gestion complète du Havre Sac (HavenBag) côté serveur : thèmes, meubles, interactions, zaaps, pén et boutique de thèmes, le tout injecté via la couche OneAir.

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)

| Fichier | Rôle |
|---|---|
| `Managers/HavenBag/OneAirHavenBagPatch.cs` | Cœur du module : entrée/sortie, édition, meubles, thèmes, zaaps, loterie, commandes chat. |
| `Managers/HavenBag/OneAirHavenBagPen.cs` | Système de pén : niveaux, slots, cap, collecte, montée en niveau. |
| `Managers/HavenBag/OneAirHavenBagShop.cs` | Boutique de thèmes : déverrouillage, achat, changement, NPC. |

## Points d'entree (classes/methodes par lesquelles on arrive)

- **`OneAirHavenBagPatch.EnterHavenBag` / `ExitHavenBag`** — appelés par le manager de map à l'entrée/sortie.
- **`OneAirHavenBagPatch.TryHandleInteractive`** — hook sur interaction avec élément de map.
- **`OneAirHavenBagPatch.TryHandleExchangeRequest`** — intercepte les échanges types (édition, loterie, etc.).
- **`OneAirHavenBagShop.TryHandleNpcAction`** — interception de l'action NPC boutique.
- **`OneAirHavenBagPen.MaybeAutoCollect`** — appelé en background pour la collecte auto.
- **`OneAirHavenBagZaapDialog`** — sous-classe de `TeleporterDialog` gérant le zaap interne.

## Tables et donnees touchees

`havenbag_state`, `havenbag_furnitures`, `havenbag_themes`, `havenbag_pen`, `havenbag_interactives`, `havenbag_deco_seen`, `oneair_pen_level`

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

Les trois fichiers sont entièrement dans la couche OneAir :

- **Patch** : surcharge le comportement natif du havre (thèmes, édition, zaaps) et ajoute la loterie + décoration de démarrage.
- **Pen** : ajoute un système de progression (pén) inexistante en vanilla.
- **Shop** : ajoute la logique d'achat/déverrouillage de thèmes et le NPC associé.

## Ce qu'il faut savoir pour deboguer ici

- **Bug ALT-001, DOF-053, DOF-058** : consulter `alterya-doc/suivi/BUGS.md` avant toute modif, ces bugs touchent directement ce module.
- **`EnsureSchema`** est appelé dans chaque classe : si la table n'existe pas, la création est silencieuse. Vérifier `havenbag_state` en premier en cas de crash à l'entrée.
- **`RedirectIfHavenBagSpawn`** intercepte le spawn : un thème non résolu (`GetMapIdForTheme` renvoie -1) renvoie le joueur sur une map invalide.
- **`SaveFurnitures`** écrit en batch : un `cellIds`/`furnitureIds` de longueurs différentes provoque une corruption silencieuse.
- **Pén** : `oneair_pen_level` stocke le niveau par personnage ; `SlotsFor` et `CapHoursFor` sont purement calculatoires (pas en base). Vérifier la cohérence avec `havenbag_pen` qui stocke les slots occupés.
- **Loterie** : `MarkLoteryUsed` + `LoterySecondsRemaining` sont en mémoire (pas persistants) ; un restart serveur réinitialise le cooldown.

## Commandes de chat exposees

| Commande | Rôle | Description |
|---|---|---|
| `hbdeco` | Player | Réapplique la décoration de démarrage. |
| `hbclear` | Player | Efface tous les meubles du havre. |
| `hbfurn` | Administrator | Ajoute un meuble arbitraire (debug). |
| `oneairpen` | Player | Affiche l'état du pén. |
| `oneairpenset` | Player | Place un altéré dans un slot. |
| `oneairpenclear` | Player | Vide un slot. |
| `oneairpencollect` | Player | Collecte le pén manuellement. |
| `oneairpenup` | Player | Monte le niveau du pén. |
| `oneairhbshop` | Player | Affiche la boutique de thèmes. |
| `oneairhbbuy` | Player | Achat d'un thème. |
| `oneairhbuse` | Player | Active un thème acheté. |
