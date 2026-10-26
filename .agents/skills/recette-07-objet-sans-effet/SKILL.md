---
name: recette-07-objet-sans-effet
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes : Clic droit « Utiliser » sans effet ; entrée item_use ou item_use_error dans unhandled_log. ; Un bonus ou un malus d'équipement n'est pas appliqué ; entrée item_effect ; message « Unknown item effect handler ». ; Pas d'infobulle au survol (Dolmanax, Dokille, 31 août 2026), ou un « objet bizarre » qui n'affiche rien. ; Un consommable disparaît alors qu'il devrait rester (Potion de Troud'ver 25779), ou l'inverse (parchemin au plafond). ; Un objet unique s'équipe deux fois (Prysmaradit ; les Dofus et trophées sont uniques). Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 07 — Un objet ne fait rien, n'a pas d'infobulle, ou ne se consomme pas comme il faut

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\07-objet-sans-effet.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : objets. Fréquence : moyenne. Difficulté pour l'IA locale : faible à moyenne.*

## Symptômes reconnaissables
- Clic droit « Utiliser » sans effet ; entrée `item_use` ou `item_use_error` dans `unhandled_log`.
- Un bonus ou un malus d'équipement n'est pas appliqué ; entrée `item_effect` ; message « Unknown item effect handler ».
- **Pas d'infobulle** au survol (Dolmanax, Dokille, 31 août 2026), ou un « objet bizarre » qui n'affiche rien.
- Un consommable disparaît alors qu'il devrait rester (Potion de Troud'ver 25779), ou l'inverse (parchemin au plafond).
- Un objet unique s'équipe deux fois (Prysmaradit ; les Dofus et trophées sont uniques).

## Comment ça marche
- **Utilisation** : `ItemsManager.UseItem` dispatche vers un gestionnaire `[ItemUsageHandler]` **par id d'objet, puis par type d'objet, puis par premier effet** ; les gestionnaires manquants sont dans `Managers/Items/OneAirItemUses.cs`, découverts par réflexion. `DispatchEffects` boucle sur **tous** les effets (vanilla s'arrêtait au premier : un pain soignait sans donner la vitalité permanente). Un gestionnaire qui **refuse** de consommer rend `false` ; « Utiliser plusieurs » (`ObjectUseMultipleMessage`, id 990) s'arrête au premier `false`.
- **Équipement** : chaque effet porté par un objet équipé a un lecteur `[ItemEffect(EffectsEnum.X)]` (`OneAirItemEffects`, `OneAirItemEffectGaps` pour les malus symétriques). Sans lecteur : le serveur crie « Unknown item effect handler », journalise `item_effect`, et **n'applique rien**.
- **Infobulle** : construite par le **client** à partir de `Items.d2o` et de la liste d'effets envoyée par le serveur (`AbstractItem.GetObjectItem`). Un objet absent des d2o du client, ou un effet que le client ne connaît pas, casse l'infobulle sans aucune erreur serveur.
- **Données** : `items` (19 714), `character_items` (une ligne par pile, avec ses effets), `item_sets`, `weapons`, `initial_items` (le kit de départ : `OneAirStarterKit` l'écrit au démarrage : trousseau + Panoplie de l'intrépide), `living_objects`.

## Étapes
1. **Identifier l'objet** : `SELECT Id, Name, TypeId FROM items WHERE Name LIKE '%…%';` ou la fiche `https://beta.dofusdb.fr/fr/database/item/<id>` (mécanique officielle).
2. **Lire le journal** : `SELECT * FROM unhandled_log WHERE Detail LIKE '%<id ou nom>%' ORDER BY AtUtc DESC;` — la catégorie dit la couche (usage, effet, protocole).
3. **Vérifier le client** : l'objet existe-t-il dans `Items.d2o` du client 2.69 (`client/d2o.py`) ? Ses effets existent-ils dans `Effects.d2o` ? Un objet maison (ids 9xxxxx) doit avoir été ajouté **au client aussi** (patch des d2o, voir `oneair/CLAUDE.md`, « Patch des d2o Temporis »).
4. **Lire les effets réels de l'exemplaire** : `SELECT * FROM character_items WHERE UId = <uid>;` (Nykaro les obtient aussi via la commande d'inventaire du panel) et comparer avec `items`.
5. **Trouver ou écrire le gestionnaire** :
   - usage : chercher `[ItemUsageHandler` avec l'id, le type ou l'effet ; sinon en écrire un dans `OneAirItemUses.cs`, minimal, qui rend `false` s'il refuse de consommer ;
   - effet d'équipement : chercher `[ItemEffect(EffectsEnum.<X>)]` ; un malus = le symétrique du bonus dans `OneAirItemEffectGaps.cs` ; une vraie mécanique (modificateurs de sorts 281-293, suiveur 148) = à construire, le dire ;
   - unicité : le lot `transfert/fix-dofus-unique` (août 2026) est le modèle.
6. `docker compose build auth`, `scripts/retest.sh` en local.
7. **Preuve** : utiliser ou équiper en jeu (Nykaro), effet visible (stats, PV, inventaire), aucune nouvelle ligne dans `unhandled_log`.

## Pièges connus
- Le **client ne rend qu'un objet qu'il connaît** : un objet ajouté seulement en base est invisible, sans infobulle, et la vraie correction est côté client (d2o), pas côté serveur.
- `items.Effects` et les blobs de `character_items` sont sérialisés par l'ORM : ne pas les éditer par SQL brut.
- Une pile de 250 (Bourses de la frise) passe par « Utiliser plusieurs » : un gestionnaire qui ne rend jamais `false` boucle 250 fois pour rien.
- Sur Osatopia, la plupart des consommables de dégâts ou de sorts n'ont pas de sens (le joueur ne fait pas de dégâts) : vérifier le contexte avant de coder un effet.

## Références
- Fiches : ALT-005, ALT-010 (deux consommables spéciaux), ALT-023 (vendre à un PNJ), DOF-020, DOF-024, DOF-044 (boîtes-cadeaux), DOF-046, DOF-060, DOF-078 (Parchemin de niveau).
- Sessions : 28 août (boîte à potion 25845, non-gérés en masse), 31 août (Dolmanax, Dokille), 3 septembre (Œuf de Larve Dorée 7423).
- Code : `OneAirItemUses`, `OneAirItemEffects`, `OneAirItemEffectGaps`, `OneAirItemAppearanceFixes`, `OneAirStarterKit`, `OneAirTempofus`, `OneAirMissingHandlers.HandleObjectDropMessage`.
