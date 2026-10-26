---
name: sniffeur-connecteurs
description: >-
  A utiliser quand une porte, un soleil, une entree de zone, un PNJ ou un bord de carte manque ou envoie au
  mauvais endroit sur Alteria, et qu'il faut relever ce que fait le vrai jeu sur un serveur de reference
  (Otopia, Retrozia, Arcadia) : explique le sniffeur maison (alterya-doc/outils/sniffeur), comment Nykaro le lance,
  comment lire une fiche « Connecteurs releves » et comment la transformer en commandes .sun / .gotomap ou en
  correction de base. Aussi quand Nykaro colle un relevé « # Connecteurs releves ».
---

# Le sniffeur de connecteurs

Outil Python maison dans `D:\Dofus Osatopia\alterya-doc\outils\sniffeur\`. Il s'intercale entre un client Dofus 2
et son serveur, decode le protocole (tables 2.68, 2.69, arcadia) et produit une **fiche de releve** : pour chaque
passage fait par Nykaro en jeu, la carte de depart, la cellule, l'element clique (ou le PNJ), la carte et la
cellule d'arrivee. C'est la seule facon d'obtenir la « verite » d'un connecteur : Ankama ne la livre pas, et
sur les serveurs de reference Nykaro n'est pas administrateur (pas de `.doors`).

## Qui fait quoi
- **Nykaro** lance le sniffeur (un `.bat` par serveur sur le Bureau ou dans le dossier), joue, clique
  « demarrer » / « stop » sur la page web, puis **colle la fiche** dans la conversation.
- **Toi** : tu lis la fiche et tu rends les commandes a taper sur Alteria, ou la correction en base.
  Tu n'as pas besoin de lancer quoi que ce soit.

| Profil | Lanceur | Page web |
|---|---|---|
| Alteria (prod, pour relever chez nous) | `Sniffeur Alteria.bat` | http://127.0.0.1:8771 |
| Retrozia | `Sniffeur Retrozia.bat` | http://127.0.0.1:8770 |
| Otopia | `Sniffeur Otopia.bat` | voir `LISEZ-MOI.md` § « en un clic » |
| Arcadia 2.73 | `Sniffeur Arcadia.bat` | http://127.0.0.1:8772 |

Deux modes : **natif** (le client annonce lui-meme sa destination, a essayer en premier) et **proxy**
(si le client ne l'honore pas ; impossible sur Otopia dont le SWF verifie la signature de l'hote).

## Lire une fiche et repondre
La procedure complete, autonome, est dans **`PASSATION-IA.md`** du meme dossier : lis-la avant de repondre a un
releve. L'essentiel :
- bloc **« element interactif »** = porte cliquable → `.gotomap <Map de depart>` puis
  `.sun <Element interactif> <Map d'arrivee> <Cellule d'arrivee>` ; reponse attendue « Sun added on element … » ;
- bloc **« connecteur de bord de map »** → rien a faire (recette 01 si le bord est casse chez nous) ;
- **« Cellule d'arrivee : non observee »** → demander de refaire le passage en faisant un pas, ou deduire de
  l'aller-retour en le disant ; **jamais une cellule inventee** ;
- **etoile de sortie au sol** (POINT_OUT_AN_EXIT, « (marchable) STATE », 0 active / 1 desactive) → **pas de
  `.sun`** : correction en base + rechargement, a signaler ;
- bloc **« action de PNJ »** / « PNJ releves » → template a recreer, cellule, action ; le template doit exister
  dans les d2o du client (recette 03) ;
- « Map demandee ≠ Map d'arrivee » sur un bord → passage par une carte intermediaire qui manque peut-etre chez nous.

## Verifier que l'outil marche
`python test-a-blanc.py` (banc d'essai, doit tout passer) ; `journaux/<profil>/journal-*.jsonl` contient le detail.

## References
- `LISEZ-MOI.md` (mode d'emploi complet), `GUIDE-BRANCHER-UN-SERVEUR.md` (ajouter un serveur de reference),
  `REPRENDRE.md` (etat et lecons : Otopia, Retrozia), `PASSATION-IA.md` (lire une fiche → commandes).
- Recettes 01 (transition de carte), 02 (connecteur interactif), 03 (PNJ).
