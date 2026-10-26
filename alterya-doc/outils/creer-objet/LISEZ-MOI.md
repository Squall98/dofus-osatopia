# creer-objet — objets, consommables et panoplies (mis à jour le 18 septembre 2026)

## Interface HTML (la voie normale)
`Creer-un-objet-HTML.bat` → `http://127.0.0.1:7820` (serveur local `serveur-objets.py`, page `index.html`).

- **Équipement** : stats du jeu (autocomplétion), textes libres (`#1` = la valeur ; sans `#1` = texte seul ;
  vert, rouge si le texte commence par « - »), icône glissée (tout format), modèle depuis le catalogue,
  ou modification en place d'un objet du jeu (original gardé dans `fiches/originaux/`).
- **Objet à effet** : préréglages (potion de soin, pain, parchemin d'XP, de caractéristique, bourse de kamas,
  potion de rappel, parchemin de titre, d'émote), plusieurs effets par objet, titre et émote choisis dans une
  liste, niveau minimum pour l'utiliser (critère `PL>N`). Effets gérés par le serveur uniquement.
- **Bonbon** (dans Objet à effet, genre « Bonbon ») : bonus du jeu pendant N combats. L'outil crée DEUX objets,
  comme les Shigekax : la friandise (type 42, critère `PO!<id du goût>`) et son « goût » caché (type 28, bonus +
  effet 811 dont la durée vit dans `value`). Demande le code serveur `OneAirShigekax.IsCandyWithTaste`
  (local seulement au 18 septembre). Un seul exemplaire actif à la fois, pas en combat.
- **Familier / Monture** : un objet (type 18 familier, 121 montilier) + une apparence envoyée par le serveur
  (colonne `items.Look`, ex. `{563|||60}` = squelette du Bouftou à 60 %). Apparence au choix : n'importe quel
  monstre du client (familier), un montilier existant (montilier), un numéro de squelette, ou un fichier `.swl`
  fabriqué ailleurs, que la page installe dans `bones0_27.d2p` sous un numéro libre (40000-49999) via
  `client/patch-pet-sprites.py` (copie gardée dans `squelettes/`). Rien à ajouter au client pour un monstre existant.
- **PNJ** : ajouté aux `Npcs.d2o` et `NpcMessages.d2o` du client (sinon ni nom ni clic), et en base dans `npcs`,
  `npc_spawns`, `npc_actions` (TALK, BUYSELL), `npc_replies`. Il parle (accueil + réponses : fermer, autre message,
  donner un objet ou des kamas, téléporter, banque) et/ou vend une liste d'objets au prix de l'objet. Apparence d'un
  PNJ du jeu (look client en hexadécimal + look serveur en décimal) ou d'un monstre. Pose : dernière position d'un
  personnage, ou carte + cellule ; ensuite `.mvnpc <pose>` en jeu. Ids : PNJ 8000-8999, messages/réponses/poses 9000001+.
- **Monstre** : clone d'un monstre du jeu. Client : `Monsters.d2o` (nom, apparence, grades, butin, sous-zones).
  Base : `monsters` avec `Spells` recopié, `Grades` remis à l'échelle champ par champ (vie, caractéristiques, XP ;
  les valeurs négatives sont laissées à l'octet), `Drops` gardés ou non et complétés ; `monster_spawns` par
  sous-zone. La fiche porte les blobs du monstre source lus en base. Ids 20000-20999. Test : `.monsters <id>`.
- **Panoplie** : pièces = objets créés ici **ou objets du jeu** (catalogue en mode sélection), bonus par nombre
  de pièces (bouton « reprendre le palier précédent »). Une **panoplie du jeu se charge par son nom ou par « Parcourir les panoplies du jeu »** et se
  modifie (nom, pièces, bonus) ; son original est gardé dans `fiches/originaux/panoplie-<id>.json`.
  Un objet du jeu rattaché à une panoplie ne change que de champ `itemSetId` (contrôle à l'octet).
- Catalogue : familles du panel admin, recherche, plusieurs caractéristiques à la fois (toutes exigées).
- Objets créés : modifier, Dupliquer, Prod (prépare un lot `transfert/`, rien n'est déployé), Suppr.

Règles : jeu **fermé** pour créer ; texte libre ou panoplie = redémarrage automatique du World local ;
sinon `.items` en jeu. Donner : `.item <id> 1`. Vider le sac : `.reloadcmds` puis `.videinv`.

## Ligne de commande (ce que la page appelle)
`python creer-objet.py <fiche.json> [--client D:/OneAir-Local] [--sql] [--base] [--controle]`
Fiche : `effets_maison`, `objets` (`utilisable`, `criteres`, `panoplie`, `icone_png`…), `liens`
(objet du jeu → panoplie), `panoplies`, `pnjs`, `monstres`, `alteres`. Dans `monstres`, **`base` est facultatif** :
sans lui, les blobs et colonnes du monstre source sont lus dans la base locale. Un fichier client verrouillé donne
« FERME LE CLIENT DOFUS », jamais une trace Python, et ne laisse aucun `.tmp`. Tout ce qui existe déjà est **remplacé** (client : nouvelle version
indexée ; base : upsert ou `UPDATE … WHERE Id=`). Sauvegardes `.bak-creer-objet-<date>` côté client.

## À venir (ordre convenu le 18 septembre)
## Altéré (ligne de commande, 18 septembre)
Un altéré, c'est six pièces qui se pointent : monstre → gabarit → certificat → sort d'invocation → entrée
`Modsters.d2o` → illustration. La fiche les orchestre :

```json
"monstres": [{"id": 7714, "source": 7522, "nom": "Nyx", "look": "{4946|||100}"}],
"objets":   [{"id": 32700, "modele": 28816, "nom": "Nyx", "type": 293, "niveau": 80, "icone": 0,
              "utilisable": true, "effets": [[2875, 28600]]}],
"alteres":  [{"id": 7714, "nom": "Nyx", "rarete": 5, "monstre": 7714, "certificat": 32700,
              "sort_invocation": 28600, "sort_donneur": 26609, "modster_donneur": 26493,
              "sorts_actifs": [27151, 27152, 27153], "illustration_png": "nyx.png",
              "zones": [], "taux_capture": 0, "kroma": false}]
```

La section `alteres` pose, en plus du monstre et du certificat :
- **`Spells.d2o` + `SpellLevels.d2o`** : le sort d'invocation cloné du donneur, ses 3 niveaux repointés sur lui,
  et **l'effet 181 repointé sur NOTRE monstre** (sinon le sort invoque le monstre du donneur).
- **`Modsters.d2o`** : ce qui fait d'un monstre un ALTÉRÉ (panneau « Sorts et Altérés », équipe de six, illustration
  du certificat). ⚠️ **indexée par le SORT d'invocation**, pas par le monstre. Kroma verrouillé par la sentinelle 7949.
- **`content/gfx/modsters/<monstre>.swf`** : l'illustration, fabriquée d'après `client/make-modster-art.py` (squelette
  du donneur Flambourou 7406, symboles `Normal` et `Chroma`, la seconde en rotation de teinte). Les certificats ont
  tous `iconId = 0` : `icone_png` ne marche pas pour eux, c'est ce SWF qui fait l'image.
- **Base** : `spells`, `spell_levels`, `alteres_templates` (colonnes dans l'ordre du record, Giny.ORM lit
  positionnellement), `alteres_zones` (id déterministe `TemplateId*100000 + SubAreaId`).

Champs facultatifs : `niveaux_sort` (sinon `21000000 + sort*10 + grade`), `description_sort`, `sorts_passifs`,
`palier`, `niveau_zone`, `chance_apparition`, `rotation_kroma`. `rarete` : 0 commun, 1 rare, 2 évolution, 3 épique,
4 légendaire, 5 unique. **`kroma: true` est refusé** : la variante demande un second sort, un certificat à +150 et une
seconde illustration, pas encore fait.

Plages mesurées : objets ≤ 32767 (≤ 32617 si Kroma un jour), monstres 7714+, sorts hors 27450-27999, bones 16200+.
Exemple prêt à lancer : `transfert/nocturnyx/nyx-client.json` (complète le côté client de ton Nyx).

## Avant de modifier la page
Vérifier la syntaxe du script : extraire le `<script>` et `node --check`. Une apostrophe dans une chaîne
JavaScript a déjà cassé toute la page une fois.

---

# Les sorts de combat (18 septembre 2026)

Nouvel onglet **✨ Sort de combat**, et nouvelle section `sorts` dans les
fiches. L'outil sait désormais fabriquer un sort maison de bout en bout :
la base, le client, l'icône, et l'effet visuel.

## Par la page

`http://127.0.0.1:7820` → onglet **Sort de combat**. On donne un nom, un coût
en PA, une portée, un taux de critique, une zone, et une liste d'effets. La
création écrit la fiche, l'applique, et **recharge le World local** (les sorts
sont lus au démarrage — 2 à 4 min).

Les identifiants sont pris dans **28650-28999**, une plage vérifiée libre des
deux côtés. `28606-28649` est laissée au travail à la main.

## Par une fiche

Modèle complet et commenté : `fiches/exemple-sorts-de-nyx.json` — ce sont les
trois sorts de Nyx, refaits avec l'outil.

```bash
py -3 creer-objet.py fiches/ma-fiche.json --controle   # montre le SQL
py -3 creer-objet.py fiches/ma-fiche.json --base       # applique
```

## Le contrôle qui protège tout le reste

Le format des effets de sort n'est documenté nulle part : il a été relevé dans
le code de Giny. L'outil **refuse d'écrire** tant qu'il ne reproduit pas, à
l'octet près, les deux blobs réels du sort **Macula** (27198) :

```
controler_encodeur_de_sorts()   # appelé avant toute écriture
```

Et il fait mieux : la fiche d'exemple **reproduit exactement** les six rangs
des sorts de Nyx tels qu'ils sont en base, prouvés en jeu.

## Les trois garde-fous, et pourquoi ils existent

**1. Tout effet doit porter une zone.** `ZoneManager.BuildZone` rend `null` sur
une zone vide, et `GetAffectedCells()` la déréférence aussitôt : l'exception
part du *constructeur* du gestionnaire, donc avant tout effet. Le sort est
lancé, et **ni animation ni dégât n'arrivent**, sans la moindre erreur à
l'écran. `P1` = la cible seule, `C2` = cercle de 2.

**2. Un sort de zone ne peut pas exiger une cible.** `NeedTakenCell` réclame un
combattant *sur la case visée* ; sur un sort de zone, viser une case vide à
côté d'un monstre est alors refusé — et **l'aperçu de la zone s'affiche quand
même**, parce qu'il est dessiné par le client sans rien demander au serveur. Un
refus qui montre son aperçu ressemble exactement à un sort qui part sans faire
de dégâts. L'outil déduit ce réglage de la zone et refuse la combinaison
absurde.

**3. Un identifiant de sort tient sur 32767** (le serveur route les GID en
`short`).

## Ce que l'outil N'ÉCRIT PAS, exprès

`spells.Category`, laissée à `None`. Elle appartient au moteur :
`OneAirSpellCategorizer` remplit au démarrage toute catégorie restée à `None`
en la **dérivant des effets**, puis la réécrit en base. Une valeur posée par
l'outil serait défaite au boot suivant.

C'est aussi pourquoi la plage d'identifiants **doit rester dans 26000-28999** :
c'est celle que le catégoriseur balaie. Hors d'elle, la catégorie reste `None`,
et comme c'est le **seul** critère de l'IA de Giny, un monstre non piloté par un
humain ne lancerait jamais le sort.

## Ce qui reste à la main

**Donner le sort à un altéré.** Il faut l'ajouter aux deux listes, qui sont
indépendantes :

- côté serveur `monsters.Spells` — ce que l'altéré peut lancer **en combat** ;
- côté client `Modsters.d2o.modsterActiveSpells` — ce que le **panneau**
  « Sorts et Altérés » affiche.

Changer l'une sans l'autre donne les bonnes icônes en combat et les mauvaises
dans le panneau (constaté en jeu sur Nyx).

## Au passage : `ForgettableSpells.d2o`

La section `alteres` pose maintenant aussi l'entrée `ForgettableSpells.d2o`,
qui appaire le sort d'invocation au certificat. Sans elle, l'altéré s'invoque
mais **l'interface ne le range dans aucun onglet**.

## Les icônes de sort

Un PNG, ramené en **128×128**, posé dans la dernière archive de la chaîne
`content/gfx/spells/spells0*.d2p` (celle qui ne pointe sur rien) via
`client/d2p_ecrire.py`. Tout est relu après écriture : un index faux ne casse
pas le client, il fait **disparaître des icônes au hasard**.

## L'effet visuel

Le `targetGfxId` : l'animation d'impact jouée sur la cible. Se choisit sur la
planche `alterya-doc/pages/EFFETS-DE-SORT.html` (1 916 effets animés).
`animId` (le geste du lanceur) est laissé à 0 : une créature maison dont les
animations dérivent du cycle de marche n'a pas de vrai geste d'attaque.
