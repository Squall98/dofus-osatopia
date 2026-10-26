<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:43 a partir du squelette de Servers/Giny.World/Managers/Alteres,Servers/Giny.World/Managers/Alterations,Servers/Giny.World/Records/Alterations (45 fichiers) ; relue par Claude avant usage -->

# Module : alteres-monde-et-progression

## Role en une phrase
Gère l'ensemble du monde Alteria : capture et progression des alters, élevage, reliques, Dofus d'Alteria, saison, songes, économie en Osatons, alterations (Tempotons) et voyages.

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)

| Fichier | Rôle |
|---|---|
| `Managers/Alteres/OneAirAltereManager.cs` | Cœur du combat altere : révélation spectrale, capture, croquette, Kroma, fin de combat. |
| `Managers/Alteres/OneAirAlteredex.cs` | Deck du personnage, stats de summon, look Kroma, equip/unequip par sort. |
| `Managers/Alteres/OneAirAltereBreeding.cs` | Cycle d'élevage : start, peek, collect, format du temps restant. |
| `Managers/Alteres/OneAirAltereIvs.cs` | IVs (roll, héritage, pack/unpack, écriture dans les effects, application au summon). |
| `Managers/Alteres/OneAirAltereXp.cs` | XP des alters, écriture/lecture du certificat, hook fin de combat. |
| `Managers/Alteres/OneAirAlteriaDofus.cs` | Boutique Dofus d'Alteria, solde Osatons, achat. |
| `Managers/Alteres/OneAirDofusAscension.cs` | Tiers d'ascension du Dofus, coût en Osatons + certificats, effets par tier. |
| `Managers/Alteres/OneAirOsatonEconomy.cs` | Valeur Osaton des alters/objets, bonus XP de combat, jobs quotidiens, NPC. |
| `Managers/Alteres/OneAirSeason.cs` | Points de saison, claim, affichage. |
| `Managers/Alteres/OneAirRelics.cs` | Reliques : bonus, niveau, drop, upgrade, état. |
| `Managers/Alterations/OneAirAlterationManager.cs` | Alterations (Tempotons) : has, revoke, tick par combat, expiration. |
| `Managers/Alteres/OneAirAlteriaTravel.cs` | Destinations de voyage, commande goto. |

## Points d'entree (classes/methodes par lesquelles on arrive : handlers, managers, commandes)

- **ChatCommand** : ~30 commandes Player et Administrator réparties sur `OneAirAltereCommands`, `OneAirAltereEvents`, `OneAirAlteriaDofus`, `OneAirAlteriaTravel`, `OneAirSeason`, `OneAirRelics`, `OneAirRelicBonds`, `OneAirCompanion`, `OneAirAlterationCommands`.
- **GenericActionHandler** : `OneAirSpiritites.HandleSpiritite` (action `OneAirSpiritite`).
- **Hooks de combat** : `OnFightEnded` (Manager, Xp, Mobedex), `OnMonstersReady` / `OnFightAcknowledged` (Reveal), `OnAfterEnterMap` (CroquetteSpells, Companion).
- **StartupInvoke** : Initialisation des singletons au boot (priorités Initial → SixthPath).

## Tables et donnees touchees

`oneair_season`, `oneair_songes`, `oneair_reliques`, `oneair_dofus_ascension`, `alterations`, `alteration_categories`, `character_alterations`, `starter_choice`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

Tous les fichiers du dossier `Managers/Alteres/` et `Managers/Alterations/` constituent la couche OneAir. Ils s'appuient sur les records `Records/Alterations/` (tables BDD) et sur les imports (`OneAirO1Import`, `OneAirO2Import`, `OneAirMapImport`) qui peuplent la base au démarrage. `OneAirAltereSpawns` gère les apparitions ; `OneAirSpectralLevel` ajuste le niveau des mobs spectraux ; `OneAirHubDoors` / `OneAirHubNpcs` configurent le hub de départ.

## Ce qu'il faut savoir pour deboguer ici

- **Capture** : le roll est en pourcentage (0-100) dans `OneAirAltereManager.Roll`, mais le taux Kroma est en pour-mille (`Roll1000`). Confusion fréquente.
- **IVs** : stockés packés dans les `EffectCollection` du certificat ; vérifier `OneAirAltereIvs.Unpack` si les stats du summon sont aberrantes.
- **Élevage** : `OneAirAltereBreeding.Peek` lit l'état sans consommer ; si `Collect` échoue, vérifier le timestamp de fin en base.
- **Saison** : clé `yyyy-MM` ; le claim est idempotent par saison mais le reset s'appuie sur `PreviousSeason` — tester le changement de mois UTC.
- **Alterations** : `ConsumeFight` décrémente un compteur ; si l'alteration persiste, vérifier `TicksOnFight` et la date d'expiration.
- **Dofus ascension** : le coût combine Osatons + sacrifice d'alters par rareté minimale ; `SacrifiableCount` lit le deck, pas l'inventaire.

## Commandes de chat exposees ([ChatCommand] visibles, avec le role requis)

| Commande | Rôle |
|---|---|
| `alteres` | Player – liste ses alters |
| `alteredex` | Administrator – liste les templates |
| `croquette` | Administrator – donne une croquette |
| `alterespawn` | Administrator – spawn spectral |
| `alterezone` | Administrator – infos de zone |
| `alteregive` | Administrator – donne un altere |
| `alteregivekroma` | Administrator – donne un altere Kroma |
| `breed` / `breedstate` / `breedcollect` | Player – cycle d'élevage |
| `breedrush` | Administrator – accélère l'élevage |
| `oneairawaken` | Player – réveil d'un altere |
| `oneairdofus` / `oneairdofusbuy` | Player – boutique Dofus |
| `oneairascup` | Player – ascension du Dofus |
| `oneairseason` / `oneairseasonclaim` | Player – saison |
| `oneairtravel` / `oneairgoto` | Player – voyages |
| `reliquestate` / `reliqueup` | Player – reliques |
| `reliquegive` / `reliqueres` | Administrator – reliques |
| `reliquebadge` / `reliqueequip` | Player – badges et equip reliques |
| `compagnonstate` / `compagnonchoose` / `compagnonpick` / `compagnonreroll` | Player – compagnon |
| `compagnonxp` / `compagnonreset` | Administrator – compagnon |
| `altereevent` / `altereevents` / `altereeventstop` | Administrator – événements |
| `alterationclear` / `alterationremove` | Administrator – gestion alterations |
| `alterations` / `altcat` / `altgrant` / `altgrantfights` / `altrevoke` | Administrator – Tempotons |
| `capturerate` / `capturerateset` | Administrator – taux de capture |
| `kromachanceset` | Administrator – chance Kroma |
| `altereivs` / `altereivsfix` | Administrator – IVs |
| `frisestate` / `frisereset` | Administrator – frise |
| `mobedexrewardreset` | Administrator – reset mobédex |
