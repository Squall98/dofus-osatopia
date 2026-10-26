# Créer un Altéré maison, de A à Z

**Alterya — Dofus 2.69, saison Osatopia 2. Émulateur Giny + couche OneAir.**

Ce document décrit **tout** ce qu'il faut faire pour ajouter au serveur un
Altéré qui n'existe ni chez Ankama ni dans le dump : son monstre, son
apparence 3D, son certificat, son sort d'invocation, ses sorts de combat, et
leurs effets visuels.

Il est écrit pour qu'une IA ou une personne qui n'a pas participé puisse le
**refaire du début à la fin**. Il ne suppose aucune connaissance de la
session où Nyx a été fabriqué ; il en tire seulement les pièges, qui ont tous
été payés en jeu.

Le cas de référence est **Nyx**, premier altéré entièrement maison, fabriqué
le 18 septembre 2026. Ses fichiers sont dans
`alterya-doc/transfert/nocturnyx/` et servent de modèle de travail.

> **Tout ce qui suit est LOCAL** : base Docker locale et client de test
> `D:\OneAir-Local`. Rien de tout ça n'est déployé sur la VM de production.
> Passer en prod est un chantier à part, résumé au chapitre 9.

---

## Table des matières

1. [Ce qu'est un Altéré, techniquement](#1-ce-quest-un-altéré-techniquement)
2. [Les outils et les environnements](#2-les-outils-et-les-environnements)
3. [Fabriquer le sprite de combat](#3-fabriquer-le-sprite-de-combat)
4. [Créer le monstre et son certificat](#4-créer-le-monstre-et-son-certificat)
5. [Le côté client : rendre l'altéré visible et jouable](#5-le-côté-client--rendre-laltéré-visible-et-jouable)
6. [Créer ses sorts de combat](#6-créer-ses-sorts-de-combat)
7. [Les effets visuels](#7-les-effets-visuels)
8. [Le catalogue des pièges](#8-le-catalogue-des-pièges)
9. [Passer en production](#9-passer-en-production)

---

## 1. Ce qu'est un Altéré, techniquement

Un Altéré n'est pas un objet unique : c'est **six choses qui doivent toutes
exister et se pointer les unes les autres**, réparties entre le serveur et le
client. Il suffit qu'une seule manque pour que tout ait l'air de marcher sauf
un détail, sans la moindre erreur nulle part.

| Pièce | Où | Sans elle |
|---|---|---|
| Le **monstre** | base `monsters` + client `Monsters.d2o` | globe violet muet en combat, ou rien du tout |
| Le **template d'altéré** | base `alteres_templates` | le moteur Osatopia ne le connaît pas |
| Le **sprite de combat** | client `content/gfx/sprites/bones0_*.d2p` | invisible en combat |
| Le **certificat** | base `items` + client `Items.d2o` | rien à ramasser, rien à double-cliquer |
| Le **sort d'invocation** | base `spells`/`spell_levels` + client `Spells.d2o`/`SpellLevels.d2o` | on ne peut pas l'invoquer |
| L'**entrée Modsters** | client `Modsters.d2o` | absent de l'onglet « Sorts et Altérés » |

Et pour qu'il soit **rangé** dans le bon onglet, il faut en plus une entrée
dans `ForgettableSpells.d2o` (côté client).

### La règle qui explique la moitié des pièges

> **Le client ne peut afficher que ce que SES propres fichiers de données
> décrivent.** Le serveur ne « pousse » ni un monstre, ni une icône, ni un nom,
> ni une liste de sorts dans un panneau. Il envoie des identifiants ; tout le
> reste est lu dans les `.d2o` et les `.d2i` installés chez le joueur.

Corollaire permanent : **chaque ajout se fait DEUX fois**, côté serveur et
côté client, et les deux doivent dire exactement la même chose.

### Vocabulaire

Le client ne dit jamais « Altéré ». Il dit **`modster`**. Cherchez toujours le
mot du **code**, jamais celui du joueur : une recherche sur « Altéré » dans les
d2o ne rend rien.

---

## 2. Les outils et les environnements

### Les chemins

| Quoi | Où |
|---|---|
| Sources serveur | `serveur-alteria/oneair/server/giny/Sources/` |
| Outils client (Python) | `serveur-alteria/oneair/client/` |
| Client de test | `D:\OneAir-Local` |
| Dossier de travail d'un altéré | `alterya-doc/transfert/<nom>/` |

### Piloter la réplique locale

```bash
cd serveur-alteria/oneair
docker compose ps
docker logs giny-world --tail 200
./scripts/save-world.sh          # TOUJOURS avant une manipulation de base
./scripts/retest.sh              # relance le World et attend qu'il soit ONLINE
docker compose build auth        # ⚠️ auth, PAS world — ils partagent l'image
```

Lire la base (le mot de passe reste dans l'environnement du conteneur, on ne
l'écrit jamais sur la ligne de commande) :

```bash
docker exec giny-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" \
  --default-character-set=utf8mb4 -D giny_world -e "SELECT ..."'
```

### Les bibliothèques Python du client

Toutes dans `serveur-alteria/oneair/client/` :

| Module | Ce qu'il fait |
|---|---|
| `d2o.py` | lit n'importe quel `.d2o` ; **n'écrit qu'à longueur d'octets constante** |
| `d2i.py` | lit les traductions `i18n_fr.d2i` |
| `d2p.py` | lit les conteneurs `.d2p` (sprites, icônes, cartes) |
| `d2p_ecrire.py` | **grave** un `.d2p` (cf. §7) |

Et l'outil de Nykaro, `alterya-doc/outils/creer-objet/creer-objet.py`, qui
apporte les primitives d'**écriture** : `read_with_cids`, `serialize`,
`d2o_append`, `d2i_append`, `cle_texte`, `backup`, `write_atomic`.

> **`d2o_append` REMPLACE une clé déjà présente** : son entrée d'index pointe
> vers la nouvelle version, l'ancienne reste dans le fichier, orpheline et
> inoffensive. C'est ce qui permet de **corriger** une entrée sans jamais rien
> restaurer. Un script de patch bien écrit compare l'entrée en place à celle
> qu'il veut, et ne réécrit que ce qui diverge.

### L'API d'audit — l'instrument qui tranche

```
http://127.0.0.1:19000/OneAirAudit/sort?id=28601
```

Elle rend un sort **tel que le SERVEUR le lit** : rangs, effets, zones,
cibles, déclencheurs, et surtout `lecteur: true/false` — est-ce qu'un
gestionnaire existe pour cet effet. C'est la première chose à regarder quand
un sort « ne fait rien ».

### Règles de travail non négociables

- **Rien n'est fait sans preuve en jeu.** « Le serveur a répondu » ne vaut
  rien : c'est l'effet observé à l'écran qui compte.
- **Jamais** `DELETE`, `DROP`, `TRUNCATE`, ni `UPDATE` sans `WHERE`. Un
  `UPDATE` ciblé se montre avant d'être joué.
- **Ne jamais inventer une règle que la donnée ne spécifie pas.** « Je ne sais
  pas » est une réponse acceptable.
- **Un instrument neuf ment plus souvent que le serveur qu'il mesure.** Quand
  un test échoue, soupçonner le test.

---

## 3. Fabriquer le sprite de combat

C'est la partie la plus longue, et la seule qui demande un vrai aller-retour
avec un humain.

### Le format

Un sprite de combat est un fichier **`<bones>.swl`** dans un des
`content/gfx/sprites/bones0_*.d2p`. Anatomie :

```
'L' | version (1 octet) | cadence (int32 gros-boutien)
    | nombre de classes (int32) | N × (uint16 longueur + nom UTF-8)
    | un SWF complet (CWS compressé ou FWS)
```

Les classes sont nommées `Anim<Action>_<direction>_<image>` — `AnimMarche`,
`AnimCourse`, `AnimStatique`, `AnimHit`, `AnimMort`… Le client 2.69 accepte
les versions 10 et 12.

### La chaîne, de l'image au sprite

```
illustration → Meshy (modèle 3D riggé) → render-model.py (Blender)
             → build-pet-3d.py → patch-pet-sprites.py → .d2p
```

1. **Le modèle 3D.** Meshy (abonnement Pro) produit un `.glb` riggé et animé à
   partir d'images. Compter **30 crédits par créature**, soit environ 33 par
   mois avec le forfait. Fournir plusieurs vues (face, trois-quarts, dos)
   donne un bien meilleur résultat qu'une seule.

2. **Le rendu des 8 directions.**

   ```bash
   blender -b -P client/art-pets/render-model.py -- \
       --model <chemin absolu>/creature.glb --out <chemin ABSOLU>/renders
   ```

   ⚠️ **Toujours un chemin absolu pour `--out`** : Blender résout un chemin
   relatif depuis la racine du disque, et les rendus atterrissent dans
   `C:\...` sans que rien ne le signale.

3. **L'attribution des directions — c'est un HUMAIN qui tranche.**

   ```bash
   py -3 client/art-pets/faire-planche-attribution.py <dossier de rendus> planche.html
   ```

   Ouvre la page, elle montre les 8 vues en grand avec un menu par vue. On
   répond « dans quel sens la créature regarde-t-elle **à l'écran** ». Elle
   rend une ligne du type :

   ```
   dir0=vue4 dir1=vue3 dir2=vue2 dir3=vue1 dir4=vue0 dir5=vue7 dir6=vue6 dir7=vue5
   ```

   **Pourquoi pas automatiquement** : l'azimut décrit la position de la
   CAMÉRA, pas le sens du regard, et rien ne garantit que l'azimut 45°
   corresponde à la direction 1 de Dofus. Mesurer la position de la tête range
   bien les vues de gauche à droite mais **ne distingue pas une vue de face
   d'une vue de dos** — les deux donnent une tête centrée. Il faut un œil.

4. **La construction du sprite.**

   ```bash
   py -3 client/art-pets/build-pet-3d.py <rendus> <sortie.swl> \
       --finesse 4 --directions "dir0=vue4 dir1=vue3 …"
   ```

5. **Le contrôle AVANT de pousser** — c'est la méthode qui a fait gagner le
   plus de temps :

   ```bash
   py -3 client/art-pets/faire-planche-controle.py <rendus> <hauteur px> controle.html \
       --directions "dir0=vue4 …" --finesse 4
   ```

   La page rejoue **exactement** ce que le `.swl` contiendra : les 8
   directions animées à 25 i/s, avec le cercle rouge de la case sous chacune.
   L'orientation, la fluidité et l'ancrage au sol s'y lisent d'un coup. On ne
   pousse qu'après validation.

6. **L'empaquetage** dans le `.d2p`, puis test en jeu.

### Ce qu'il faut savoir sur les directions

- **Le nombre de directions varie selon l'espèce.** Beaucoup de monstres
  d'Ankama n'ont que les directions **1 et 5** : le client fabrique 3, 7, 4 et
  0 en les **miroitant**.
- **MAIS** : pour une **invocation**, ne fournir que 1 et 5 rend le combattant
  **totalement invisible**. Le client exige la direction exacte. Il faut les
  huit.

### Les longueurs d'animation SONT la vitesse

Tout tourne à 25 i/s, en boucle. Références vanilla : Marche **18** images,
Course **12**, Statique **1**. Une marche de 30 images donne une créature qui
traîne, une de 8 une créature qui court sur place.

### Les limites connues

- Meshy ne livre **qu'une seule animation** pour un rig quadrupède (la
  marche). Les animations de coup, de mort et d'attaque doivent en être
  dérivées. Elles existent, rien ne gèle, mais ce ne sont pas de vraies
  animations.
- **Le vectoriel n'en vaut pas la peine** pour un altéré ou un familier :
  mesuré, une vectorisation des rendus donne ~671 polygones par image, soit
  14 Mo — **pire** que le bitmap. Les sprites d'Ankama sont des marionnettes
  articulées (191 formes réutilisées, 183 Ko) ; c'est une autre technique, pas
  une conversion. Le vectoriel ne se justifie que pour une **monture**, qu'on
  voit en permanence et en grand.
- **Une monture demande des ancres de cavalier** : `carried_<direction>_0` et
  `MntSelle`. Sans elles, le personnage n'est pas assis sur la bête.
  `make-pet-swf.py` ne sait pas les produire.

---

## 4. Créer le monstre et son certificat

### La méthode : cloner

On **ne crée jamais une ligne de zéro**. On clone un altéré existant proche et
on remplace ce qui doit l'être. Les blobs de Giny sont du **protobuf-net** :
un `INSERT` écrit à la main produirait des données illisibles.

Modèle de travail : `alterya-doc/transfert/nocturnyx/creer-en-base.py`, qui
crée les 7 lignes de Nyx en clonant le Gouledogue (7522). Il est idempotent et
ne fait que des `INSERT`.

Il contient une fonction qui vaut d'être reprise : `remplacer_varint()`, qui
**refuse** de substituer une valeur si les deux encodages n'ont pas la même
longueur ou si le motif n'est pas unique dans le blob. C'est le garde-fou qui
empêche de corrompre silencieusement une donnée protobuf.

### Les tables concernées

| Table | Ce qu'on y met |
|---|---|
| `monsters` | le monstre, ses grades, sa liste de sorts |
| `alteres_templates` | ce qui en fait un Altéré (rareté, taux de capture, certificat, sort d'invocation) |
| `items` | le certificat d'adoption |
| `spells` / `spell_levels` | le sort d'invocation |

### Les identifiants : les contraintes à respecter

**32767, d'où ça vient.** C'est 2¹⁵ − 1 : le plus grand nombre qui tient dans
un entier sur deux octets **signé** (`short`). Au-delà, la valeur ne lève pas
d'erreur, elle **repasse en négatif** — d'où des symptômes toujours muets.

- **Les SORTS ne peuvent pas dépasser 32767.** Limite dure, des deux côtés :
  `spells.Id` est un `smallint` en base et `SpellRecord.Id` un `short` en C#.
  Un sort à 40 000 ne peut littéralement pas exister.
- **Les OBJETS n'ont PAS cette limite de stockage** : `items.Id` est un
  `bigint`, `ItemRecord.Id` un `long`, `AbstractItem.GId` un `int`, et le
  protocole écrit `objectGID` en VarInt sur un `int`.
- **Rester quand même ≤ 32767 pour un objet, par prudence.** Plusieurs
  chemins manipulent encore un GId en `short` (buffs de boutique, croquettes).
  Un objet au-delà marcherait *presque* partout, et le « presque » se paierait
  en jeu, en silence. Nyx utilise **32700**.

> **Correction du 19 septembre 2026.** Ce guide affirmait « le serveur route
> les GID en short » comme une règle générale : c'est faux. Le cas réel
> rencontré était précis — la boutique PNJ, dont la méthode d'achat prenait un
> `short` : un certificat à 33000 débordait en négatif et **toute la boutique
> échouait à s'envoyer**, laissant le client figé « en dialogue », sans erreur.
> Le dépôt `hystoriadev/alterya` a depuis élargi `Buy` en `int`.
- **Corollaire** : un certificat Kroma vaut `certificat + 150`, donc un
  certificat d'altéré ne peut pas dépasser **32617** si on veut sa variante
  Kroma.
- La plage **32672-32767** est réservée aux altérés maison (l'outil
  `creer-objet` s'arrête à 32671).
- Sorts d'Osatopia 2 : **26000-28999**. Nyx occupe 28600 (invocation) et
  28601-28605 (combat).

### Vérifier qu'un identifiant est libre — les DEUX côtés

```bash
docker exec giny-mysql sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -N -D giny_world \
  -e "SELECT Id FROM spells WHERE Id BETWEEN 28598 AND 28612;"'
```

```python
import d2o
d, i, c = d2o.load("D:/OneAir-Local/data/common/Spells.d2o")
print(28601 in i)
```

Un identifiant libre en base mais pris dans le client (ou l'inverse) donne une
panne incompréhensible.

### Les grades

Les grades du roster Osatopia 2 sont **entièrement vides** — niveau 1, 0 PV,
caractéristiques nulles. Un altéré invoqué n'a donc **aucune statistique
propre** : tout est hérité de son invocateur par `ApplySummonStats`. C'est
normal, ce n'est pas un bug à corriger.

Le grade sert à autre chose : c'est le **niveau des sorts**. `GetSpell` fait
`record.GetLevel(Grade.GradeId)`. Grades 1/2/3 = niveaux 1/60/150 en forme
normale, 4/5/6 les mêmes en Kroma.

---

## 5. Le côté client : rendre l'altéré visible et jouable

Modèle de travail : `alterya-doc/transfert/nocturnyx/patcher-client.py`.

### Les quatre fichiers à patcher

| Fichier | Ce qu'on ajoute | Sans ça |
|---|---|---|
| `Spells.d2o` + `SpellLevels.d2o` | le sort d'invocation et ses rangs | rien à lancer |
| `Modsters.d2o` | l'entrée d'altéré | **absent de l'onglet « Sorts et Altérés »** |
| `ForgettableSpells.d2o` | l'appairage sort ↔ certificat | le sort atterrit dans le mauvais onglet |
| `i18n_fr.d2i` | les noms et descriptions | pas de texte |

### ⚠️ `Modsters.d2o` est indexée par le SORT D'INVOCATION

Pas par le monstre. L'entrée de Nyx porte l'id **28600**, pas 7714. C'est la
pièce qui fait d'un monstre un Altéré : sans elle, le sort d'invocation
s'apprend et apparaît dans la barre, mais **l'espèce ne figure pas dans le
panneau** et ne peut pas rejoindre l'équipe de six.

### ⚠️ `modsterActiveSpells` est la liste que voit le PANNEAU

Le champ `modsterActiveSpells` de `Modsters.d2o` décide de ce que l'onglet
« Altérés » affiche comme sorts. Il est **indépendant** de `monsters.Spells`
du serveur, qui décide de ce que l'altéré peut lancer **en combat**.

**Les deux listes doivent être changées ensemble.** Sinon on obtient
exactement le symptôme vécu sur Nyx : les bonnes icônes dans la barre de
combat, celles du monstre cloné dans le panneau.

C'est une écriture à longueur constante (des entiers de 4 octets dans un
tableau dont la taille ne bouge pas), donc `d2o.write_int` suffit.

### L'illustration

`content/gfx/modsters/<id du template>.swf`, avec deux symboles exportés :
**`Normal`** et **`Chroma`** (la variante Kroma). Le numéro du fichier **est**
l'id d'`alteres_templates`. Modèle : `faire-illustration.py`, qui clone un
donneur et remplace les deux sprites.

### Le piège du double-clic muet

Un certificat dont `usable` vaut `False` dans les `Items.d2o` du client
**n'envoie aucun message** au double-clic. Pas d'`ObjectUseMessage`, donc rien
dans les logs, rien dans `unhandled_log` : un trou parfaitement silencieux.

Dans la fiche de `creer-objet.py`, la clé s'appelle `"utilisable"` et vaut
**false par défaut**.

---

## 6. Créer ses sorts de combat

C'est le chapitre le plus technique. Le modèle complet est le trio de Nyx :

```
alterya-doc/transfert/nocturnyx/
    effets.py                  l'encodeur de blobs d'effets, qui se contrôle
    sorts-de-nyx.py            LA SPÉCIFICATION — source unique de vérité
    creer-sorts-en-base.py     le côté serveur
    patcher-sorts-client.py    le côté client
    effets-visuels.json        le choix des effets visuels
```

> **Depuis le 18 septembre 2026, l'outil `creer-objet` sait le faire.**
> Onglet **✨ Sort de combat** sur `http://127.0.0.1:7820`, ou une section
> `sorts` dans une fiche JSON (modèle commenté :
> `alterya-doc/outils/creer-objet/fiches/exemple-sorts-de-nyx.json`). Il porte
> les trois garde-fous de ce chapitre et se contrôle sur Macula. Ce qui suit
> explique ce qu'il fait — à lire pour comprendre, pas pour le refaire à la
> main.

### Le principe : une seule source de vérité

Les chiffres (PA, portée, dégâts, durées) n'existent **qu'une fois**, sous
forme structurée, dans `sorts-de-nyx.py`. La base et le client en découlent
tous les deux, par `blob()` et `pour_client()`.

C'est délibéré : un sort qui inflige 22 dégâts et en annonce 24 dans son
infobulle est un bug qu'on ne voit qu'en jouant, et qu'on ne comprend pas.

### Le format d'un blob d'effets (`spell_levels.Effects`)

Protobuf-net. Structure relevée dans `Managers/Effects/Effect.cs` et
`EffectDice.cs`, puis **confirmée en reproduisant des sorts d'Ankama à l'octet
près** :

| Champ | Contenu |
|---|---|
| 1 | EffectId |
| **2** | **la SOUS-CLASSE, un message imbriqué : {2 = Min, 3 = Max, 5 = Value}** |
| 6 | Order |
| 8 | TargetMask (« A » = la cible) |
| 9 | Duration |
| 15 | RawTriggers (« I » = immédiat, « D » = sur dégâts, « CI » = à l'invocation) |
| 16 | Dispellable |
| 17 | **RawZone** |

> **⚠️ LE PIÈGE MAJEUR** : les champs Min, Max et Value ne sont **pas à la
> racine** de l'effet. protobuf-net encode l'héritage
> (`Effect` → `EffectInteger` → `EffectDice`) en **imbriquant** les champs de
> la sous-classe dans le champ 2. Lu à plat, un blob donne « champ 2 de
> 4 octets » là où on attend un entier, et tout le reste se décale.

### Le contrôle qui rend l'encodeur digne de confiance

`effets.py` se vérifie tout seul en reproduisant, **à l'octet près**, les deux
blobs réels du sort **Macula** (27198) :

```bash
py -3 effets.py
#   ✔ Macula normal    reproduit à l'octet près (25 o)
#   ✔ Macula critique  reproduit à l'octet près (25 o)
```

Tant que ce contrôle ne passe pas, on n'écrit rien en base. Si le format bouge
un jour, il le dira avant qu'on ait corrompu quoi que ce soit.

### ⚠️ TOUT effet doit porter une zone

`ZoneManager.BuildZone` rend **`null`** sur une chaîne vide, et
`SpellEffectHandler.GetAffectedCells()` la déréférence aussitôt :

```
NullReferenceException
  at SpellEffectHandler.GetAffectedCells()      line 321
  at SpellEffectHandler.GetAffectedFighters()   line 172
  at SpellEffectHandler..ctor(...)              line 120
  at DamageBestElement..ctor(...)               line 24
Unable to handle message GameActionFightCastRequestMessage
```

L'exception part du **constructeur** du gestionnaire, donc **avant tout
effet** : le sort est lancé, et ni animation ni dégât n'arrivent jamais. Côté
joueur, c'est totalement muet.

Tous les effets d'Ankama portent une zone : **`P1`** pour une cible seule,
**`C2`** pour un cercle de 2. Jamais rien.

### ⚠️ `NeedTakenCell` sur un sort de zone

Un sort de **zone** se lance sur le sol. S'il porte `NeedTakenCell = 1`
(hérité d'un sort à cible qu'on a cloné), viser une case vide à côté d'un
monstre est **refusé**.

Et le symptôme trompe : **l'aperçu de la zone s'affiche quand même**, parce
qu'il est dessiné par le client sans rien demander au serveur. Un refus qui
montre son aperçu ressemble exactement à un sort qui part sans faire de
dégâts. Il n'y a aucune trace serveur — le lancer n'est jamais parti.

### ⚠️ `statesCriterion` : un refus purement CLIENT

Les sorts d'Osatopia exigent d'ordinaire que le lanceur porte l'état de son
espèce (`HS=NNNN`), posé par le **sort de départ** du grade
(`StartingSpellLevelId`). Un critère non satisfait **grise le sort côté
client**, sans une seule ligne côté serveur.

Pour un altéré maison, le plus simple et le plus sûr est de **laisser
`statesCriterion` vide** : les sorts n'ont alors aucune dépendance sur le
lanceur.

### Combien de rangs ?

`SpellRecord.GetLevel` retombe sur le **dernier** rang pour tout grade
supérieur au nombre de rangs existants — Kroma (grades 4 à 6) compris. **Un
seul rang suffit donc** et fonctionne pour tous les grades.

C'est aussi le choix honnête quand la fiche de conception ne donne qu'un seul
jeu de chiffres : inventer des paliers 1 et 60 serait inventer une règle que
la donnée ne spécifie pas.

### Les états : réutiliser ceux d'Ankama

**Un `.d2o` ne sait pas grandir proprement**, et `SpellStates.d2o` en
particulier. Créer un état neuf côté client est donc à éviter.

La bonne méthode : **chercher un état d'Ankama qui porte déjà le bon nom et
une icône**. Pour Nyx, l'état « Éclipse » existait — id **563**, icône
`stateNadir`, et **inerte** (aucune restriction), donc parfait comme simple
marqueur.

Comment chercher : lire `SpellStates.d2o`, résoudre chaque `nameId` dans
`i18n_fr.d2i`, filtrer sur le mot voulu.

Seule retouche utile : `displayTurnRemaining`, un booléen d'un octet passé à
vrai pour que le joueur voie le décompte de tours. Longueur constante, donc
sans danger pour l'index.

> Vérifier ce qui pose déjà cet état ailleurs. Pour le 563, un sort d'Ankama
> (9102, « Eclipse ») le pose — interaction marginale, mais il faut la
> connaître.

### Les effets conditionnels — et pourquoi il a fallu toucher au moteur

Un sort du type « si la cible porte tel état, alors … » **ne peut pas** se
faire avec les outils existants.

Le chemin naturel serait : effet « exécuter un sous-sort », et le sous-sort
porte `statesCriterion = HS=<état>`. **Ça ne marche pas.** Les **treize**
gestionnaires `*ExecuteSpell*` posent tous `cast.Force = true`, et :

```csharp
// Fighter.cs:1358
public virtual SpellCastResult CanCastSpell(SpellCast cast)
{
    if (cast.Force)
        return SpellCastResult.OK;      // le critère n'est JAMAIS évalué
```

Le sous-sort partirait donc sur toutes les cibles, en silence.

D'où un gestionnaire maison :
`Managers/Fights/Effects/Cast/OneAirTargetExecuteSpellIfState.cs`, effet
**2886**, qui évalue `Fighter.HasState` lui-même avant de lancer.

```
Min   = identifiant du sous-sort
Max   = son rang
Value = l'état exigé sur la cible
```

Deux points de conception à ne pas rater :

- **C'est la SOURCE qui lance** le sous-sort (schéma de
  `SourceExecuteSpellOnTarget`), pas la cible. Autrement les dégâts seraient
  attribués à la victime, et un effet de déplacement ferait avancer la proie
  au lieu du lanceur.
- **Le rang choisit la variante critique.** Un sous-sort lancé de force ne
  peut pas être critique lui-même : on lui donne deux rangs, et c'est le `Max`
  de l'effet parent qui tranche.

#### Choisir un identifiant d'effet libre

Il doit être **absent d'`EffectsEnum`** et porté par aucun sort ni objet :

```bash
grep -nE "= *28[0-9][0-9] *," server/giny/Sources/Giny.Protocol/Custom/Enums/EffectsEnum.cs
```

```sql
SELECT COUNT(*) FROM spell_levels WHERE HEX(Effects) LIKE "%08C416%";
SELECT COUNT(*) FROM items        WHERE HEX(Effects) LIKE "%08C416%";
```

⚠️ **2884 et 2885 sont déjà pris par OneAir** (`Effect_OneAirPowerPercent` et
`Effect_OneAirSubPowerPercent`) malgré ce qu'affirment de vieilles notes.
Vérifier, toujours.

Un effet maison n'a pas de description dans `Effects.d2o` : il ne rend donc
**aucune ligne d'infobulle**. C'est acceptable — le conditionnel s'explique
dans la description du sort.

### ⚠️ La catégorie appartient au moteur

`spells.Category` est le **seul** critère de l'IA de Giny (elle ne lance que
`Agressive`/`Debuff`, n'invoque que `Summon`, ne soigne que `Healing`).

On l'insère à `None` et **on n'y touche plus** : `OneAirSpellCategorizer`
remplit au boot toute catégorie restée à `None` en la dérivant des effets,
puis la réécrit en base. Une valeur posée à la main est défaite au démarrage
suivant — un script qui a l'air de marcher et qui ne tient pas.

### Rendre les scripts AUTORITAIRES

Un script qui ne fait que créer oblige à tout effacer pour corriger un
chiffre. Les scripts de Nyx comparent l'existant à la fiche et **réalignent**
ce qui diverge, par des `UPDATE` ciblés montrés avant d'être joués :

```
1 rang(s) qui ne disent plus ce que dit la fiche :
  rang 21200013 : NeedTakenCell
    UPDATE spell_levels SET NeedTakenCell = '0' WHERE Id = 21200013;
```

Côté client, même chose grâce au remplacement de `d2o_append`. Corriger un
chiffre dans la fiche et relancer suffit.

### ⚠️ Les deux problèmes d'encodage qui se ressemblent

Ils se ressemblent beaucoup et n'ont pas la même cause. Les deux se sont
produits le même jour.

1. **À l'écriture** : sans `--default-character-set=utf8mb4`, le client mysql
   annonce du latin1 et « Éclipse Totale » finit en « Ãƒâ€°clipse Totale »
   **en base**. Vrai problème, vraie réparation.
2. **À la lecture** : sans `encoding="utf-8"` sur `subprocess.run`, Python
   décode la réponse avec la locale de Windows (cp1252) et « Éclipse » revient
   en « Ã‰clipse » **alors que la base est saine**. C'est l'instrument qui
   ment, et on croit devoir réparer ce qui est déjà juste.

### Et pour finir : attacher les sorts à l'altéré

`monsters.Spells` est une liste de varints protobuf (champ 1 répété). Un
`UPDATE` ciblé, montré avant :

```sql
UPDATE monsters SET Spells = 0x08b9df0108badf0108bcdf01 WHERE Id = 7714;
```

Et **ne pas oublier `modsterActiveSpells` côté client** (§5).

Un rechargement du World est nécessaire : `spells` et `spell_levels` sont lues
au démarrage.

---

## 7. Les effets visuels

### Le vocabulaire

Dans `Spells.d2o`, le champ `scriptParams` porte :

- **`targetGfxId`** : l'animation d'impact jouée **sur la cible**. C'est
  l'« explosion ».
- **`animId`** : l'animation du **lanceur**, son geste.

### Le piège du clonage

Un sort cloné hérite du `targetGfxId` de son donneur. Les trois sorts de Nyx
sont sortis avec le **20919** de Macula — une explosion de lave orange,
identique pour les trois et sans aucun rapport avec le personnage. C'est ce
qui donne l'impression que « les sorts font tous la même chose ».

**Toujours choisir le `targetGfxId` explicitement.**

### Laisser `animId` à 0 pour une créature maison

Une créature dont les animations dérivent du cycle de marche n'a pas de vrai
geste d'attaque : lui en déclencher un la fait gigoter. `animId: 0` tant qu'on
n'a pas fabriqué une vraie animation.

### Choisir : la planche des 1 916 effets

Le client contient **1 918 effets d'impact**, dont 1 916 rendables. Un
identifiant ne dit rien à personne : il faut les voir.

```bash
py -3 client/faire-planche-effets.py "D:/OneAir-Local" \
    "alterya-doc/pages/EFFETS-DE-SORT.html"
```

Produit une page où chaque effet est **animé à 25 i/s**, avec le nom des sorts
d'Ankama qui l'utilisent (le seul repère parlant), une recherche, et un
sélecteur qui rend la ligne à recopier.

Trois choix de fabrication qui comptent :

- **Les animations sont des fichiers à côté de la page**, pas du base64
  embarqué : 1 916 effets animés pèsent 74 Mo, qu'aucun fichier unique ne
  porte. En fichiers séparés, le navigateur ne charge que ce qui arrive à
  l'écran et la page fait 0,1 Mo. **Contrepartie : la page ne se déplace pas
  seule, elle a besoin de son dossier.**
- **Le recadrage se fait sur la boîte COMMUNE à toutes les images** d'un
  effet. Recadrer image par image recentrerait l'explosion à chaque frame :
  elle sauterait sur place au lieu de s'étendre.
- **La durée par image tient compte du sous-échantillonnage** : un effet de
  60 images ramené à 20 doit jouer trois fois plus lentement par image.

Les effets sont des `.swl` dans les `content/gfx/sprites/*.d2p`, comme les
squelettes. Le rendu passe par FFDec sur le symbole **`FX_0`**, la racine de
la quasi-totalité des effets d'Ankama.

### Appliquer le choix

Une ligne dans `effets-visuels.json`, puis `patcher-sorts-client.py`.
**Aucun rechargement du World** : `scriptParams` est une donnée purement
client, le serveur ne la lit jamais.

### Graver un `.d2p` (icônes de sort)

Les icônes de sort vivent dans `content/gfx/spells/spells0*.d2p` : quatre
archives **chaînées** par une propriété `link`, fichiers nommés
`sort_<iconId>.png`, **128×128 RGBA**.

Pour en ajouter, on réécrit la **dernière** archive de la chaîne (celle dont
les propriétés sont vides) en lui ajoutant ses fichiers : aucun maillon à
créer, aucun lien à retoucher.

`serveur-alteria/oneair/client/d2p_ecrire.py` fait ça. Format :

```
2 octets  0x02 0x01
<données : concaténation brute des fichiers>
<index>   par entrée : nom (UTF court), offset RELATIF (int32), taille (int32)
<props>   par entrée : VALEUR puis CLÉ (UTF courts)
24 octets pied : dataOffset, dataCount, indexOffset, indexCount,
                 propsOffset, propsCount (six uint32 gros-boutiens)
```

> **⚠️ Le piège** : une propriété est écrite **valeur puis clé** sur le disque
> (« link », puis le nom de l'archive suivante). Le dictionnaire rendu par
> `d2p.py` est donc **inversé**, par accident d'ordre d'évaluation de Python
> (`d[r.utf()] = r.utf()` évalue la partie droite d'abord). On ne peut pas le
> re-sérialiser dans l'ordre où on le lit.

Le graveur **refuse de servir** tant qu'il ne reproduit pas les archives
d'Ankama à l'octet près :

```bash
py -3 client/d2p_ecrire.py "D:/OneAir-Local/content/gfx/spells/spells0.d2p"
#   OK  … reproduit a l'octet pres (877 fichiers, 10493567 o)
```

Un index faux ne casse pas le client : il fait **disparaître des icônes au
hasard**, sans une ligne d'erreur nulle part.

### ⚠️ Le client verrouille ses fichiers

Dofus verrouille ses `.d2p` et ses `.d2o` tant qu'il tourne. Tout script de
patch doit **refuser proprement** plutôt que produire un fichier à moitié
écrit, et le dire.

---

## 8. Le catalogue des pièges

Tous ont été payés en jeu. Ils ont en commun d'être **silencieux**.

### Silence total, côté serveur comme côté client

| Symptôme | Cause |
|---|---|
| Le sort est **grisé** | `statesCriterion` non satisfait — refus **client**, aucune trace serveur |
| Le sort **part mais ne fait rien**, sans animation | un effet a une **zone vide** → `NullReferenceException` dans `GetAffectedCells()` |
| **L'aperçu de zone s'affiche mais rien ne se passe** | `NeedTakenCell = 1` sur un sort de zone ; l'aperçu est dessiné par le client seul |
| Le **double-clic** ne fait rien | `usable = False` dans les `Items.d2o` du client — aucun message envoyé |
| Un **globe violet muet** en combat | le monstre n'existe pas dans les `Monsters.d2o` du **client** |
| L'invocation est **invisible** | il manque des directions dans le `.swl` (il en faut **huit**) |
| L'altéré **n'est pas dans l'onglet** | pas d'entrée dans `Modsters.d2o` |
| Le sort est dans le **mauvais onglet** | pas d'entrée dans `ForgettableSpells.d2o` |
| Le panneau montre **d'autres sorts** que le combat | `modsterActiveSpells` (client) ≠ `monsters.Spells` (serveur) |
| L'altéré **joue tout seul** | l'effet 1160 pointe le mauvais niveau de contrôle |
| L'invocation **sort du mauvais monstre** | l'effet 181 du sort cloné pointe encore le donneur — **des deux côtés** |
| Un identifiant de **sort** est refusé | il dépasse **32767** : `spells.Id` est un `smallint` |
| Une **boutique PNJ** reste figée « en dialogue » | un objet du catalogue dépasse 32767 sur un chemin encore en `short` |

### Pièges de moteur

- **Une propriété publique en trop dans un record de l'ORM empêche le serveur
  de démarrer.** Giny.ORM énumère les propriétés publiques pour construire ses
  colonnes et lit le `SELECT` positionnellement. Même une propriété calculée
  sans `[Update]` casse le chargement de la table **entière**. Exposer un
  helper en **méthode**, jamais en propriété.
- **Un `Look` sans échelle** (`{1423|||}`) est invalide côté client. Toujours
  `{1423|||100}`.
- **Un état absent de `spell_states`** faisait échouer le lancer entier ;
  `AddState` l'ignore désormais, mais il faut quand même l'importer.
- **`cast.Force` implique `ApFree`** et court-circuite `CanCastSpell`.
- **La catégorie d'un sort est réécrite au boot** par le catégoriseur (cf. §6).

### Pièges de méthode

- **Ne jamais changer deux choses à la fois.** Une invocation devenue
  invisible après une modification des directions **et** de l'ancrage au sol a
  coûté un aller-retour complet pour savoir laquelle était en cause.
- **Un instrument neuf ment plus souvent que le serveur.** Une mesure de
  position de tête a donné un résultat contradictoire : c'était **l'ombre** qui
  élargissait la boîte alpha et faussait le centroïde.
- **Une console Windows en cp1252 fait planter un script sur un accent ou une
  coche — APRÈS qu'il a fait son travail.** Le pire des deux mondes. Mettre en
  tête de chaque script :

  ```python
  for flux in (sys.stdout, sys.stderr):
      try:
          flux.reconfigure(encoding="utf-8", errors="replace")
      except Exception:
          pass
  ```

- **Toujours sauvegarder avant d'empaqueter, et vérifier ce qu'on empaquette.**
  Une tâche de fond a écrit un fichier de test dans un dossier en cours
  d'empaquetage : l'archive est passée de 28 entrées et 16,8 Mo à 29 entrées et
  31 Mo.
- **Blender résout un chemin relatif depuis la racine du disque.** Toujours des
  chemins absolus.
- **L'API de Blender 5 a déplacé `action.fcurves`** dans
  `action.layers[].strips[].channelbags[].fcurves`.

---

## 9. Passer en production

Rien de ce qui précède n'est déployé sur la VM. Le passage en prod demande :

1. **Un lot de greffe** dans `alterya-doc/transfert/<lot>/` avec son
   `deployer.sh` (`--controle`, `--appliquer`, `--recharger`, `--retour`).
   Jamais de `scp` de fichier entier.
2. **Le client signé** : les `.d2o`, les `.d2i` et les `.d2p` patchés doivent
   partir dans un bundle reconstruit (`./client/build.sh windows`), qui produit
   le manifeste. **Ne jamais éditer `oneair-manifest.json` à la main** — un
   manifeste faux casse tous les clients installés d'un coup.
3. **Le SQL** des lignes créées.
4. **Le code serveur** si un effet maison a été ajouté (le fichier C# et la
   ligne d'`EffectsEnum`).
5. **Une sauvegarde de la base avant**, un changement à la fois, à un moment
   creux.
6. **Une annonce aux joueurs avant le rechargement.**

> **Le rechargement du World en production est le geste de Nykaro.** On
> propose, il dit « recharge ». `--appliquer` compile sur la VM sans rien
> changer en jeu.

---

## Annexe — l'exemple complet de Nyx

| | |
|---|---|
| Monstre / template | **7714** |
| Certificat | **32700** |
| Sort d'invocation | **28600** (rangs 21200001-3) |
| Sprite | bones **16200**, `bones0_27.d2p`, 8 directions, 18 images de marche |
| Illustration | `content/gfx/modsters/7714.swf` |
| Sorts de combat | **28601** Croissant, **28602** Traque, **28604** Éclipse Totale |
| Sous-sorts cachés | **28603** Bond, **28605** Détonation |
| Rangs des sorts | 21200010 à 21200015 |
| Icônes | 12300, 12301, 12302 (dans `spells0_3.d2p`) |
| État « Éclipse » | **563**, celui d'Ankama (icône `stateNadir`) |
| Effet maison | **2886** `Effect_OneAirTargetExecuteSpellIfState` |
| Effets visuels | 905, 3206, 4600 (+ 20506 pour la détonation) |

Le détail complet, avec l'historique des essais ratés et ce qu'ils ont appris,
est dans `alterya-doc/transfert/nocturnyx/LISEZ-MOI.md`.

L'état courant du chantier est dans `alterya-doc/REPRENDRE.md`.
