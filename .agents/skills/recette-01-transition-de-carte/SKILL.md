---
name: recette-01-transition-de-carte
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes : Le client affiche « Unknown map transition » quand le joueur marche vers le bord d'une carte. ; Le joueur reste bloqué au bord, ou arrive sur une autre carte que celle attendue. ; Dans un relevé du sniffeur, un bloc « connecteur de bord de map » dont la Map demandée diffère de la Map d'arrivée (passage par une carte intermédiaire). Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 01 — Transition de carte qui échoue (« Unknown map transition », joueur bloqué au bord)

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\01-transition-de-carte.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : câblage du monde. Fréquence : très élevée (septembre 2026). Difficulté pour l'IA locale : moyenne.*

## Symptômes reconnaissables
- Le client affiche **« Unknown map transition »** quand le joueur marche vers le bord d'une carte.
- Le joueur reste bloqué au bord, ou arrive sur une autre carte que celle attendue.
- Dans un relevé du sniffeur, un bloc « connecteur de bord de map » dont la **Map demandée diffère de la Map d'arrivée** (passage par une carte intermédiaire).

## Comment ça marche dans le serveur
1. Le client envoie `ChangeMapMessage` avec **l'identifiant de voisin écrit dans SON fichier de carte (.dlm)** : c'est la colonne brute `LeftMap` / `RightMap` / `TopMap` / `BottomMap` de la table `maps`. Il n'annonce jamais la destination finale.
2. Le serveur calcule la destination dans `MapsManager.GetNeighbourMapId` : il lit d'abord la table d'override **`map_scroll_actions`** (`TopMapId`, `LeftMapId`, `BottomMapId`, `RightMapId`) et retombe sur la colonne brute quand l'override vaut 0.
3. La cellule d'arrivée est déduite par `GetNeighbourCellId` : +532 vers le haut, −532 vers le bas, +27 vers la gauche, −27 vers la droite.
4. Le gestionnaire est `Handlers/Roleplay/Maps/MapsHandler.cs`, méthode `HandleChangeMap`. Depuis le 3 septembre 2026, il **valide la demande avec la même résolution** qu'il utilise pour calculer (avant, il ne comparait qu'aux colonnes brutes : 3 385 bords où l'override diffère de la colonne étaient refusés).

## Les trois causes habituelles
| Cause | Comment la reconnaître | Correction |
|---|---|---|
| **A. La carte d'arrivée n'existe pas dans `maps`** (« sortie morte », 1 178 relevées par l'audit du cartographe le 30 août) | `SELECT Id FROM maps WHERE Id = <cible>` ne rend rien | Importer la carte depuis le client. **Pas par SQL** : `maps.Cells` et `maps.Elements` sont des blobs protobuf écrits par Giny.ORM. Passer par `Managers/Alteres/OneAirMapImport.cs` (idempotent, ne réécrit jamais une carte présente) alimenté par `client/extract-league-maps.py` — lire l'en-tête du fichier pour la procédure. |
| **B. L'override `map_scroll_actions` est faux ou incomplet** | `SELECT * FROM map_scroll_actions WHERE MapId = <départ>` pointe une carte absente ou incohérente avec le client | `UPDATE map_scroll_actions SET <Direction>MapId = <bonne carte> WHERE MapId = <départ>` — avec `WHERE`, après sauvegarde. Les records sont chargés au démarrage : **rechargement du World nécessaire**. |
| **C. La colonne brute de `maps` pointe une carte absente et il n'y a pas d'override** | l'override n'existe pas, et la colonne brute vise une carte introuvable | Ajouter une ligne d'override dans `map_scroll_actions` vers la bonne carte (la carte voisine réelle se lit dans `map_positions` : même X/Y ±1, même sous-zone). |

## Étapes
1. **Obtenir les données du ticket** : carte de départ (Nykaro colle « Map X | Cell Y | Subarea Z », commande `.cell`), direction, et si possible le relevé du sniffeur sur le serveur de référence.
2. **Lire la base** (lecture seule) :
   ```sql
   SELECT Id, LeftMap, RightMap, TopMap, BottomMap FROM maps WHERE Id = <départ>;
   SELECT * FROM map_scroll_actions WHERE MapId = <départ>;
   SELECT Id FROM maps WHERE Id IN (<chaque voisin cité ci-dessus>);
   SELECT * FROM map_positions WHERE Id = <départ>;   -- X, Y, Name : pour retrouver le voisin réel
   ```
3. **Classer** dans A, B ou C avec le tableau ci-dessus. Si aucun ne colle : dire « je ne sais pas » et donner les quatre résultats de requêtes à Claude.
4. **Corriger en local** (jamais en prod sans Nykaro), rechargement du World local (`scripts/retest.sh`).
5. **Preuve** : `.gotomap <départ>`, marcher vers le bord, vérifier la carte et la cellule d'arrivée. Donner à Nykaro les deux commandes de contrôle : `.gotomap <départ>` puis le bord à franchir.
6. **Chercher les frères** : une carte cassée en cache souvent d'autres. Lancer l'audit du cartographe (`alterya-doc/outils/cartographe`, bouton *Audit serveur*, catégorie « Sortie morte ») et grouper les corrections avant un seul rechargement.

## Pièges connus
- « Map demandée ≠ Map d'arrivée » dans le sniffeur = passage par une carte intermédiaire qui manque peut-être chez nous (cause A sur l'intermédiaire, pas sur la destination).
- Le cartographe (`cartographe.py`) interroge **la VM par SSH** par défaut (`ALTERYA_VM`) : pour auditer la réplique locale, régler la variable ou lire la base locale directement.
- Ne pas confondre avec une **porte** (élément cliquable) ni une **étoile de sortie au sol** : voir la recette 02.

## Références
- Fiches : ALT-048 (soleil, cas voisin), journal `alterya-doc/journal/2026-09-03.html`, sessions des 3 et 4 septembre (« Unknown map transition », cartes 191102980, 95422468, 137228).
- Code : `MapsHandler.HandleChangeMap`, `MapsManager.GetNeighbourMapId`, `Records/Maps/MapScrollActionRecord`, `OneAirMapImport`.
- Outils : `.cell`, `.gotomap`, sniffeur (`alterya-doc/outils/sniffeur`), cartographe.
