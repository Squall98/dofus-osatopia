# Cartographe Altérya

Outil de relevé des corrections de cartes : on charge le contenu **réel** d'une map
(sorties, portes, zaaps, PNJ), on clique les cellules, on exporte, Claude applique.

## Lancer

**Double-clic sur `Cartographe.bat`.** Une fenêtre noire s'ouvre et reste ouverte,
le navigateur s'ouvre sur l'outil. C'est tout — rien à installer, aucune commande.

La fenêtre noire est le serveur : **la laisser ouverte** pendant qu'on travaille,
la fermer quand on a fini.

En haut de l'outil, un voyant indique l'état :
`● serveur connecté` (tout va bien) · `● VM injoignable` (SSH KO) ·
`● mode hors-ligne` (la page a été ouverte sans passer par le .bat).

## Se servir

1. **Taper l'ID de la carte OU ses coordonnées**, puis `Entrée`.
   Le champ accepte les deux : `212861957`, ou `2,-15` (aussi `2 -15`, `[2,-15]`).
   Sur des coordonnées, les cartes correspondantes sont proposées — il y a
   souvent l'extérieur **et** ses intérieurs. `Entrée` dans les cases X ou Y fait
   la même chose.
2. L'outil dessine alors **la carte telle qu'elle est vraiment** :
   - les cases **creuses** (non marchables) sont sombres, le **sol** est clair — on
     reconnaît la carte du jeu ;
   - les **cellules de sortie** ressortent en vert sur les bords ;
   - les cellules occupées par un élément sont en **bleu**, en **pointillés** celles dont
     l'élément n'a **aucune action configurée** (souvent une entrée à brancher) ;
   - les **4 sorties** en dessous : vert = elle existe (cliquable, on saute sur la carte
     voisine), **rouge = aucune sortie**, et le nombre de cellules de sortie est indiqué.
     Une sortie verte dont la carte d'arrivée n'existe pas est une **sortie morte** :
     l'analyse la signale.
3. **🔎 Analyse de la carte** liste les défauts détectés automatiquement, avec un bouton
   **Corriger** qui pré-remplit l'entrée du relevé.
4. **Cliquer une cellule** → la fenêtre rappelle ce qui s'y trouve déjà, puis on choisit
   **Ajouter / Corriger / Supprimer** et le type (Sortie, Zaap, Ressource, PNJ, Monstre,
   Autre).
5. **Zone autour de [X,Y]** (colonne de droite) : les cartes voisines ; un carré en
   **pointillé = un trou**, aucune carte à ces coordonnées. Cliquer y saute.
6. Deux audits, avec « Ouvrir » pour sauter sur la carte fautive :
   - **🔎 Auditer cette zone** — analyse **approfondie** de la sous-zone chargée
     (~2 s). C'est celle-ci qu'on utilise au quotidien : elle décode la forme des
     cartes, donc elle voit les sorties mortes.
   - **🔎 Audit serveur** — les 12 111 cartes. Rapide par défaut ; le mode
     approfondi prend ~2 min.

   L'audit est un **diagnostic en lecture seule** : il ne remplit pas le relevé
   (le relevé, ce sont *tes* corrections, celles que tu cliques sur la carte).

   **Ses résultats arrivent en groupes cochables**, par type de défaut puis par
   zone, avec le compte de chacun. On coche ce qu'on veut traiter, puis
   **📋 Copier la sélection** : le texte produit ne contient que ces groupes-là,
   en détail complet. `Tout cocher` / `Rien` / `Les 5 plus gros` pour aller vite.

   Le bouton **📋 Synthèse** (dans l'en-tête) donne la vue d'ensemble : répartition
   par type, zones les plus touchées, quelques exemples — utile pour décider par
   où commencer quand l'audit remonte des milliers de cas.
7. Trois façons de conclure :
   - **📋 Copier le rapport** → un texte lisible, groupé par zone, à coller dans la
     discussion (le bouton **JSON** à côté donne le format machine, pour `apply-fix.py`) ;
   - **Voir le SQL** → les ordres qui seraient exécutés, sans rien écrire ;
   - **Appliquer sur la VM** → sauvegarde de la base puis exécution.

⚠️ **Appliquer écrit en base, mais le jeu ne change qu'au redémarrage du World**
(`./scripts/reload-now.sh`), déclenché par Nykaro — on peut donc empiler plusieurs
corrections et ne recharger qu'une fois.

Le relevé est **sauvegardé automatiquement** dans le navigateur : on peut fermer et
reprendre plus tard.

## ⛔ LA RÈGLE À NE JAMAIS OUBLIER

**Les colonnes `LeftMap` / `RightMap` / `TopMap` / `BottomMap` doivent recopier
EXACTEMENT les voisines déclarées par le CLIENT** (`.dlm`, champs
`leftNeighbourId`…). Elles ne se corrigent pas.

Quand le joueur change de carte, son client envoie `ChangeMapMessage` avec **l'id
de voisine qu'il lit dans ses propres fichiers**. `MapsHandler.HandleChangeMap`
compare cet id aux quatre colonnes ; s'il ne correspond à aucune, le joueur reçoit
**« Unknown map transition »** et ne bouge pas.

### Ce qui est arrivé le 30 août 2026

Ces ids ressemblent à du remplissage arithmétique (id ±1, ±257) et beaucoup
pointent vers des cartes absentes de la base. J'en ai conclu qu'ils étaient faux,
et j'ai « réparé » 2 067 sorties en les faisant pointer vers la carte
géographiquement voisine, retrouvée par ses coordonnées.

**Résultat : les changements de carte cassés en production**, sur Astrub notamment.
Il a fallu remettre 1 636 cartes sur les valeurs du client et recharger le World.

Ce que la vérification aurait montré si je l'avais faite AVANT d'écrire : sur
60 cartes tirées au hasard, **232 voisines identiques entre base et client, 8
différentes** — et les 8 étaient mes propres modifications.

> **Avant toute écriture dans ces colonnes : comparer au `.dlm` du client.**
> Une sortie qui ne mène nulle part parce que la carte d'arrivée n'existe pas est
> un **constat**, pas un défaut réparable par relinkage.

## Ce que l'outil détecte, et ce que ça vaut

| Défaut | Ce que ça veut dire | Relevé |
|---|---|---:|
| `sortie_morte` | des cellules de sortie existent, mais la carte d'arrivée n'existe pas en base — le joueur marche au bord et reste bloqué | **1 178** |
| `porte_sans_cible` | porte vers une carte inexistante — **écarté par défaut**, ce sont des entrées de maisons | 40 |
| `retour_casse` | A mène à B, mais B ne revient pas vers A | 0 |
| `entree_manquante` | des cellules de sortie, mais aucune voisine déclarée | 0 |
| `voisine_absente` | sortie déclarée vers une carte jamais importée — **écarté par défaut** | 27 474 |

⚠️ **`sortie_morte` est un CONSTAT, pas une liste de tâches.** Ces 1 178 bords
mènent vers des cartes qui n'existent nulle part — vérifié dans les assets du
client : sur 1 077 destinations manquantes, **2 seulement** y figurent. Il n'y a
pas de gisement à récupérer, et surtout **pas de correction automatique à en
tirer** (cf. la règle ci-dessus).

Trois autres contrôles ont été retirés après mesure, et ils méritent d'être connus :

- Un **`retour_casse` sans cellule de sortie de ce côté** n'est pas un bug : le lien
  existe sur le papier, personne ne peut l'emprunter.
- Un **élément sans action** n'est pas un défaut : **25 250 des 44 036 éléments
  posés (57 %)** n'en ont aucune, ce sont les décors.
- Les **40 portes mortes** sont des **entrées de maisons**, vérifiées une par une :
  aucune de leurs 35 destinations n'existe (ni en base ni dans le client), la base
  n'a **aucune table `houses`** et le code **aucune classe de gestion des maisons**.
  Rien ne les distingue structurellement des 2 209 portes saines du même type
  (`USE114`), d'où l'exclusion en bloc plutôt qu'un filtre par type, qui aveuglerait
  le contrôle.

### Ce qui a réellement été gagné le 30 août

**6 cartes importées** depuis les assets du client (5 au Massif de Cania, 1 en Baie
de Sufokia) : elles existaient côté client, manquaient en base, et **touchaient le
monde connu** — donc atteignables. `client/importer-maps.py` porte la méthode,
avec un encodeur de blobs validé par aller-retour byte-à-byte (393/393).

Les 14 cartes de la Ligue d'Osatopia, elles, ont été écartées : leurs 56 liens
pointent tous vers des cartes qui n'existent nulle part, aucune ne touche le monde
connu. Les importer aurait ajouté du contenu inatteignable.

## Comment ça marche

| Pièce | Rôle |
|---|---|
| `Cartographe.bat` | lance le serveur local (double-clic) |
| `cartographe.py` | sert la page et interroge la VM **par SSH** (aucune dépendance Python) |
| `cartographe.html` | l'outil lui-même |
| `scripts/dump-map.py` **sur la VM** | contenu réel d'une carte + analyse de ses défauts |
| `scripts/audit-maps.py` **sur la VM** | passe les 12 000 cartes en revue |
| `scripts/apply-fix.py` **sur la VM** | traduit le relevé en SQL, et l'applique (avec sauvegarde) |

⚠️ La cellule d'un élément interactif n'est pas dans `interactive_skills` : elle vit dans
le blob protobuf `maps.Elements` (champ 1 = Identifier, champ 2 = CellId). `dump-map.py`
le décode — c'est ce qui permet de poser les portes et zaaps sur la grille.

La **forme** de la carte vient du blob `maps.Cells` (`LosMov` bit 1 = non marchable,
bit 128 = cellule de récolte ; `MapChangeData` bits 1/4/16/64 = sortie droite/bas/
gauche/haut). L'outil dessine donc le vrai relief de la carte et ses vraies sorties —
mais pas les **décors**, qui vivent dans les assets du client et ne peuvent pas être
embarqués ici. C'est le **numéro de cellule** qui compte pour appliquer une correction.

## Si ça ne marche pas

- **`py` introuvable** → installer Python, ou lancer `python cartographe.py`.
- **VM injoignable** → vérifier que `ssh root@IP-DU-SERVEUR` passe depuis cette machine.
- **Page ouverte sans le .bat** (mode hors-ligne) → le chargement bascule sur un
  collage manuel : `ssh root@IP-DU-SERVEUR "cd /opt/oneair && python3 scripts/dump-map.py <mapId>"`.
