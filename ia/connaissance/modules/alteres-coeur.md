<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:42 a partir du squelette de Servers/Giny.World/Managers/Alteres,Servers/Giny.World/Records/Alteres (45 fichiers) ; relue par Claude avant usage -->

# Module : alteres-coeur
## Role en une phrase
Cœur du système d'Altères : capture en combat, IV/puissance, breeding, éveil, deck, XP et kroma.

## Fichiers cles
- `OneAirAltereManager.cs` — Singleton central : capture, kroma, croquettes, scroll, fin de combat
- `OneAirAltereIvs.cs` — Roll, héritage, pack/unpack des IV et puissance dans les effets d'objet
- `OneAirAltereBreeding.cs` — Cycle couveuse (Start, Peek, Collect)
- `OneAirAltereAwakening.cs` — Éveil : coût Osatons, éligibilité
- `OneAirAltereXp.cs` — Gain d'XP par combat, écriture du certificat
- `OneAirAlteredex.cs` — Deck (equip/unequip), stats summon, kroma look
- `OneAirAltereReveal.cs` — Révélation spectrale en combat
- `OneAirCharacterAltereRecord.cs` — Entité de possession
- `OneAirBreedingRecord.cs` — Entité couveuse
- `OneAirAltereTemplateRecord.cs` — Définition d'un altère (301 templates)

## Points d'entree
`OneAirAltereManager` : `OnFightEnded`, `RollCaptures`, `GiveScroll`. `OneAirAltereBreeding` : `Start`, `Collect`. `OneAirAlteredex` : `Equip`, `IsInDeck`. `OneAirAltereIvs` : `Roll`, `Inherit`, `Apply`. `OneAirAltereXp` : `OnFightEnded`. `OneAirStarterNpcs` : `HandleChooseStarter` (GenericActionHandler). `OneAirUiChannel` : commandes UI (breed, collect, reroll, dex, spin).

## Tables et donnees touchees
- `alteres_templates` — définitions (301 lignes)
- `characters_alteres` — possession par personnage
- `characters_alteres_deck` — slot de deck (spellId)
- `alteres_breeding` — état couveuse
- `alteres_evolutions` — a vérifier (aucune classe record dédiée visible dans le squelette)
- `alteres_zones` — lien template ↔ sous-zone
- `alteres_events` — événements actifs
- `oneair_compagnons` — état compagnon (starter, XP, pick)

## Fichiers OneAir et leur role
Tous les fichiers de ce module sont dans la couche OneAir/Osatopia. Les imports `OneAirO1Import` et `OneAirO2Import` (ThirdPass) chargent les données brutes et alimentent les tables. `OneAirAltereSpawns` (FourthPass) insère les spawns. `OneAirMapImport` (ThirdPass) gère les cartes du hub.

## Ce qu'il faut savoir pour deboguer ici
- **IV dans les effets d'objet** : `Pack`/`Unpack` encode un format binaire dans l'`EffectCollection` ; vérifier le gid du certificat avant lecture.
- **Kroma ≠ altère normal** : `SupportsKroma` et `IsKromaScroll` distinguent les deux ; bugs ALT-029/ALT-036 liés.
- **Breeding** : `IsReady()` compare `ReadyAt` en epoch ; un changement d'horloge bloque la couveuse (ALT-019).
- **Éveil** : `CostOsatons` est progressif ; `IsEligible` lit niveau + IV de l'altère possédé.
- **Deck vs possession** : un altère peut être possédé sans être en deck ; tester sur `characters_alteres_deck`.
- **Debug combat** : logger dans `RollCaptures` et `RegisterKromaCroquette` (`OneAirAltereManager`).

## Commandes de chat exposees

| Commande | Rôle |
|---|---|
| `alteres`, `oneairawaken`, `breed`, `breedstate`, `breedcollect`, `oneairdofus`, `oneairdofusbuy`, `oneairascup`, `oneairseason`, `oneairseasonclaim`, `songes`, `songesgo`, `compagnonchoose`, `compagnonpick`, `compagnonreroll`, `reliquestate`, `reliqueup`, `reliquebadge`, `reliqueequip`, `oneairtravel`, `oneairgoto`, `oneairstate`, `oneaircerts`, `oneairbreed`, `oneaircollect`, `oneairreroll`, `oneairdex`, `oneairdexsel`, `oneairspin` | **Player** |
| `alteredex`, `croquette`, `alterespawn`, `alterezone`, `alteregive`, `alteregivekroma`, `frisestate`, `frisereset`, `alterationclear`, `alterationremove`, `mobedexrewardreset`, `capturerate`, `capturerateset`, `kromachanceset`, `altereivs`, `altereivsfix`, `breedrush`, `altereevent`, `altereevents`, `altereeventstop`, `compagnonxp`, `compagnonreset`, `reliquegive`, `reliqueres`, `songesstop`, `songesfloor` | **Administrator** |
