# Registre des bugs — Alteria 2.69

*Dernière fiche : **`ALT-055`**, 8 septembre 2026.*

Numérotation **`ALT-xxx`**, pour ne pas confondre avec les `DOF-xxx` de notre ancien 2.68.

**Sévérité** : `plantage` · `bloquant` · `majeur` · `mineur` · `cosmétique`
**Statut** : `ouvert` · `en cours` · `corrigé` · `fermé` · `déjà corrigé par Gueks`

### ALT-055 · Ziho ne proposait pas l'entrée du Sanctuaire des Dragoeufs — **validé en jeu, livré et clos le 8 septembre 2026**

**Domaine** `PNJ / donjon` · **Sévérité** `bloquant` · **Source** Discord `1546276700990603324` · **Statut** ✅ `fermé`

Dans le Kanojedo `199230724`, Ziho (spawn `9858`, template `789`) ouvrait bien son message `3236`, mais aucune ligne `npc_replies` n'existait : le client n'affichait que la fermeture du dialogue. `OneAirZihoSanctuary.cs` ajoute la réponse officielle `2876`, vérifie au clic la clé `8342` ou le trousseau correspondant, puis téléporte vers le Sanctuaire `198181888:147` sans consommer la clé.

Preuve locale : Nykaro a parcouru l'entrée, le Sanctuaire puis la route jusqu'au donjon ; robot protocole réel, 43 assertions réussies (clé, trousseau, refus sans accès, retour et non-consommation). Lot `transfert/ziho-souterrains-20260908`, sauvegarde production `manual-20260908-081031.sql.gz`, image active `sha256:27476c19e93d582838db75a8da20b70e2328cdd4b5beccc2a43b0f36fe5d435f`, World ONLINE + IPC et zéro exception au boot. Post tagué Corrigé + Nykaro puis fermé.

## Les fiches du 17 août — à lire en premier si vous reprenez le projet

| Fiche | En un mot |
|---|---|
| `ALT-043` | **Un mourant effaçait son propre legs.** Aucun effet à déclencheur « à la mort » ne pouvait rien transmettre, sur tout le serveur. Corrigé et prouvé |
| `ALT-043` | L'**ultime de l'Osamodas** était injouable — un sort orphelin, absent de tous les imports, que rien ne référence même chez Ankama |
| `ALT-044` | Les **monstres ignoraient les Altérés** et fonçaient sur le dresseur |
| `ALT-035` | Le **Châtiment** prouvé — et le registre corrigé : ce n'était **pas** « +5 Force par coup » |
| `ALT-040` · `ALT-041` | **Provocation** et **soin des dégâts subis**, prouvés en jeu |
| `ALT-042` | Les six **modificateurs de sort** : clos **sans mesure**, contenu mort |

**Les trois premiers ont été trouvés par Nykaro en jouant**, pas par un robot : le symptôme était
un sort grisé et un choix de cible à l'écran, sans la moindre trace côté serveur.

---

## D'où viennent ces fiches

Son serveur embarque `OneAirUnhandledLogger`, qui écrit dans `unhandled_log` chaque action
qu'il ne sait pas exécuter. **Il a tourné en production du 1er au 11 août 2026** : les
80 entrées viennent de vraies parties, jouées par 13 personnages différents.

```sql
SELECT Category, Detail, COUNT(*) n FROM unhandled_log GROUP BY Category, Detail ORDER BY n DESC;
```

| Catégorie | Entrées |
|---|---:|
| `net_message` | 46 |
| `npc_action` | 11 |
| `item_effect` | 6 |
| `net_error` | 6 |
| `spell_effect` | 5 |
| `interactive_err` | 3 |
| `item_use` | 3 |

> ⚠️ **Le journal raconte l'HISTOIRE, pas l'état présent.** Il couvre onze jours pendant lesquels
> Gueks a corrigé des choses. Une entrée ancienne peut désigner un bug déjà réglé — c'est arrivé
> dès la première analyse, voir `ALT-002`.
>
> **Avant d'ouvrir une fiche : relire le code actuel.** Une entrée du journal n'est pas une preuve
> que le bug existe encore.

---

> Réordonné le 15 septembre 2026 : fiches ouvertes puis fermées, par numéro. Le journal collé en fin de fichier est parti dans `../journal/2026-09-journal-de-BUGS.md`.

## Ouverts (17)

### ALT-006 · ~~Deux décors actionnés en erreur~~ — un marche, l'autre est hors périmètre
**Domaine** `Interactive` · **Sévérité** `mineur` · **Source** `unhandled_log` · **Statut** `fermée`

Les deux éléments ont été identifiés dans les données du serveur :

| Élément | Ce que c'est | Verdict |
|---|---|---|
| `528738`, carte 218104834 | l'établi « Fabriquer du matériel » de l'atelier de Bestiologie | **il marche** — prouvé en jeu (`C4bis`, la fabrication d'une croquette aboutit) |
| `514747`, carte 188744199 | un **enclos de montures** (action `Paddock`) | le système des montures n'existe pas sur ce serveur — vérifié : `Paddock` n'a qu'une entrée d'énumération et aucun gestionnaire |

Les montures sont **hors périmètre depuis le cahier des charges initial**. Ce n'est donc pas un
défaut mais une limite assumée. Le clic répond proprement en erreur plutôt que de planter.

---

### ALT-011 · Les quêtes n'ont presque aucun objectif : 99 contre 15 379
**Domaine** `Quêtes` · **Sévérité** `bloquant` · **Source** campagne robot M30/M31 · **Statut** `ouvert`

La campagne rendait M30 et M31 « indéterminés » — le robot ne trouvait aucun objectif à valider.
La mesure explique pourquoi, et c'est le plus gros trou trouvé à ce jour :

| | Son 2.69 | Notre 2.68 |
|---|---:|---:|
| Quêtes | 1 937 | 1 929 |
| Étapes | 2 195 | 2 187 |
| **Objectifs** | **99** | **15 379** |

Les quêtes et leurs étapes sont là. **Ce qui manque, ce sont les objectifs** — c'est-à-dire ce
qu'il faut faire pour avancer. Sans eux, une quête s'accepte mais ne se termine jamais.

C'est le pendant exact de `DOF-034` sur le 2.68, où les 1 929 quêtes étaient impossibles à
commencer, et c'est aussi ce que Gueks a signalé de lui-même : *« la première et la deuxième
quête fonctionnent »* — soit à peu près ce que 99 objectifs permettent.

**Correctif (12 août 2026)** — import depuis notre 2.68. Les 2 187 étapes portent **les mêmes
identifiants des deux côtés** (ce sont ceux d'Ankama), et les 15 379 objectifs étaient donc tous
rattachables.

| | Avant | Après |
|---|---:|---:|
| Objectifs | 99 | **15 477** |
| Étapes couvertes | 9 / 2 195 | ~~2 195 / 2 195~~ **voir ci-dessous** |
| Quêtes pourvues | — | ~~1 937 / 1 937~~ |

⚠️ **CES DEUX DERNIÈRES LIGNES ÉTAIENT FAUSSES, ET C'EST MA MESURE QUI MENTAIT.**

Je comptais les étapes couvertes en joignant `quest_objectives.StepId` sur `quest_steps.Id`.
**Ce n'est pas le lien que le serveur utilise.** `QuestStepRecord.ReloadMembers` parcourt la
colonne **`quest_steps.ObjectiveIds`** et résout chaque id par `GetQuestObjective(id)` :

```csharp
foreach (var objectiveId in ObjectiveIds)
{
    QuestObjectiveRecord record = QuestObjectiveRecord.GetQuestObjective(objectiveId);
    if (record != null) Objectives.Add(record);
}
```

Mesurée par le **bon** lien, la couverture réelle après import était de **9 étapes sur 2 195**.
L'import était **inerte** : 15 477 lignes en base que personne ne regardait.

La cause est encore **mon propre outil d'import**, qui a renuméroté les objectifs (nos ids
102–18913 réécrits en 18595–34468 pour éviter les collisions) **sans jamais réécrire les
`ObjectiveIds` des étapes qui les désignent**. L'étape 1163 de la quête 601 continuait de
demander l'objectif `3810` pendant que l'objectif importé portait l'id `21392`.

**Correctif définitif (12 août 2026)** — mesuré avant d'écrire : les `ObjectiveIds` sont
**identiques des deux côtés sur les 2 187 étapes communes** (0 divergence), et nos ids d'origine
**n'entrent en collision avec aucun** des 98 objectifs propres à Gueks. Les objectifs ont donc été
réinsérés **avec leurs ids d'origine**, par une copie base-à-base (`INSERT … SELECT`) — donc en
octets bruts, sans le décodage qui avait déjà coûté un serveur plus haut.

| | Avant | Après |
|---|---:|---:|
| Étapes qui résolvent leur objectif | 9 / 2 195 | **2 195 / 2 195** |
| Blobs corrompus | 0 | **0** |

Aucune suppression : les lignes renumérotées restent en base, orphelines et **inertes** — les
trois seuls accès au record passent par `GetQuestObjective(id)`, aucun ne lit par `StepId`
(vérifié). Leur purge demandera un OK explicite de Nykaro.

> **La leçon.** Un import ne se prouve pas par le nombre de lignes insérées, mais en
> **relisant par le même chemin que le serveur**. Ici les deux chemins existaient et se
> ressemblaient — `StepId` et `ObjectiveIds` décrivent la même relation — mais un seul était
> lu par le code. C'est le troisième instrument de cette session à mentir dans le sens
> rassurant.

⚠️ **LE PREMIER IMPORT A CASSÉ LE SERVEUR, ET LA CAUSE MÉRITE D'ÊTRE RETENUE.**

Le monde refusait de démarrer : `DatabaseReader.ConvertObject` échouait, l'ORM ne savait plus
relire les colonnes. Rollback immédiat depuis la sauvegarde prise avant l'import, serveur reparti
en 30 s.

La cause n'était pas une incompatibilité 2.68 / 2.69 mais **le script d'extraction** : il lisait
le dump en UTF-8 avec `errors="replace"`. Les colonnes texte s'en accommodaient sans perte, mais
`Parameters` et `Coords` sont des **blobs binaires** — chaque octet non-UTF-8 a été remplacé par
U+FFFD et l'octet d'origine perdu.

**Le symptôme à reconnaître : `EFBFBD` dans un `HEX()` de blob.**

```
corrompu :  0801 10 EFBFBD EFBFBD 11
sain     :  0803 10 7718D20D 2001
```

Réextraction en **octets purs**, sans jamais décoder (`scratch/extraire-quetes-binaire.py`) :
zéro blob corrompu, le monde démarre, les données sont bonnes.

Vérifié aussi que l'import des PNJ (`ALT-007`, `ALT-009`) n'avait pas souffert du même défaut :
ses colonnes sont du texte, **0 caractère de remplacement**.

**Statut : fermé.** `M31` « Objectifs de quête » passe au vert à la campagne du 12 août.

---

### ALT-012 · L'objet qui démarre une quête ne démarrait rien (effet 34)
**Domaine** `Quêtes` · **Sévérité** `majeur` · **Source** campagne robot M30 · **Statut** `fermé`

Le Coffre familial (11270) porte l'effet **34** « Débute une quête », dont le paramètre est
l'identifiant (601). Le serveur répondait `No method found to handle item usage`.

**Deux causes distinctes, l'une derrière l'autre** — la première masquait la seconde :

1. **Aucun handler pour l'effet 34.** Notre 2.68 en avait un, son 2.69 non. Porté dans
   `Managers/Items/OneAirItemUses.cs` :

   ```csharp
   [ItemUsageHandler((EffectsEnum)34)]
   public static bool OneAirUseQuestStarter(Character character, EffectInteger effect)
   {
       if (character == null) return false;
       long questId = effect.Value;
       if (questId <= 0) return false;
       // Vrai = la quête a bien démarré, donc l'objet est consommé.
       // Faux = déjà en cours ou introuvable : on ne prend rien au joueur.
       return character.StartQuest(questId);
   }
   ```

2. **La quête 601 n'avait pas d'objectifs en mémoire** — le serveur refusait alors le départ
   (`record.Steps.First().Objectives.Count == 0`, garde-fou écrit par Gueks lui-même). C'est
   `ALT-011` : l'import était inerte. Le message de refus, précis, est ce qui a permis de
   remonter au vrai défaut.

**Preuve en jeu (mode `objet`)** : `QuestStartedMessage` reçu, quantité du coffre décrémentée.

---

### ALT-013 · Quatre commandes du robot n'existent pas sur ce serveur
**Domaine** `Outillage` · **Sévérité** `majeur` · **Source** balayage du registre · **Statut** `corrigé`

Le robot vient de notre 2.68. Quatre des seize commandes qu'il envoie **n'existent pas ici**, et
**une commande inconnue ne fait rien sans rien dire** : le test lit un silence et le range en
« indéterminé ». Trois des cinq indéterminés de la campagne venaient de là, pas du serveur.

| Commande | Chez Alteria | Contrôle touché | État |
|---|---|---|---|
| `.questdel` | `.questreset` | **M30** objet qui démarre une quête | ✅ renommée |
| `.djsalles` | *absente* | **M20** reprise de donjon | ✅ portée |
| `.pv` | *absente* | **M8** régénération | ✅ portée |
| `.carac` | *absente* | modes `degats`, `grade`, et la preuve des bonus en pourcentage | ✅ portée le 13 août |

Résultat des trois corrections, prouvé en jeu :

- **M30** ✅ `QuestStartedMessage` reçu, coffre consommé ;
- **M8** ✅ « +5 PV rendus hors combat, 705/705 (rythme 10) » ;
- **M20** ✅ « ramené en salle 121374209, celle qui avait été quittée » — après correction de
  l'assertion du test, qui accusait le serveur à tort (cf. `ALT-014`, annulée).

`.pv` n'agit que sur la vie courante, hors combat (en combat les stats du combattant sont un
clone) : la commande **crée** le besoin, la régénération garde tout son travail.

**`.carac <nom> <valeur>`, portée le 13 août, ferme la fiche.** Elle existe pour une raison
précise : *un effet qui multiplie une caractéristique ne se mesure pas quand cette
caractéristique vaut zéro*. 40 % de rien font rien, et le test conclurait « effet inerte » sur un
serveur parfaitement correct — c'est déjà arrivé, la preuve des valeurs individuelles avait dû se
rabattre sur les points de vie faute de Force. Vérifiée en jeu : « force : 12 → 512 ».

Deux précautions écrites dans son code : elle écrit dans la part **ajoutée**, jamais dans la part
de base (qui vient du niveau et de la classe, et que l'écraser fausserait partout ailleurs) ; et
elle **prévient** quand on l'appelle en combat, où les statistiques du combattant sont une copie
prise au départ — le changement n'y prendra effet qu'au combat suivant.

M30 est passé au vert dès le renommage : l'effet 34 fonctionnait déjà, c'est le test qui ne
remettait pas le personnage dans l'état où la question a un sens.

Pour M20, le donjon interrogé (1, Cour du Bouftou Royal) **a bien ses salles** en base — c'est
`.djsalles` qui rendait 0.

> **Deux leçons, et la seconde est sur ma propre méthode.**
>
> 1. Un test porté d'un serveur à l'autre doit voir **son vocabulaire** vérifié contre le
>    registre de commandes de la cible, pas seulement sa logique.
> 2. **Mon premier balayage a raté `.djsalles`** : il ne cherchait que les chaînes littérales
>    (`Commande(".x")`) et cette commande-là est construite par interpolation
>    (`Commande($".djsalles {id}")`). J'ai donc annoncé « trois commandes mortes » alors qu'il y
>    en avait quatre. Un balayage qui ne couvre pas toutes les formes d'écriture donne une fausse
>    exhaustivité — le pire résultat, puisqu'il clôt la recherche.

---

### M20 · Reprise de donjon — indéterminé, mais la fonctionnalité vit
**Domaine** `Dungeons` · **Statut** `à retester`

`dungeon_progress` contient **22 lignes** : le mécanisme enregistre bien la progression. Le test
n'a pas conclu parce qu'il faut atteindre au moins la deuxième salle pour que « Reprendre » soit
proposé. À rejouer avec un parcours plus profond, pas un bug établi.

---

### M8 · Régénération — le test utilise une commande qui n'existe pas ici
**Domaine** `Vérification` · **Statut** `test à corriger, serveur non mis en cause`

Le test creuse un déficit de vie avec `.pv`, une commande **de notre serveur 2.68**. Vérifié :
elle n'existe pas dans le code de Gueks. Le robot ne pouvait donc pas blesser le personnage, et
le verdict était « impossible de conclure » — ce qui était honnête.

À remplacer par un déficit obtenu en combat, ou porter la commande.

---

### M11 · Effets d'objets sur les statistiques — indéterminé
**Domaine** `Items` · **Statut** `à retester`

Même cause probable que `M27` : le personnage de test est de bas niveau et l'objet choisi n'a
pas produit de variation mesurable. À rejouer avec un équipement dont l'effet est certain.

---

### ALT-015 · M10 « Équipement » était un faux vert, et il masquait M11
**Domaine** `Outillage` · **Sévérité** `majeur` · **Source** relecture après ALT-014 · **Statut** `fermé`

Deux défauts enchaînés, dans le même contrôle. Le premier rendait vert un équipement qui n'avait
pas eu lieu ; le second faisait passer le contrôle suivant pour un bug du serveur.

**1. M10 affichait la position sans jamais la vérifier.**

```csharp
var bouge = await m_joueur.Monde.AttendreAsync<ObjectMovementMessage>(8);
if (bouge != null)
    Noter("M10", "Équipement", Verdict.Reussi, $"position {bouge.position}");
```

Recevoir le message suffisait. Or `SetItemPosition` annonce le mouvement de l'exemplaire
**déposé** même quand ce n'est pas lui qui occupe l'emplacement — la dissymétrie des objets
empilables, longuement documentée dans le `CLAUDE.md` du serveur. Vérifié en base, après un
vidage mémoire forcé : l'UId annoncé « position 0 » **n'existait pas**, et l'amulette était au
sac (position 63, pile de 9).

Le contrôle exige désormais l'exemplaire **attendu** ET la position **attendue**.

**2. M11 mesurait un personnage nu.** Il lisait `Dernier<CharacterStatsListMessage>()` — la
dernière fiche reçue — depuis un point du scénario situé plusieurs centaines de lignes après
l'équipement. Entre les deux, le personnage a combattu, gagné des niveaux, changé de carte, et
**l'amulette avait regagné le sac** (le test la range exprès, règle `DOF-053`). La fiche lue
décrivait donc quelqu'un qui ne portait rien, d'où l'éternel « équipement porté mais aucun bonus
agrégé » — un verdict qui accusait le serveur d'un défaut inexistant.

La fiche est maintenant capturée **juste après l'équipement**, seul instant où la question a un
sens. Résultat : `2 caractéristique(s) portent un bonus d'équipement`.

> **La leçon.** « Le serveur a répondu » n'est pas « le serveur a fait ». Un contrôle doit nommer
> ce qu'il attend — quel exemplaire, quelle position, quel instant — sinon il valide n'importe
> quelle réponse. Et un contrôle qui mesure **au mauvais moment** ne se contente pas d'être
> inutile : il fabrique un bug qui n'existe pas.

---

### ALT-017 · Le test de capture a laissé le monde à 100 % de capture — en annonçant l'avoir rendu
**Domaine** `Outillage` · **Sévérité** `majeur` · **Source** relecture de la base après C3 · **Statut** `corrigé`

Trois défauts du contrôle `C3`, tous dans mon outillage, et le dernier est le plus grave parce
qu'il a **modifié le monde durablement** en affirmant le contraire.

**1. Écouter une conversation déjà finie.** Le contrôle cherchait le certificat dans un
`ObjectAddedMessage` récolté après le combat. Il échouait alors que le serveur avait écrit
« Vous avez apprivoisé Marcastagne ! » et que le butin annonçait « 1 type(s) d'objet ». Cause :
`ObserverAsync` **consomme** le tampon, et l'ajout arrive pendant sa fenêtre. Remplacé par deux
lectures qui n'en dépendent pas — le butin retenu par le rapport de combat, et l'inventaire relu
par `.invlist`. **Lire plutôt qu'écouter**, la même leçon qu'`ALT-015`.

**2. Un nom de personnage introuvable… dans la liste qui l'affiche.** Le serveur décore les
personnages de rôle avec des crochets — `[Temoindeux]` — et c'est ce nom-là qui est en base
(`HEX(Name)` commence par `5B`). La recherche par nom exact échouait sur la ligne suivant
immédiatement « 3 personnage(s) : [Robotix], [Temoinun], [Temoindeux] ». Comparaison rendue
tolérante à la décoration.

**3. ⚠️ LE RÉGLAGE PERSISTÉ N'A PAS ÉTÉ RENDU.** Le test monte le taux de capture à 100 % pour
être déterministe, et le restaure dans un `finally`. Vérification en base **après** le test :

```
taux 100% sur 150 Altérés          ← alors que le test affichait « taux rendu à 30% »
```

Cause : la vérification de persistance (`C3e`) ouvre une **seconde session sur le même
personnage**, ce qui **éjecte la première** — celle qui porte le canal de commandes. Le
`.capturerateset -1 30` partait ensuite dans une socket morte, sans la moindre erreur.

**Correctif** : la reconnexion est sortie du bloc protégé. Le réglage est rendu **avant** toute
action susceptible de couper la parole à la session. Vérifié en base après le passage suivant :
`taux 30% sur 150 Altérés`.

> **La règle.** Un test qui modifie un réglage **persisté** doit le rendre AVANT de faire quoi
> que ce soit qui puisse lui couper la parole — et la restauration se **vérifie en relisant**,
> jamais en faisant confiance au message qu'on vient soi-même d'écrire dans son journal. Ici le
> test s'auto-congratulait pendant que le monde restait à 100 % de capture.

---

### ALT-018 · Deux pièges de session dans le robot, dont un faux « personnage créé »
**Domaine** `Outillage` · **Sévérité** `majeur` · **Source** mise en place de C4 · **Statut** `corrigé`

**1. Le verdict de création lit un champ sur deux — et le serveur en change selon l'endroit où
il refuse.** Le compte de test plafonne à **5 personnages**
(`client.Characters.Count >= client.Account.CharacterSlots`). Au sixième, le serveur refuse — et
le robot a annoncé « personnage créé », puis attendu vingt secondes une sélection impossible.

La raison est dans la façon dont le serveur remplit son message :

```csharp
// refus en amont (trop de personnages, nom pris, classe interdite)
CharacterCreationResultMessage((byte)canCreateCharacter.Result, canCreateCharacter.Reason)
//                              ↑ le verdict est ICI, et Reason vaut souvent 0

// refus ou succès après l'IPC
CharacterCreationResultMessage(0, (byte)CharacterCreationResultEnum.OK)
//                                 ↑ le verdict est LÀ
```

Le robot ne lisait que le second champ — et son commentaire affirmait même que c'était le bon.
Sur un refus du premier type, il lisait `reason = 0` et concluait au succès. Corrigé : les deux
champs doivent être à zéro.

**2. Une vérification de persistance a coupé le test suivant.** `C3e` ouvre une seconde session
sur le même personnage pour relire après reconnexion — ce qui **éjecte la première**. `C4`, qui
venait après, travaillait sur une socket morte : ses deux premières mesures rendaient « bonus
illisible », puis le robot est tombé sur une exception réseau. Aucun rapport avec les croquettes.

La reconnexion est désormais le **tout dernier geste** du parcours, après quoi plus rien ne
s'exécute.

> **La règle.** Un contrôle qui reconnecte, redémarre ou déconnecte doit être le dernier de sa
> chaîne — sinon il ne casse pas seulement lui-même, il **fabrique des symptômes chez son
> voisin**. C'est la deuxième fois en deux jours que cette seconde session fait des dégâts
> (cf. `ALT-017`), et la première fois elle avait laissé le monde à 100 % de capture.

---

### ALT-021 · L'Osamodas était incomplet faute d'un gestionnaire — le buff existait déjà
**Domaine** `Sorts de classe` · **Sévérité** `mineur` · **Source** état du serveur · **Statut** `corrigé`

Le « Corbeau Embrasé » (sort 14022) était le seul sort de l'Osamodas à ne pas être complet, ce
qui tenait la classe à **95,5 %**. Il lui manquait `Effect_SpellBoostMinimalRange` (280).

**Le buff existait déjà** — `SpellBoostModifyMinimalRangeBuff`, écrit, complet, avec son `Execute`
et son `Dispell`. Ce qui manquait, c'est le gestionnaire qui le POSE. Le jumeau de la même famille
(`Effect_SpellBoostBaseDamage`, 293) était câblé et servait de modèle exact.

**La convention vient du dépôt, pas de moi** : `Effect.Min` = identifiant du sort visé,
`Effect.Value` = delta. En inventer une autre pour un effet de la même famille aurait été un choix
arbitraire déguisé en correctif.

| | Avant | Après |
|---|---:|---:|
| Sorts de classe complets | 415 / 418 | **416 / 418** |
| Osamodas | 95,5 % | **100 %** |

⚠️ **Ce qui est prouvé, et ce qui ne l'est pas.** Le branchement se vérifie : l'effet cesse d'être
sans lecteur, et l'audit monte. Que la portée minimale change réellement à l'écran ne se voit que
dans le client graphique — le robot ne lit pas les infobulles de sorts.

---

### ALT-022 · Féca et Roublard : ~~du game design~~ — **les deux mécaniques sont documentées**
**Domaine** `Sorts de classe` · **Sévérité** `mineur` · **Statut** `ouvert — faisable, chiffré`

> ## ⚠️ REQUALIFIÉE APRÈS RECHERCHE — je m'étais arrêté trop tôt
>
> J'avais écrit « il n'y a pas de système, l'implémenter c'est créer une mécanique entière » et
> « trois décisions de game design ». **Les deux mécaniques sont publiques et précises.** Ce qui
> manquait n'était pas la spécification, c'était d'être allé la chercher.
>
> **Roublard — les illusions.** Le sort crée **3 illusions** du Roublard. Ce sont des **leurres
> statiques** : elles ne lancent aucun sort, n'attaquent jamais, ne jouent pas leur tour,
> n'apparaissent pas dans la timeline, **n'ont pas de vrais points de vie** et **disparaissent
> dès qu'elles sont touchées**. Leur seul rôle est de faire croire à l'adversaire — et à l'IA des
> monstres — que le Roublard peut être sur plusieurs cases.
> Le serveur a déjà le point de départ : `Double` / `DoubleFighter`, une copie du lanceur. Ce
> qu'il faut lui retirer est clair — son tour, ses attaques, ses PV — et la disparition au premier
> dégât est une règle simple. **C'est du travail moteur borné, pas une invention.**
>
> **Féca — la Puissance (glyphes).** L'effet correspond à une caractéristique dédiée, et la
> formule est publique :
>
> > dégâts avant résistances ≈ dégâts de base du glyphe × (1 + Puissance glyphes / 100)
>
> Elle n'améliore **que** les dégâts produits par les glyphes, pas les sorts du Féca.
> ⚠️ **Et c'est ici qu'est le vrai obstacle, qui n'est pas celui que je croyais** : la
> caractéristique `GLYPH_POWER` **existe** sur ce serveur… et **n'est lue nulle part**. Poser le
> bonus tel quel produirait un **effet inerte** — exactement ce que la règle du projet interdit.
> Ce qui manque n'est donc pas la valeur ni la cible, c'est le calcul dans les dégâts de glyphe.
> ⚠️ **À vérifier au passage : notre ancien serveur 2.68 a un gestionnaire pour cet effet**
> (`OneAirGlyphPowerBuff`), qui pose ce même bonus. S'il n'y lit pas davantage `GLYPH_POWER`, cet
> effet y est **inerte depuis toujours** — un faux vert à requalifier là-bas aussi.
>
> Sources : [Perplexity — mécanique des illusions et de la Puissance (glyphes)](https://www.dofus.com/fr/mmorpg/actualites/news/1471351-osatopia-changelog-classes) ·
> [Gamosaurus — passifs et actifs Temporis 8](https://www.gamosaurus.com/jeux/dofus/dofus-tous-les-passifs-actifs-des-classes-temporis-8-osatopia-2)

**Le constat d'origine, gardé pour mémoire** — il reste exact sur ce que le SERVEUR contient,
et faux sur ce qui est connaissable :

**Roublard — « Roublardise » (13431), `Effect_Illusions` (1097).** Le mot « Illusion » n'apparaît
dans **aucun** des 2 806 fichiers du serveur. Il n'y a pas de gestionnaire manquant : il n'y a pas
de système. L'implémenter, c'est créer une mécanique entière.

**Féca — « Mise en Garde » (12997), `Effect_IncreaseGlyphDamages` (1166).** Le système de glyphes
existe (11 fichiers), mais l'effet **ne désigne aucun sort** : ses paramètres décodés donnent
`Min = 160` et rien d'autre — une magnitude, pas une référence. Il augmente donc les dégâts des
glyphes **du lanceur en général**, ce qui suppose un modificateur de dégâts propre aux glyphes
que Giny n'a pas. Et « 160 » ne dit pas s'il s'agit d'un pourcentage ou d'un plat.

> **Pourquoi je m'arrête là.** La règle du projet est de ne jamais implémenter ce que les données
> ne spécifient pas entièrement. Ici il faudrait choisir : à quels glyphes le bonus s'applique
> (ceux déjà posés ? les suivants ?), s'il se cumule, et ce que vaut 160. Ce sont trois décisions
> de game design, pas trois lignes de branchement.
>
> **L'Osamodas, lui, s'est branché en dix minutes** (`ALT-021`) précisément parce que rien n'y
> était à décider. La différence entre les deux cas est la seule chose qui compte ici.

---

### ALT-024 · Trente-trois effets de sort n'agissaient pas, alors que leur mécanisme était écrit
**Domaine** `Combat` · **Sévérité** `majeur` · **Source** audit + lecture du code · **Statut** `corrigé`

Le serveur lisait ces effets, les reconnaissait, et **ne faisait rien**. Aucune erreur, aucune
ligne dans le journal des actions non gérées : un silence parfait. C'est le mode de panne le plus
coûteux du projet, parce que rien ne le signale — ni au joueur, ni à nous.

`ALT-021` (l'Osamodas) était le premier cas de ce motif. Il y en avait trente-deux autres.

**Ce que ça cassait, en français :**

| Ce qui ne marchait pas | Sorts touchés |
|---|---:|
| Les bonus et malus **en pourcentage** (« +50 % PA », « −10 % Force ») | 32 |
| Les **poussées et attirances forcées** — personne ne bougeait d'une case | 52 |
| Les **éclaboussures de dégâts par élément** — les bombes du Roublard | 22 |
| Le **renvoi de dommages**, dont la Bandelette Ancestrale | 16 |
| Les **malus de dommages élémentaires** (Aspique, Cobrage) | 2 |
| Retirer des points de vie, poser un temps de relance, voler la vie dans son pire élément | 8 |

**Aucune règle n'a été inventée.** Trois familles seulement, toutes déjà écrites côté serveur :

1. **Des identifiants en double.** Ankama donne parfois deux numéros au même effet, et
   l'énumération du serveur le dit elle-même par un suffixe : `Effect_AddVitalityPercent_2844`
   à côté de `Effect_AddVitalityPercent`. Il n'y avait qu'à brancher le second sur le lecteur du
   premier. Six cas.
2. **Des variantes par élément d'un lecteur générique.** Les éclaboussures existaient en version
   « élément du coup reçu » ; leurs six déclinaisons (neutre, terre, feu, eau, air, meilleur
   élément) n'avaient rien. Le lecteur sait déjà travailler avec un élément — on lui dit
   simplement lequel.
3. **Un calcul écrit, branché sur un seul effet.** Le pourcentage de caractéristique était
   implémenté depuis toujours et ne servait qu'à **un** effet sur quinze. Le fichier des malus
   portait même déjà, dans son code, des cas pour deux effets que personne ne lui avait branchés :
   le serveur les ATTENDAIT.

**Ce qui a été écarté, et pourquoi.** Cinq effets fréquents se branchaient facilement sur le
système de « modificateurs de sort » — nombre de lancers par tour, bonus de soin, coup critique,
dommages du sort. **On ne les a pas branchés** : ce système déclare dix-huit sortes de
modificateurs et le serveur n'en LIT que quatre. Poser les autres aurait produit un effet visible
dans l'infobulle et sans aucune conséquence en combat — un faux vert de plus.

| | Avant | Après |
|---|---:|---:|
| Effets de sort avec lecteur | 294 / 370 — **79,5 %** | **327 / 370 — 88,4 %** |
| Sorts touchés par un effet mort | 435 | **268** |

**Prouvé en jeu** — l'attirance forcée, par « Attirance Spiritueuse » (sort 11747, un seul effet,
aucune contrainte de lancer) : deux lancers sur des ennemis à 10 et 20 cases, deux déplacements
annoncés par le serveur (cellule 57 → 100, puis 392 → 351), tous deux avec **nous** comme lanceur.
Avant la correction, ce test échouait — c'est ce qui lui donne sa valeur.

Mode `effets` du robot, et trois nouvelles routes d'audit (`/OneAirAudit/effets`,
`/sort?id=`, `/porteurs?effet=`) qui rendent le prochain tri de ce genre bien moins cher.

⚠️ **Ce qui est prouvé, et ce qui ne l'est pas** (état au 13 août, fin d'après-midi) :

| Famille | En jeu ? | Comment |
|---|---|---|
| Déplacements forcés (1021, 1022) | ✅ prouvée | deux attirances sur des ennemis à 10 et 20 cases, deux déplacements annoncés par le serveur avec nous comme lanceur |
| Renvoi de dommages (220) | ✅ prouvé | 226 points de vie encaissés, **deux renvois** annoncés par le serveur (`GameActionFightReflectDamagesMessage`), nous comme renvoyeur |
| Bonus et malus en pourcentage | ❌ **non prouvée** | voir ci-dessous |
| Éclaboussures par élément | ⛔ **non prouvable par un lancer direct** | voir ci-dessous |

**Pourquoi les éclaboussures ne se lancent pas.** Leur lecteur commence par réclamer un *jeton de
dégâts* — le coup qui les déclenche — et rend la main sans rien faire s'il n'y en a pas. Or ce
jeton n'est posé qu'à un seul endroit du serveur : quand l'effet est exécuté **par un
déclencheur**, pas par un lancer de joueur. C'est cohérent avec ce que sont ces sorts — les
bombes du Roublard et les renvois de dégâts, qui n'existent qu'en réaction à un coup.

Conséquence pratique : les sorts porteurs sont presque tous à **0 PA et portée 0-0**, c'est-à-dire
des sous-sorts. Les rares qui sont lançables (« Charisme Piquant », 4 PA, portée 1-8) ne feraient
rien de plus, faute de jeton. **Prouver cette famille demande de reproduire la mécanique de
bombe** — un sort parent qui inflige des dégâts et déclenche l'éclaboussure. À part entière.

**État au soir du 13 août : la mesure du pourcentage est SUSPENDUE, et le blocage est côté
instrument.** Cinq tentatives, cinq fois « zéro coup ». Chacune a livré un vrai défaut du robot
— tous corrigés, tous documentés en `ALT-026` — et aucune n'a mis le serveur en cause. Ce qui
reste est simple à énoncer : **le robot n'a encore jamais démontré qu'il infligeait le moindre
dégât sur ce serveur.** Tant que ce point n'est pas établi, mesurer un bonus de dégâts n'a pas
de sens. C'est par là qu'il faut reprendre, avec le mode `degats`, avant de revenir aux
pourcentages.

> ## ⚠️ ET LE VERDICT SUR LES 43 RESTANTS ÉTAIT TROP RAPIDE
>
> J'ai écrit que les 43 effets encore sans lecteur « demandent d'écrire des mécaniques qui
> n'existent nulle part ». **J'en ai cherché deux sur internet, les deux se sont révélés
> parfaitement documentés** — la Puissance (glyphes) du Féca et les illusions du Roublard, avec
> formule et comportement précis (`ALT-022`).
>
> « Ça n'existe nulle part » était vrai **dans le code**, pas **dans la connaissance
> disponible**. La passe est donc à refaire, effet par effet et recherche à l'appui, en
> commençant par les plus fréquents — le châtiment du Sacrieur (109 occurrences),
> l'esquive de dégâts (85), le seuil de vie (55).
>
> **La règle qui manquait à mon tri** : avant de classer un effet « mécanique inexistante »,
> chercher ce que le JEU en dit. Le serveur ne contient qu'une partie du savoir.

#### Passe du 13 août au soir — cinq modificateurs de sort, avec leurs lecteurs

**La source qui fait foi n'était pas internet, elle était dans le client.** Chaque effet porte un
`descriptionId` dans `Effects.d2o`, qui se résout dans `i18n_fr.d2i` : c'est la phrase qu'Ankama
affiche au joueur, donc la spécification exacte. Cinq minutes de lecture ont donné les dix-huit
descriptions de la famille « modificateur de sort », sans rien deviner.

| Effet | Description officielle d'Ankama | Type | Action |
|---|---|---|---|
| 286 | Réduit l'intervalle de relance du sort #1 de #3 | `CAST_INTERVAL` | déboost |
| 290 | Augmente le nombre de lancers maximal par tour du sort #1 de #3 | `MAX_CAST_PER_TURN` | boost |
| 291 | Augmente le nombre de lancers maximal par cible du sort #1 de #3 | `MAX_CAST_PER_TARGET` | boost |
| 297 | Désactive le lancer du sort #1 sur une case occupée | `OCCUPIED_CELL` | fixe à 0 |
| 299 | Active le lancer du sort #1 sur une case libre | `FREE_CELL` | fixe à 1 |

**Le protocole déclare 18 types de modification ; le serveur n'en lisait que 4** — portée
minimale, portée maximale, coût en PA, dégâts de base. Poser les cinq autres sans écrire leur
lecteur aurait été exactement le défaut que cette fiche raconte : un effet qui s'applique,
s'affiche chez le client, et ne change rien. Chacun est donc arrivé avec le sien —
`Fighter.CanCastSpell` pour les cases, `SpellHistory` pour les lancers et l'intervalle.

**L'autorisation est portée par l'EFFET, pas par sa valeur** (297 et 299 valent tous deux 1 dans
la donnée) : c'est le verbe de la description qui tranche. Lire la valeur aurait donné deux
permissions là où il y a une permission et une interdiction, et « Karchamrak » — qui pose les deux
sur le même sort — serait devenu sans effet au lieu de le restreindre aux cases libres.

Couverture des effets de sort : **88,4 % → 89,7 %** (327 → 332 sur 370).

**Prouvé en jeu sur « Barristion » (26259)**, un sort de classe d'Osatopia 2 qu'Ankama a rendu
idéal sans le vouloir : il porte l'effet 290 **sur lui-même** (+1 lancer, un tour), sa fiche
n'autorise que **2 lancers par tour**, et il **rend 3 PA** à chaque lancer — le PA n'est donc
jamais la contrainte, seul le plafond l'est.

```
lancers demandés dans le tour : 8
autorisés par la fiche        : 2
acceptés par le serveur       : 3
```

Trois : les deux de la fiche, plus un du modificateur. Au lancer près.

**Quatre versions de ce contrôle ont menti avant celle-là**, et aucune n'accusait le bon coupable :

1. **Il visait l'ennemi le plus proche — à 33 cases**, quand « Barristion » porte à 3. Les huit
   lancers sont partis en refus de portée et le verdict fut « le modificateur ne change rien »,
   sur un sort **jamais lancé une seule fois**. Le comptage était juste, la conclusion fausse.
2. **Corrigé en visant une case voisine libre**, il n'en trouvait aucune : le robot ne connaît que
   les cellules qu'on lui a proposées au placement. Il a fallu faire apparaître le groupe sur
   place pour que les deux camps soient au contact.
3. **Il comptait le TOTAL du combat**, pas le maximum par tour : « PROUVÉ — 15 lancers là où la
   fiche en autorise 2 », sur six tours dont trois joués. Cinq par tour, pas quinze. Un plafond
   « par tour » ne se lit que par tour — et je l'avais écrit noir sur blanc dans le code avant de
   l'oublier trois heures plus tard.
4. **Le compte corrigé a rendu 8 sur 8**, ce qui aurait dû être une bonne nouvelle et n'en était
   pas une : cela voulait dire que le bonus s'empilait sans fin. C'est ce chiffre suspect qui a
   fait remonter `ALT-030` — un défaut de données vieux de l'import, que mon correctif venait de
   transformer en faille.

#### 14 août — le silence de « Laisse Spirituelle » est EXPLIQUÉ : le serveur avait raison sur toute la ligne

Trois refus légitimes empilés, aucun bug. La lecture des `SpellLevels.d2o` du client les donne
tous les trois en une requête :

```
sort 27644 — PA 8 · portée 1-1 · niveau mini 60
             critères d'état : HS!4378 & HS!2767 & HS!3076 & HS=5012
```

1. **Il exige l'état 5012**, dont le nom ne laisse aucun doute : *« Laisse Spirituelle : Altéré
   mort »*. C'est le verrou d'Ankama — on ne ressuscite que s'il y a quelqu'un à ressusciter.
2. **Il porte à UNE case exactement**, et le contrôle le lançait à distance 2.
3. **Et surtout : c'est le sort ultime OSAMODAS**, quand le personnage d'épreuve est un
   **Sadida**. Le `.spell 27644` le lui avait donné artificiellement — sans le passif de classe
   « Ami des Bêtes » (27631) qui arme toute la chaîne.

**La chaîne officielle, reconstituée de bout en bout**, et elle est élégante : le passif arme
27662 sur l'invocateur avec le déclencheur `CI` (à chaque invocation) ; ce sort se propage à
l'Altéré invoqué et y arme un déclencheur `X` (à la mort) ; quand l'Altéré meurt, il pose l'état
5012 sur son dresseur, ce qui débloque enfin l'ultime. **Giny sait lire tout ça** — `X` est parsé
en `OnDeath` (`Effect.cs`) et émis dans `Fighter.Die`. Rien ne manque côté moteur.

> **La règle que ça ajoute** : un sort de CLASSE ne se teste pas sur n'importe quel personnage.
> `.spell` donne le sort, pas le kit qui le rend jouable — ni le passif, ni les états, ni le
> niveau. Un contrôle qui l'ignore mesure un refus et l'appelle un bug.
>
> Un commentaire faux du robot y a contribué : `CreerPersonnageAsync` annonçait « classe 10 =
> Iop » alors que 10 est le **Sadida**. Corrigé, avec la table des classes en renvoi.

**Ce qu'il reste pour prouver l'effet 1034** : un témoin **Osamodas** de niveau ≥ 60, avec un
Altéré à faire mourir, et le lancer à portée 1. Le handler, lui, n'a jamais été appelé une seule
fois — il n'a donc toujours rien prouvé, ni dans un sens ni dans l'autre.

#### L'effet 1034 « Laisse Spirituelle » — branché, **contredit par la mesure** *(diagnostic ci-dessus)*

Le moteur savait déjà tout faire : `Fighter.Revive` existe, `Team.GetLastDeadFighter()` aussi, et
un handler frère les utilise depuis toujours pour l'effet 1051. Seul le fil manquait. Le sort dit
exactement ce qu'il attend : *« Ressuscite le dernier Altéré mort du lanceur avec la totalité de
ses points de vie »*, et sa donnée porte `Min = 100`.

Deux nuances assumées, écrites dans le code plutôt que découvertes plus tard : le handler suit la
description de l'EFFET (« le dernier allié mort », donc `GetLastDeadFighter()` sur l'équipe) là où
le SORT dit « du lanceur » — la différence ne se voit qu'en groupe ; et **aucun état « zombie »**
n'est posé, contrairement au handler frère, parce que rien ne l'écrit ici.

⚠️ **La mesure en jeu ne le confirme PAS, et je ne l'inscris donc pas comme fait.** Le déroulé a
pourtant fonctionné de bout en bout — l'Altéré est invoqué, `.tuerinvocations` le tue (« 1
invocation(s) éliminée(s) », mort du combattant −2 observée), le lancer de « Laisse Spirituelle »
part sur une case libre — et **rien ne revient**. Le serveur n'annonce aucune résurrection.

Ce qu'il reste à départager, et qu'un seul essai de plus tranchera : le lancer a-t-il été **refusé**
(le sort est « soumis aux contraintes de lancer d'un Altéré », ce qui peut cacher un critère
d'état ou une exigence de case), ou **accepté sans effet** ? La trace ne porte aucune confirmation
de lancer pour 27644 — ce qui penche pour le refus, mais **penche n'est pas prouve**.

**Instrument neuf au passage** : la commande admin `.tuerinvocations`, pendant de `.nuke` côté
allié. Sans elle rien ne permet d'éprouver un sort de résurrection : le joueur d'Osatopia
n'inflige aucun dégât par conception, il ne peut donc pas tuer sa propre invocation, et attendre
que les monstres s'en chargent transforme un contrôle en loterie.

**Et un piège de lecture évité de justesse** : `Fighter.Revive` renvoie un
`GameActionFightSummonMessage` — le MÊME message qu'une invocation ordinaire. Un contrôle qui
aurait compté les invocations aurait répondu « prouvé » sur n'importe quel sort qui invoque. Ce
qui distingue les deux est l'IDENTIFIANT : un combattant qu'on a vu mourir et qui reparaît n'est
pas une invocation neuve. Le robot tient désormais les deux listes à part.

#### L'effet 2028 « Piqûre » — branché, **pas encore prouvé en jeu**

Un dresseur transmet **50 % de ses caractéristiques élémentaires primaires et de sa Puissance** à
son Altéré allié, sans rien perdre lui-même (cf. `ALT-031` pour la source). Les cinq identifiants
de la donnée correspondent exactement à la phrase du client : 10 Force, 13 Chance, 14 Agilité,
15 Intelligence, 25 Puissance.

**Le point qui décide de tout est la SOURCE de la lecture** : on lit la caractéristique du
**lanceur**, jamais celle de la cible. C'est le sens même du sort — les grades du roster Osatopia 2
sont livrés vides, un Altéré n'a aucune stat propre. Lire celle de la cible aurait donné 50 % de
zéro : un effet qui s'applique, que le client affiche, et qui ne change rien.

⚠️ **Il n'est pas encore prouvé en jeu, et je ne le compte donc pas comme fait.** Le serveur ne
rediffuse rien quand une caractéristique d'invocation change (`Fighter.OnStatsBuff` est vide) :
l'observer demande un instrument neuf — lire le delta annoncé par le message d'effet dissipable,
puis le confronter aux dégâts réellement infligés par l'Altéré. Fiche de suivi ouverte.

Couverture des effets de sort après ce branchement : **90,0 %** (333 sur 370).

**Ce qui reste de la famille, et pourquoi** : 282 (portée rendue modifiable), 283 (dommages fixes
du sort), 284 (soins fixes), 287 (critiques) et 798 (cible visible) ont eux aussi un lecteur
identifié — respectivement `GetSpellZone`, le calcul de dégâts, celui de soins, `RollCriticalDice`
et une notion de cible visible qui n'existe pas encore côté serveur. **Aucun ne porte sur un sort
d'Osatopia 2 ou de Temporis VIII** : ils attendront un besoin réel plutôt qu'une couverture
d'audit qui monte pour rien.

**Pourquoi le pourcentage résiste à la mesure, et ce n'est pas un défaut du serveur.** Un bonus
en pourcentage ne produit **aucun message** : il ajoute une valeur au contexte d'une
caractéristique, et le serveur ne rediffuse ni les caractéristiques d'un combattant après un
buff, ni ses points de vie maximum. Trois pistes ont été écartées après lecture du code :

- relire la caractéristique — elle rendrait sa valeur du **début** de combat, et le test
  conclurait « rien n'a bougé » sur un serveur parfaitement correct ;
- écouter l'annonce du buff — elle porte le **pourcentage**, pas la valeur calculée : c'est une
  déclaration d'intention, pas une conséquence ;
- `OnStatsBuff` — la méthode existe et **son corps est vide**.

La seule preuve possible est donc **indirecte** : lancer un buff de Force, puis un sort de Terre,
et comparer les dégâts. C'est la méthode d'invariant du mode `degats`, et elle demande un test à
part entière. À faire ; en attendant, ne pas écrire que la famille est prouvée.

---

### ALT-026 · Le robot prenait les refus des monstres pour les siens — et passait ses combats à marcher
**Domaine** `Outillage` · **Sévérité** `majeur` · **Source** mesure des bonus en pourcentage · **Statut** `corrigé`

Quand un lancer de sort échoue, le serveur l'annonce par un message que `Fighter.cs` envoie avec
`Fight.Send` — c'est-à-dire **à tous les combattants**. Chaque lancer raté d'un monstre nous
parvenait donc, et le robot les comptait pour les siens.

**Ce que ça produisait**, et pourquoi personne ne l'avait vu : le robot croyait son propre lancer
refusé, décidait de « se rapprocher » au lieu de lancer, et recommençait au tour suivant. **Un
combat entier passé à marcher, sans lancer une seule fois** — et une mesure qui rendait zéro coup
en concluant que l'effet mesuré était inerte.

C'est exactement le motif qui revient depuis le début du projet : *l'instrument accuse le serveur
de son propre défaut*. Ici il l'a fait de la façon la plus coûteuse, en produisant un silence
plutôt qu'une erreur.

**Le correctif** : un refus n'est retenu que si un lancer À NOUS attend une réponse. Le drapeau
est levé juste avant l'envoi de la demande, et retombé dès que le serveur annonce notre lancer.
Pendant notre tour les monstres ne jouent pas : la fenêtre est sûre. Les refus des autres sont
désormais journalisés à part, en trace.

> **La leçon, et elle vaut au-delà de ce cas** : un message de combat est diffusé à toute
> l'assemblée sauf preuve du contraire. Avant de lire un message comme parlant de soi, vérifier
> **qui l'envoie et à qui** — `Fight.Send` veut dire tout le monde. Trois listes du robot avaient
> déjà été dédoublées pour cette raison (les déplacements forcés, les renvois de dommages) ; ce
> refus-là était passé au travers.

**Second défaut, découvert dans la foulée : le PASSIF du personnage volait l'attribution de ses
propres coups.** Le robot ne comptait un dégât comme sien que s'il suivait immédiatement
l'annonce du sort mesuré — et refermait cette fenêtre au premier autre lancer, *y compris les
siens*. Or le passif de la classe (la Poupépinière du Sadida) enchaîne trois sous-sorts juste
après chaque action. La fenêtre se fermait donc avant que les dégâts n'arrivent, et **tous les
coups du sort mesuré étaient perdus** : un combat entier de dégâts bien infligés, et une mesure
qui rendait zéro.

Deux corrections, qui se complètent :

- seul le lancer d'un **autre combattant** referme la fenêtre — un lancer à nous d'un autre sort
  ne la touche plus (ces sous-sorts ne frappent personne : apparence, glyphes, états) ;
- et le coup n'est retenu que si le serveur **nous désigne comme source** (`sourceId`), ce qui
  rend l'attribution robuste même si un sous-sort venait un jour à frapper.

C'est le même piège que celui de « Ronce », mais venu du personnage au lieu du sort — et donc
invisible en lisant seulement les données du sort d'épreuve.

**Troisième défaut, et le plus embarrassant : le robot tirait sur ses propres alliés.** Il visait
« le combattant le plus proche autre que moi », ce qui inclut **nos propres invocations**. Le
passif de la classe en pose plusieurs dès le premier tour, et elles se placent juste à côté du
personnage : le robot les prenait pour la cible la plus proche. Le serveur acceptait le lancer —
un sort à masque ennemi visant un allié ne touche personne, ce n'est pas une erreur — et
n'infligeait rien. Encore « 0 coup », encore un serveur qui faisait exactement ce qu'on lui
demandait.

Corrigé : chaque combattant est désormais rangé dans son équipe, lue dans son `spawnInfo`, et le
robot ne vise que l'autre camp. **Piège dans le piège** : le `case` qui relève la position passe
avant celui qui relève les caractéristiques, et en C# le premier motif qui accepte gagne — poser
l'équipe au second endroit seulement revenait à ne la connaître pour personne au début du combat,
c'est-à-dire au moment précis où l'on en a besoin.

---

### ALT-029 · Les Tempotons : une seule source sur dix est branchée
**Domaine** `Osatopia / progression` · **Sévérité** `majeur` · **Source** recherche du 13 août au soir · **Statut** `ouvert — faisable, critère par critère`

**Ce que dit l'officiel.** Les Tempotons s'obtiennent **uniquement** en validant des succès de
l'onglet Temporis, et les sources sont nombreuses :

| Source officielle | Chez nous |
|---|---|
| Les Altérés — capturer, et gagner un combat avec chacun | ✅ importée (Mobédex) |
| Vaincre tous les monstres d'une zone | ❌ |
| Vaincre un archimonstre | ❌ |
| Gardiens de donjon (une, deux, trois fois, à une semaine d'écart) | ❌ |
| Paliers de points de succès | ❌ |
| Challenges réussis contre plus fort que soi | ❌ |
| Avis de recherche | ❌ |
| Paliers de niveau de personnage | ❌ |
| Succès cachés | ❌ |

**Et l'absence est délibérée, pas un oubli.** Ces succès reposent sur des critères que le serveur
ne sait pas évaluer — et un critère inconnu répond **vrai**. Les importer tels quels les
validerait tous d'un coup, offrant des milliers de Tempotons gratuits et faisant tomber la frise
entière à la première connexion.

**Ce qui rend la chose faisable** : chaque source est indépendante. On peut brancher un critère,
le prouver en jeu, puis passer au suivant — sans jamais ouvrir la porte à tous les autres.
Commencer par les paliers de niveau (le critère le plus simple) donnerait la méthode.

⚠️ **À dire à Gueks** : aujourd'hui ses joueurs n'ont qu'une source sur dix. Brancher les autres
**accélérera** fortement leur progression sur la frise — c'est un changement d'équilibre, pas
seulement une correction.

Au passage, cette recherche confirme `ALT-016` : les succès officiels sont bien « capturer » et
« gagner un combat avec », jamais « posséder ». Retirer les Tempotons pour simple possession nous
**rapproche** de l'officiel — ce n'était pas un appauvrissement arbitraire.

Sources : [FAQ officielle Osatopia](https://www.dofus.com/fr/forum/1081-dofus/2373177-temporis-vii-osatopia-faq) ·
[Dofus pour les Noobs — succès et Tempotons](https://www.dofuspourlesnoobs.com/)

---

### ALT-031 · La mécanique d'un effet est écrite dans la description du SORT, pas dans celle de l'effet
**Domaine** `Méthode` · **Sévérité** `majeur` · **Source** une heure de recherche pour rien · **Statut** `acquis — à appliquer à tout le reste`

**Ce n'est pas un bug du serveur, c'est un défaut de ma méthode**, et il a coûté plus cher que
n'importe quelle fiche de cette page.

Pour brancher l'effet **2028**, j'avais sa description officielle : « Transfère #3% de la
caractéristique #1 ». Elle laisse ouverte la seule question qui décide de tout — **le lanceur
perd-il ce qu'il donne ?** J'ai cherché sur internet, sans rien trouver de concluant, et j'étais
sur le point de classer l'effet « non spécifié ».

La réponse était dans le client depuis le début, à un endroit que je n'avais jamais ouvert : la
description du **SORT** (`Spells.d2o.descriptionId` → `i18n_fr.d2i`). Ankama l'écrit pour le
joueur, en français, sans jargon — elle nomme la mécanique en toutes lettres :

| Sort | Effet | Ce que le client dit au joueur |
|---|---|---|
| 27641 « Piqûre » | 2028 | *« Lui **transmet** 50 % des caractéristiques élémentaires primaires et de la Puissance du lanceur. »* |
| 27644 « Laisse Spirituelle » | 1034 | *« Ressuscite le dernier Altéré mort du lanceur avec la **totalité** de ses points de vie. Le sort est soumis aux contraintes de lancer d'un Altéré. »* |
| 26306 « Châtiment » | 788 | *« Augmente leur Puissance **à hauteur des dommages qu'ils ont reçus**. […] dommages à distance : augmente ses PM ; en mêlée : ses PA. »* |
| 26320 « Transposition Vitalesque » | 1164 | *« le soigne immédiatement et le soigne **d'une partie** de ses dommages subis par les ennemis »* |
| 27231 « Ondulation » | 1072 | *« **Provoque** l'ennemi ciblé et lui occasionne des dommages Neutre selon les PV érodés d'Élémort. »* |

Cinq effets qui figuraient parmi « ceux dont la mécanique n'existe nulle part » : cinq mécaniques
écrites noir sur blanc, dans un fichier qu'on lit déjà tous les jours pour les noms d'objets.

**La règle** : quand la description d'un EFFET est générique, lire celle du SORT qui le porte.
L'effet décrit une brique de moteur, le sort décrit le comportement — et c'est le comportement
qu'on doit reproduire. Chercher sur internet vient **après**, pas avant.

**Ce que la donnée seule ne dit toujours pas.** Même avec la description du sort, deux points
restent ouverts sur le Châtiment (788) : à quel rythme la Puissance monte « à hauteur des dommages
reçus » (un pour un ?), et ce que valent le plafond `max = 100` et la durée `valeur = 2` de la
donnée. **Je ne sais pas**, donc il n'est pas branché — mais on est passé de « mécanique
inconnue » à « une formule à préciser », ce qui n'est pas la même fiche.

---

### ALT-034 · Les 35 effets sans lecteur, triés par ce que la donnée en dit — **9 sont mûrs, 4 sont indécidables**
**Domaine** `combat / effets` · **Sévérité** `majeur` · **Source** audit + d2o du client 2.69 · **Statut** `trié, à traiter`

L'audit nomme 35 effets sans lecteur. Jusqu'ici ils formaient un tas indifférencié. Ils sont
maintenant triés par le seul critère qui compte ici : **la donnée dit-elle entièrement ce que
l'effet fait ?** — sans quoi la règle du projet interdit de l'implémenter.

Méthode : la description i18n de l'effet lui-même (`Effects.d2o.descriptionId`) **plus** celle du
premier sort porteur qui en a une (`ALT-031` : la mécanique est souvent écrite dans la description
du SORT). Balayage des 43 072 niveaux du client.

**Une erreur de tri, corrigée en route** : j'ai d'abord classé « pas de description de SORT » comme
« pas spécifié », ce qui rangeait 20 effets sur 35 en indécidables. C'est faux — beaucoup d'effets
se décrivent complètement eux-mêmes (« Ressuscite un allié », « Vole #1 à #2 Vitalité »,
« Déclenche les pièges »). La règle d'`ALT-031` dit que la description du sort **complète** celle
de l'effet quand elle est vague, pas qu'elle la remplace.

#### A. Entièrement spécifiés — implémentables tels quels

**Et neuf d'entre eux sont la MÊME famille : les modificateurs de sort.** C'est la suite directe
d'`ALT-031` — `SpellModifierTypeEnum` en déclare 18, Giny n'en lisait que 4, on en a branché 5
(286, 290, 291, 297, 299). Ces neuf-là sont coulés dans le même moule et partagent le lecteur
existant `OneAirSpellModifierBuff` :

| Effet | Occ. | Ce que la donnée dit |
|---|---:|---|
| 283 | 26 | Augmente les Dommages fixes du sort #1 de #3 |
| 287 | 24 | Augmente les Critiques du sort #1 de #3 % |
| 798 | 16 | Active le lancer du sort #1 sur une cible visible |
| 284 | 11 | Augmente les Soins fixes du sort #1 de #3 |
| 2906 | 10 | Fixe la portée minimale du sort #1 à #3 |
| 314 | 4 | Active le lancer du sort #1 sur une case occupée |
| 2824 | 3 | Augmente les dégâts de base de tous les sorts de #3 |
| 282 | 1 | Rend la portée du sort #1 modifiable |
| 1035 | 1 | #1 : +#3 tour(s) de relance |

**96 occurrences, un seul chantier.** C'est le meilleur rapport de tout ce qui reste.

Les autres, spécifiés mais chacun pour soi : **672 + 671** (74 occ., « #1 à #2 % de la vie de
l'attaquant en dommages Neutre » — et le sort 2153 « Punition du Dopeul » confirme la mécanique),
**9** (85 occ., « esquive #1 % des coups en reculant de #2 cases »), **183 + 184** (50 occ.,
Réduction Magique et Physique), **147** (12 occ., « Ressuscite un allié » — même famille que le
1034 déjà branché), **267** (11, vol de Vitalité), **1164** (10, « les dommages reçus soignent »),
**1072** (9, Provocation), **1025** (3, « déclenche les pièges »), **2989** (1, répartition des
dommages — décrite en toutes lettres par le sort 27599 « Valkyr »).

#### B. Spécifiés, mais hors de proportion

**106** (36 occ., renvoi de sort — mécanique lourde), les six **Confusion horaire / contre-horaire**
770-775 (17 occ. à eux tous, rotation du terrain), **667** (10, « combat annulé », c'est le
Boufbowl), **751** (1, bonus d'XP de monture — il n'y a pas de montures).

#### C. La donnée ne dit rien — et on n'inventera pas

| Effet | Occ. | Ce qui manque |
|---|---:|---|
| **2872** | 55 | « Seuil : #1 PV ». Le seuil est donné, **ce qu'il déclenche ne l'est pas.** |
| **1097 + 1024** | 37 | « Crée des illusions ». Combien, on le sait ; **où elles se posent, non.** C'est la question posée à Gueks. |
| **2876** | 18 | aucune description, nulle part |
| **2883** | 11 | aucune description, nulle part |

Ces quatre-là restent ouverts, et c'est la bonne réponse. `2876` et `2883` étaient déjà classés
« ne pas réinvestiguer » — ce tri le confirme par une autre voie.

**En un chiffre** : sur les 35, **21 sont mûrs**, 10 sont disproportionnés, **4 sont indécidables**.

#### ⚠️ Correction du classement : j'avais trié par le mauvais critère

Ce tri classe les effets par **occurrences brutes**. C'est un mauvais critère, et je m'en suis
aperçu en allant en brancher : un effet porté par sept sorts de monstres du dump 2.68 ne fait pas
avancer ce serveur d'un pouce, quand un effet porté par un sort de classe d'Osatopia 2 laisse une
classe jouable en panne.

Recompté par plage (26000-28999 = Osatopia 2 actif ; 22390-23506 = Osatopia 1 dormant ; le reste =
hérité du 2.68) :

> **Sur les 31 effets manquants restants, SEPT touchent Osatopia 2. Vingt-quatre n'y apparaissent
> pas une seule fois.**

| Effet | Osatopia 2 | Osatopia 1 | 2.68 | Verdict |
|---|---:|---:|---:|---|
| **1072 Provocation** | **9** | 0 | **0** | le seul effet manquant qui soit **exclusivement** d'Osatopia 2 |
| 2876 (sans description) | 9 | 0 | 17 | indécidable |
| **1164 « Les dommages reçus soignent »** | **6** | 0 | 4 | second par le poids |
| 2883 (sans description) | 2 | 0 | 9 | indécidable |
| 2872, 798, 2989 | 1 | — | — | marginaux |

Et le revers, qui est le vrai enseignement : **283 (0 occurrence en O2), 287 (0) et 284 (0)** — les
trois pour lesquels j'ai lancé l'écriture de lecteurs au nom de « 61 occurrences » — **ne touchent
pas du tout le jeu actif.** Le travail garde sa valeur pour les sorts hérités du 2.68, mais ce
n'était pas la priorité que j'ai annoncée. Idem pour 672/671 (74 occurrences, **zéro** en O2),
9 (85, zéro), 183/184 (50, zéro), 147 (12, zéro), 267 (11, zéro).

**La règle à retenir** : sur ce serveur, une occurrence n'est pas une occurrence. Compter sans
filtrer la plage donne un classement qui a l'air rigoureux et qui désigne les mauvais chantiers.

#### 1072 « Provocation » — spécifié par Ankama, et c'est le prochain

L'effet **ne porte aucun paramètre** : `value`, `diceNum`, `diceSide` tous à zéro, seulement une
durée et un masque de cible. Sa mécanique est donc entièrement dans la description du sort — la
règle `ALT-031`, encore. Et « Rogne » (27729) la donne en toutes lettres :

> « Provoque tous les ennemis : **les dommages occasionnés par les ennemis sont redirigés vers
> lui.** »

Les deux-points définissent le mot. Attribution vérifiée effet par effet sur les treize effets du
sort : le 1072 est bien seul à porter la provocation, les bonus de Puissance/Tacle/Poussée et le
cumul « 10 fois » venant d'effets distincts (414, 138, 753) et de sous-sorts (792 → 27785, 27741,
28283).

**BRANCHÉ** — couverture **92,4 % → 92,7 %**, démarrage sans une exception, `lecteur: true`.

**La phrase se lit de deux façons, et j'ai tranché sur trois faits, pas sur une intuition.** Soit
les dégâts sont littéralement TRANSFÉRÉS au provocateur, soit les deux-points expliquent la
*conséquence* — les ennemis s'en prennent à lui, donc leurs dégâts finissent sur lui.

1. **Une redirection porte un pourcentage. Celle-ci n'en a pas.** L'effet **2989** du même jeu de
   données dit « Répartit #1 à #2 % des dommages occasionnés » : quand Ankama redirige, il
   paramètre la part. Le 1072 n'a **aucun** paramètre — c'est un drapeau, pas un calcul.
2. **Aucun sous-sort de « Rogne » ne redirige quoi que ce soit.** Les treize effets attribués un
   par un : l'état, les bonus de Poussée/Puissance/Tacle, leur redonne sur dommages subis — et
   **27741, 27744, 27477 sont des sorts VIDES** (effet 666, « pas d'effet supplémentaire ») dont le
   nom est du **balisage HTML d'infobulle** (« Si dommages subis : », « Cumul max. des effets :
   10 »). Ils m'avaient d'abord fait l'effet de sous-sorts porteurs de mécanique : ce sont des
   lignes de texte.
3. **« Ondulation » (27231) dit seulement « Provoque l'ennemi ciblé »**, sans un mot de
   redirection, alors qu'il porte le même effet 1072.

Retenu : **la provocation force l'IA à viser le provocateur.** Si Gueks tranche un jour pour la
redirection, ce sera un effet à écrire, pas celui-ci à corriger.

**Le lecteur est en DEUX endroits, et il faut les deux.** Choisir sa cible et marcher vers elle
sont deux décisions distinctes de `MonsterBrain` :

- `CastOnEnemyAction.GetEfficiency` — **+100**, contre les +10 des deux règles existantes. Un bonus
  qui ne ferait que « pencher » le choix se laisserait battre par la proximité ou par une cible
  agonisante, et on ne saurait jamais si la provocation marche.
- `MoveToTarget.Apply` — l'IA marche vers le provocateur au lieu de l'ennemi le plus proche. Sans
  ça, un monstre provoqué depuis l'autre bout du terrain resterait planté à taper son voisin : la
  provocation aurait eu l'air de ne fonctionner qu'au corps à corps.

**Deux gardes dans le lecteur** : un provocateur **mort** ne provoque plus (sinon l'IA irait
s'acharner sur un cadavre), et **la provocation la plus récente l'emporte** quand deux ennemis
provoquent le même combattant.

**Limite assumée, écrite dans le code** : la provocation n'agit que sur un combattant piloté par
l'IA. Un joueur provoqué reste libre de viser qui il veut — lui interdire un lancer serait une
règle que la donnée ne demande pas. En Osatopia 2 ça n'enlève rien : les trois porteurs provoquent
des monstres et des Altérés, tous joués par l'IA.

**Pas encore prouvé en jeu.** Ce qu'il faudra observer : un monstre à portée de deux ennemis, dont
l'un le provoque, doit changer de cible — et un monstre provoqué de loin doit **se déplacer** vers
son provocateur. La ligne d'état affichée ne prouve rien, comme toujours.

#### 1164 « Les dommages reçus soignent » — branché, couverture **93,0 %**

Second par le poids Osatopia : 6 occurrences, portées par « Transposition Vitalesque » (26320 et
26323), le sort ultime du Sacrieur. Le pourcentage vit dans `value`, seul : 30 en Osatopia, 100
sur « Chance Tournante » et « Chance Insolente », 70 sur « Fusion élémentaire ».

La description du sort le confirme mot pour mot — « le soigne d'une **partie** de ses dommages
subis par les ennemis » — et **« Chance Tournante » le corrobore par un autre chemin** : elle pose
le 1164 à 100 % **et** l'effet 1163 « Dommages subis ×200 % ». On encaisse le double, on récupère
tout. Le compte tombe juste, ce qui ne serait pas le cas si le 1164 faisait autre chose que rendre
un pourcentage.

**Trois choix, dits plutôt que devinés :**

1. **On soigne des PV RÉELLEMENT perdus, pas des dégâts calculés.** Un coup absorbé par un
   bouclier ne fait perdre aucune vie ; en rendre 30 % soignerait pour un mal qui n'a pas eu lieu.
   Le lecteur prend `DamageResult.LifeLoss`.
2. **Seuls les coups d'un ENNEMI soignent.** C'est la seule description qui parle de la source
   (« subis par les ennemis »). Sans cette garde, les dégâts de renvoi **et l'auto-sacrifice du
   sort lui-même** — son effet 1048 retire 10 % des PV du lanceur — rendraient de la vie, ce que
   personne n'a écrit. Les quatre porteurs du 2.68 n'ont aucune description : rien n'y contredit.
3. **Un coup mortel ne ressuscite pas.** Faire survivre à une frappe létale serait une règle que
   la donnée ne demande pas.

Le lecteur est dans `Fighter.InflictDamage`, **après** le retrait des points de vie — le seul
moment où le mal effectivement subi est connu. Le soin passe par `Heal`, donc par le chemin normal
(plafond aux PV max, état « incurable » respecté, message au client) et **ne peut pas boucler** :
un soin n'est pas un dommage.

**Non prouvé en jeu.** À observer : un porteur à 30 % qui encaisse 100 doit finir à −70, pas à
−100 — et un coup encaissé sur un bouclier ne doit rien rendre du tout.

#### Second lot : trois lecteurs écrits, trois effets branchés — **couverture 92,4 %**

Les trois types qui n'avaient aucun lecteur en ont un. **La difficulté n'était pas de poser le
modificateur, c'était de trouver où dans la formule il agit.**

| Effet | Type | Lecteur écrit | Pourquoi là |
|---|---|---|---|
| 283 | `DAMAGE` | `Damage.cs`, terme `fixBonus` | « Dommages **fixes** » : +10 vaut +10 |
| 284 | `HEAL_BONUS` | `Healing.cs`, après le multiplicateur | miroir exact de la caractéristique Soins |
| 287 | `CRITICAL_HIT_BONUS` | `Fighter.RollCriticalDice` | la probabilité est un **pourcentage** en 2.69 (1, 5, 10… 30), jamais un « 1 sur N » |

**Le piège évité, et il n'est pas cosmétique** : `DAMAGE` et `BASE_DAMAGE` entrent de part et
d'autre du multiplicateur. `BASE_DAMAGE` grossit le **jet**, donc il est multiplié par la Puissance
et la caractéristique élémentaire — +10 sur un lanceur à 300 % en vaut 40. `DAMAGE` est additif
final. Les confondre aurait donné un effet qui marche « à peu près », c'est-à-dire faux.

**Douze occurrences sur vingt-six REFUSÉES, et c'est le bon résultat.** Sur les 26 occurrences de
l'effet 283, **12 portent `diceNum = 0`** — « Ossature solide » (20722), « L'Éternel conflit »
(20953), « Carreau punitif » (21930), toutes sur le lanceur. Aucun sort n'est nommé, alors que le
libellé d'Ankama dit « du sort #1 ».

La lecture tentante est « zéro = TOUS les sorts ». Elle n'est écrite **nulle part** : ni le
libellé, ni les descriptions des trois sorts porteurs (vides en français dans le client 2.69), ni
le protocole. Ce serait une règle inventée, et généreuse — +50 Dommages sur tout, pour un seul
sort. Ces douze occurrences sont refusées **bruyamment** (`Fight.Warn`) plutôt que posées sur un
sort 0 que personne n'interrogerait. Un seul endroit à toucher le jour où la donnée tranche.

**Mise en perspective, et elle tempère le chiffre** : ces trois effets ont **zéro occurrence dans
Osatopia 2** (cf. la correction de classement ci-dessus). Le gain est réel pour les sorts hérités
du 2.68, il ne débloque aucune classe du jeu actif.

**Comment les prouver — et la mise en garde qui vaut pour les trois.** Le buff posé s'affiche chez
le client **que le lecteur existe ou non** : ce n'est jamais une preuve. Il faut un nombre qui
change dans le journal de combat, à situation identique.

- **283** — « Osbstination » (20742, +3 sur elle-même) : l'écart entre deux lancers doit valoir
  **+3 exactement**. S'il est amplifié, le lecteur est du mauvais côté du multiplicateur ; s'il est
  nul, il ne lit pas. Contre-test : un autre sort ne doit rien gagner.
- **284** — « Fulmisoin » (16110, +20) : `B − A = 20`, indépendant de l'Intelligence.
- **287** — **le plus traître, parce qu'il est probabiliste.** Un seul jet ne prouve rien : il faut
  trente lancers sans puis trente avec, et voir le taux passer de ~30 % à ~40 %. C'est exactement
  le cas où un test à faible échelle est le meilleur moyen de conclure à tort. Alternative
  déterministe : porter temporairement un `value` à 100 en base et vérifier que le sort critique
  systématiquement.

#### Suite : le lot des modificateurs, et la ligne de partage qu'il révèle

En allant les brancher, les neuf se sont scindés en deux — et **le critère n'est pas la
difficulté, c'est l'existence d'un LECTEUR**. Relevé sur les 18 types de `SpellModifierTypeEnum` :

| Type de modification | Lecteur | Où |
|---|---|---|
| `CAST_INTERVAL`, `MAX_CAST_PER_TURN`, `MAX_CAST_PER_TARGET` | ✅ | `SpellHistory` |
| `OCCUPIED_CELL`, `FREE_CELL`, `RANGE_MIN`, `RANGE_MAX`, `AP_COST` | ✅ | `Fighter` |
| `BASE_DAMAGE`, `LOS` | ✅ | `Damage.cs`, `SpellModifier` |
| `DAMAGE`, `HEAL_BONUS`, `CRITICAL_HIT_BONUS`, `VISIBLE_TARGET`, `RANGEABLE`, `CAST_LINE`, `PORTAL_FREE_CELL`, `PORTAL_PROJECTION` | ❌ | **aucun** |

**Trois branchés tout de suite** — leur lecteur existait déjà, ils ne coûtaient que trois lignes :

- **314** « Active le lancer du sort #1 sur une case occupée » → `OCCUPIED_CELL`, `SET 1`. C'est le
  **miroir exact du 297**, et les deux se lisent au même endroit.
- **1035** « #1 : +#3 tour(s) de relance » → `CAST_INTERVAL`, `BOOST`. **L'inverse du 286**, et
  `GetModifierBoost` fait déjà `boosts − deboosts` : rien à ajouter.
- **2906** « **Fixe** la portée minimale du sort #1 à #3 » → `RANGE_MIN`, **`SET`** et non `BOOST`,
  parce que le verbe est « Fixe ». La valeur peut légitimement valoir **zéro** — « Affection » de
  l'Ouginak devient lançable à bout portant, c'est la donnée qui le dit, pas une supposition.

Vérifié sur la donnée réelle avant d'écrire : `diceNum` porte bien l'identifiant du sort modifié,
`value` l'ampleur. Serveur redémarré **sans une exception**, les trois répondent `lecteur: true`.
**Couverture 90,5 % → 91,6 %.**

**Trois demandent d'abord leur lecteur** — 283 `DAMAGE` (26 occ.), 287 `CRITICAL_HIT_BONUS` (24),
284 `HEAL_BONUS` (11), soit 61 occurrences. Les poser sans écrire le lecteur reviendrait à afficher
un bonus chez le client sans rien changer au jeu : exactement l'effet inerte que la règle interdit.

**Trois sont écartés, chacun pour sa raison** : **798** (`VISIBLE_TARGET`) et **282**
(`RANGEABLE`) attendent aussi un lecteur, pour 17 occurrences à eux deux — moins rentable.
**2824** « Augmente les dégâts de base de **tous les sorts** » sort du moule : son `diceNum` vaut
**0**, il ne désigne aucun sort, et toute la table des modifications est indexée par identifiant de
sort. Ce n'est pas un modificateur de sort, c'est un bonus global déguisé — à traiter autrement.

---

### ALT-036 · Un Kroma s'invoque en forme NORMALE — **signalé par Gueks, à reproduire**
**Domaine** `Osatopia / Altérés` · **Sévérité** `majeur` · **Source** **Gueks, 16 août 2026** · **Statut** `ouvert`

Ses mots, en réponse à la question « un Kroma compte-t-il comme un Altéré différent ? » :

> « je sais qu'il y avait un bug dessus, un kroma je le mettais dans mes sorts, le sort était
> affiché comme kroma mais quand je le fais spawn en combat, il est pas kroma il est normale donc
> il doit y avoir un bug »

**C'est le premier bug rapporté par l'auteur du serveur**, et il porte sur la mécanique signature
d'Osatopia 2. Le sort est bien le sort Kroma dans le panneau « Sorts et Altérés » ; le combattant
qui sort du sort ne l'est pas.

**Où chercher, dans l'ordre.** Un Kroma est un **grade**, pas un monstre différent : grades 1-3 =
forme normale, 4-6 = Kroma, même `MonsterRecord`. Trois maillons peuvent perdre le grade entre le
sort et le terrain :

1. **Le lien `KromaSummonSpellId`** — le sort d'invocation Kroma (27300-27449) doit être relié au
   bon template dans `alteres_templates`. S'il pointe le sort normal, tout le reste suit.
2. **Le grade choisi à l'invocation** — c'est lui qui fait le Kroma. `ApplyTrainerSummonGrade`
   prend « le grade le plus haut dont le niveau ne dépasse pas celui du dresseur » **dans la
   famille d'origine** : si la famille n'est pas conservée, un Kroma retombe en 1-3.
3. **`FixKromaStartingSpells`** — rabat un `startingSpellLevelId` de grade manquant sur le premier
   grade valide. Ce repli peut faire glisser un grade 4-6 vers un grade 1.

**Et il y a un piège d'observation dans ce bug.** Il n'existe **aucun sprite de combat Chroma** :
en jeu, la seule différence officielle est le grade, invisible à l'écran. OneAir marque la
variante lui-même (`ApplyKromaLook` : aura Omega + 15 % de taille sur tout grade ≥ 4). Donc
« il est pas kroma » peut vouloir dire deux choses très différentes :

- **l'apparence** ne montre ni aura ni sur-taille → c'est `ApplyKromaLook` qui rate, et le grade
  est peut-être bon ;
- **les statistiques et les sorts** sont ceux de la forme normale → c'est le grade qui est perdu,
  et c'est bien plus grave.

#### ✅ Gueks a répondu, et sa réponse désigne la branche BÉNIGNE

> **a)** « bah il avait la **couleur** normale, altéré pas kroma quand je l'invoque »
> **b)** « **donné commande admin** » · **c)** « ouaaa jsplus mdr » — il ne sait plus l'espèce

**(a) désigne l'APPARENCE**, pas le grade — la branche bénigne des deux. Il fallait poser la
question pour le savoir : à l'écran, les deux se ressemblent exactement.

**(b) désigne la commande qui créait les doublons.** `.alteregivekroma` posait une ligne de
possession **et** remettait un certificat, à chaque exécution. La rejouer laisse une ligne normale
et plusieurs Kroma pour la même espèce — précisément ce qu'on a relevé en base (personnage 3 :
`11:normal`, `12:Kroma`, `14:Kroma`). La résolution étant en `FirstOrDefault`, la ligne normale
pouvait gagner. **Son bug est très probablement celui corrigé ci-dessus.**

#### Un témoin gratuit : le marquage Kroma s'annonce dans le journal

`ApplyKromaLook` ne fait rien si `Grade.GradeId < 4`, et **écrit une ligne quand il agit** :

```
[OneAir/Altere] <nom> en variante Kroma (grade N) — aura appliquée.
```

Elle départage les deux branches **sans aucune instrumentation** : ligne présente = le grade est
bon, le défaut serait au rendu ; ligne absente = `GradeId < 4`, le grade est perdu.

**Relevé : zéro occurrence.** Mais **seules 3 invocations d'Altérés** ont eu lieu depuis le
démarrage, et aucune n'était une Kroma. ⚠️ **Ce zéro ne prouve donc rien** — c'est le piège
« refusé / jamais émis » déjà payé sur les plafonds : deux causes très différentes, un seul zéro.
Faire sortir une Kroma d'abord, relire la ligne ensuite.

#### 🎨 La couleur du Kroma : elle N'EST PAS POSABLE côté serveur — démontré

**La palette existe et elle est extraite** : `o2/oneair-kroma-palette.json`, **150 espèces sur
150**, produite par `client/extract-kroma-palette.py`. Par espèce : cinq teintes dominantes
pondérées par leur surface, RGB et HSV moyens, et l'écart Normal → Kroma. Écart de teinte médian :
**72,7°** — la différence est bien réelle et mesurable.

| id | nom | dominante Normal | dominante Kroma |
|---|---|---|---|
| 7406 | Flambourou | `#D2924D` | `#5C5A56` |
| 7500 | Brasaki | orange | cyan |

**Et pourtant on ne peut rien en faire côté serveur.** Le client n'applique les couleurs indexées
qu'aux parties dont la classe hérite de `ColoredSprite` — c'est `TiphonSprite.colorsChanged` qui
boucle sur `_customColoredParts`, alimenté par le seul `ColoredSprite.init()`. **Un bones sans
partie de ce type ignore totalement les couleurs reçues : sans erreur, sans journal, sans rien à
l'écran.**

Le bones 7625 du Flambourou, extrait des d2p et décompilé : ses **30 parties sont toutes des
`EquipmentSprite`, zéro `ColoredSprite`**. Sur les 150 espèces, **144 n'ont aucune zone
colorable** ; les 6 exceptions réutilisent des bones de monstres officiels et n'exposent qu'un
indice sur une partie mineure — une main, pour l'une d'elles. Le bones d'aura non plus.

**L'instrument a été validé sur un contrôle POSITIF**, et c'est ce qui rend le verdict solide :
513 monstres officiels portent des `indexedColors` dans `Monsters.d2o` — deux d'entre eux
partagent le même bones avec des couleurs différentes, exactement le mécanisme cherché. Sur les
44 bones concernés, le détecteur en trouve **43 colorables** (le 44ᵉ n'a pas de `.swl`). Sensibilité
parfaite sur le cas positif : le « non colorable » sur les Altérés n'est pas un faux négatif.

**Rien n'a donc été posé.** `ApplyKromaLook` est **inchangé** : écrire `SetColors` aurait produit
un effet strictement invisible — l'effet inerte dans sa forme la plus pure, celle que ce projet
s'interdit. Un agent qui rend « je n'ai rien fait, et voici la preuve que c'était impossible » vaut
mieux qu'un agent qui livre du code décoratif.

**Un piège d'instrument corrigé en route** : le premier extracteur lisait les styles de
remplissage des `DefineShape` et rendait des palettes **identiques** pour deux espèces qui, à
l'œil, passent du jaune au rose. Cause : ces illustrations redéfinissent leurs styles en cours de
tracé (`StyleChangeRecord`). La table finale s'appuie sur les PNG rasterisés, qui pondèrent en plus
par la surface réellement visible.

**Conséquence probable, et elle est apaisante** : le sort Kroma invoque le **même monstre**, mêmes
os, mêmes looks, seuls les grades changent. Ankama n'a **pas** de monstre Kroma distinct. Il est
donc vraisemblable qu'**en combat, le vrai Osatopia ne distinguait pas non plus les Kromas** — ce
que Gueks a signalé serait alors le comportement d'origine.

**La seule voie qui produirait une vraie couleur est un patch du `DofusInvoker.swf`** — une
dizaine de lignes dans `TiphonSprite` appliquant un `ColorTransform` **multiplicatif** quand
`_customColoredParts` est vide et qu'une couleur est demandée.

#### ✅ Le patch client est FAIT et déployé (décision de Nykaro, 16 août)

**Côté client** — quatre patchs ajoutés à `client/patch-swf.py` sur `TiphonSprite` : l'index
porteur, la méthode de teinte, et **deux points d'appel**. Le second n'est pas un doublon : l'un
sert à la naissance de l'invocation (sans passer par `colorsChanged`), l'autre au `ChangeLook` de
resynchronisation qui suit l'invocation — le message qu'`ALT-036` documente comme perdu s'il part
trop tôt.

Le paramètre `resetIfAbsent` distingue les deux : **faux** à la construction (ne jamais écraser
une transformation posée par un autre système), **vrai** au changement de look (une couleur retirée
doit rendre au sprite son aspect d'origine).

**Contrôle de non-régression** : les **10 patchs préexistants sont tous `[ok]`** dans le SWF
produit, dont les quatre de plomberie sans lesquels la connexion ne se fait pas. Les deux copies
(dépôt et bundle) sont réalignées sur le même MD5, manifeste régénéré, deux sauvegardes nommées.

**Côté serveur** — `ApplyKromaTint`, à côté de l'aura, sur `Look` **et** `BaseLook`. La couleur
vient d'une table **générée**, jamais écrite à la main. **Compilé, pas encore basculé** : le robot
jouait.

**Deux corrections en route, et la première est un vrai jugement.** Le rapport brut entre les deux
illustrations change la teinte **et** la luminosité : huit espèces sortaient si sombres que ça se
serait lu comme un bug d'affichage — l'une à 31 % de sa luminosité. La teinte est donc ramenée à
**luminance constante** : seule la couleur bouge, et les 150 espèces sont à 1,00. Sur les
renversements extrêmes (orange → cyan), le canal qui déborde est écrêté puis le triplet
rééquilibré, plutôt que tout diviser.

La seconde : un contrôle de patch reposait sur **l'indentation**, que FFDec reformate à la
recompilation — il aurait pu valider un patch à moitié appliqué. Exactement le piège documenté
dans `CLAUDE.md`.

**Trois espèces resteront sans teinte visible** — Poupéluche, Puputois, Alligaveugle : leur
variante Kroma diffère par le **motif**, pas par la couleur. C'est aussi pour elles que l'aura et
les +15 % restent en place.

**Ce qui n'est PAS démontré** : le rendu. Le mécanisme est prouvé — méthode compilée, appelée aux
bons endroits, sortie propre et sans exception pour tous les autres sprites du jeu — mais aucune
analyse ne peut dire si la teinte **plaît**. C'est un décalage juste, appliqué aux couleurs du
sprite de combat, qui ne sont pas celles de l'illustration.

---

#### ✅✅ TRANCHÉ EN JEU, par un vrai joueur (16 août, ~21 h)

Nykaro a fait ce que le robot ne pouvait pas : composer son deck par le panneau du client, puis
invoquer. Le journal du World répond sans ambiguïté :

```
[OneAir/Altere] [Mdrmdr] ouvre Flambourou (certificat 28850 → sort 27300, kroma=True, ivs=…)
[OneAir/Altere] Flambourou invoqué — PA/PM hérités de [Mdrmdr] (7/3).
[OneAir/Altere] Flambourou — IV appliqués : For -8 % · Int +2 % · Cha -6 % · Agi +12 % · Vit +17 %
[OneAir/Altere] Flambourou en variante Kroma (GRADE 6) — aura appliquée.
```

**Le grade est 6, et le marquage s'applique.** C'est exactement la ligne qui ne s'écrit **jamais**
si `GradeId < 4`. Donc :

| Branche | Verdict |
|---|---|
| le grade est perdu (la branche grave) | ❌ **ÉLIMINÉE** — grade 6, l'aura est posée |
| l'apparence seule (la branche bénigne) | ✅ c'est celle-ci, et c'est celle que Gueks décrivait |

**La chaîne complète est saine** : certificat Kroma → sort 27300 → invocation au grade 6 → IV
appliqués → PA/PM hérités → aura et sur-taille posées. Rien ne se perd entre le panneau et le
terrain.

**Ce qu'il reste du bug de Gueks** : soit les doublons de possession (corrigés et purgés
aujourd'hui — et il a confirmé avoir utilisé **la commande d'admin**, celle qui les créait), soit
une attente d'une couleur différente que **Ankama n'a jamais faite** — il n'existe aucun sprite de
combat Chroma. Dans les deux cas, plus rien à corriger côté grade.

---

**Ne pas conclure avant d'avoir départagé les deux.** Le test : invoquer par
`.alteregivekroma`, puis comparer le grade réel du combattant et les dés de son sort de départ
(les grades 1-3 et 4-6 n'ont pas le même `startingSpellLevelId` — 67558 contre 74764).

#### Ce que la chasse a établi — quatre maillons blanchis, un cinquième coupable

Remontée du client jusqu'à la base, maillon par maillon :

| Maillon | Verdict |
|---|---|
| `Spells.d2o` du client — le sort Kroma invoque-t-il un grade 4-6 ? | ✅ **oui, les 150** : 27300 → grades 4, 5, 6. Les sorts normaux font 1, 2, 3. |
| `kroma-spells.json` — l'extraction a-t-elle gardé le grade ? | ✅ **oui**, 150 × grades 4/5/6, aucune perte |
| `monsters.json` — les monstres ont-ils bien six grades ? | ✅ **oui**, 150 sur 151 en ont six |
| `alteres_templates` — les liens `KromaSummonSpellId` sont-ils justes ? | ✅ **oui**, 150 liens distincts en 27300-27449, **aucun** confondu avec le sort normal |
| `characters_alteres_deck` — le deck distingue-t-il la variante ? | ✅ **oui**, il stocke le `SpellId`, et des entrées 27300/27301 y figurent |
| `characters_alteres` — la possession est-elle unique ? | ❌ **NON** |

#### 🔴 Douze possessions en double, dont des Kroma en double

```
SELECT COUNT(*), COUNT(DISTINCT CONCAT(CharacterId,'-',TemplateId,'-',IsKroma))
FROM characters_alteres;   →   67   /   55
```

**67 lignes pour 55 combinaisons distinctes.** Et le détail est pire que le total :

| Personnage | Altéré | Lignes |
|---|---|---|
| 1 | 7406 | `5:normal`, `17:Kroma`, **`19:Kroma`** |
| 3 | 7406 | `11:normal`, `12:Kroma`, **`14:Kroma`** |
| 13 | 7446 | **`39:normal`, `40:normal`, `41:normal`** |
| 13 | 7501 | trois normales |
| 15 | 7501 | trois normales |

Cela **viole la règle écrite dans la documentation du serveur** : *« Un seul exemplaire par
espèce […] Normale et Kroma sont deux exemplaires distincts »*. Au maximum deux lignes par
espèce ; il y en a trois.

**Pourquoi c'est très probablement le symptôme de Gueks.** La résolution d'une possession se fait
par `OneAirCharacterAltereRecord.Get(personnage, template, isKroma)` — qui filtre bien sur la
variante, mais avec un **`FirstOrDefault`**. Face à deux lignes Kroma identiques, il en prend une
**au hasard de l'ordre du dictionnaire** : ce ne sont pas les mêmes IV, ni la même XP, ni les mêmes
éveils. Un joueur peut donc voir sortir un autre exemplaire que le sien — et selon le chemin
emprunté, la ligne retenue peut ne pas porter la variante attendue.

**Et la garde qui aurait dû l'empêcher ne filtre pas la variante** : `Owns(personnage, template)`
ignore `IsKroma`. Elle sert de verrou « un seul exemplaire par espèce » ; telle quelle, elle
refuserait un Kroma à qui possède déjà la forme normale — l'inverse de la règle — **et les
doublons existent quand même**, donc quelque chose ne passe pas par elle.

#### ✅ Le chemin est trouvé, corrigé, et la correction est PROUVÉE en jeu

**`.alteregivekroma` était le jumeau ASYMÉTRIQUE de `.alteregive`.** Les deux commandes donnent un
Altéré ; une seule le faisait bien.

`.alteregive` (la normale) remet le **certificat** et **s'arrête là** — avec le commentaire qui
explique pourquoi : *« c'est lui qui inscrit l'altéré dans votre collection »*. Elle ne crée la
ligne qu'en **repli**, quand l'espèce n'a pas de certificat en base.

`.alteregivekroma` faisait **les deux** :

```csharp
var record = GrantAltere(client.Character, template, true);   // ← crée la ligne
bool scroll = GiveScroll(client.Character, template, kroma: true);  // ← ET remet le certificat
```

Deux exemplaires par exécution, et **un de plus à chaque rappel de la commande**. Ce qui explique
la signature relevée en base : les doublons Kroma sont exactement sur les personnages de test.

**Et la cause profonde est en dessous** : `GrantAltere` créait sa ligne **sans jamais vérifier
qu'elle existe déjà**. L'unicité n'était tenue que par les appelants — donc un appelant distrait
suffisait à la casser. Le chemin du certificat (`OneAirUseAltereCertificate`), lui, était
irréprochable : il refuse sur `HasSpell` et **adopte** une ligne existante au lieu d'en créer une
seconde.

**Deux correctifs, et le premier est celui qui compte :**

1. **`GrantAltere` est idempotente.** Elle rend la ligne existante si
   (personnage, espèce, variante) est déjà là. La garde est au **point de création**, plus
   seulement chez les appelants — *un appelant de plus est un doublon de plus*.
2. **`.alteregivekroma` est alignée sur sa jumelle** : certificat d'abord, sortie immédiate, ligne
   seulement en repli.

**La preuve, en jeu** : la commande fautive rejouée **quatre fois** de suite sur le personnage
d'essai.

| | avant le correctif | après |
|---|---|---|
| lignes créées par 4 exécutions | 4 | **0** |
| possessions du personnage 27 | — | **1 seule** (id 71) |
| total base / combinaisons distinctes | 67 / 55 | **67 / 55, inchangé** |

Aucune ligne nouvelle, et le serveur démarre sans une exception.

#### ✅ Les douze doublons sont supprimés (accord de Nykaro, 16 août)

Tri appliqué : **XP décroissante, puis éveils, puis IV tirés, puis identifiant** — la ligne la plus
avancée gagne, jamais la première venue. Un plan complet a été affiché et relu **avant** toute
suppression, et la suppression s'est faite par **liste explicite d'identifiants**
(19, 6, 28, 8, 2, 14, 40, 41, 37, 38, 46, 47), pas par une sous-requête qui aurait pu déborder.

En pratique le tri n'a presque jamais eu à trancher : **toutes les lignes concernées portaient 0
XP, 0 éveil et 0 IV**, sauf le personnage 15 sur l'espèce 7501, où deux des trois lignes avaient
des IV tirés — arbitrage inévitable, et sans conséquence puisqu'aucune n'était entraînée.

```
avant : 67 lignes / 55 combinaisons
après : 55 lignes / 55 combinaisons
```

**La vérification qui compte n'est pas le `COUNT` juste après la suppression.** Le World tient ses
enregistrements en mémoire et **réécrit la base depuis elle** : des lignes effacées en SQL peuvent
réapparaître à la sauvegarde suivante. La séquence a donc été : sauvegarde → suppression →
**rechargement du World** → nouvelle sauvegarde → recompte. **55 / 55**, et zéro exception au
démarrage. C'est cette seconde sauvegarde qui prouve que la mémoire ne les portait plus.

**Une trace perdue, assumée** : les triplets de lignes **normales** (personnage 13 sur 7446 et
7501, personnage 15 sur 7501) n'ont pas été expliqués avant la purge. `.alteregive` s'arrête au
certificat, donc ils venaient de son repli — une espèce sans certificat en base — ou d'un chemin
plus ancien. Le détail est conservé dans cette fiche ; les lignes, elles, ne sont plus là pour
être auscultées.

**Ce qui n'est toujours pas expliqué** : les triplets de lignes **normales** (personnage 13 sur
7446 et 7501, personnage 15 sur 7501). `.alteregive` s'arrête au certificat, donc ils ne peuvent
venir que de son repli — une espèce sans certificat en base — ou d'un chemin plus ancien. À
regarder avant la déduplication, sinon on effacerait la trace.

**Et le symptôme de Gueks n'est pas encore reproduit.** Ce correctif tarit la source des doublons
et supprime le tirage au hasard entre jumelles ; il ne prouve pas que c'était *sa* cause. La
reproduction bute toujours sur le même mur : le deck ne se compose que par le panneau du client.

**Note de méthode** : la garde d'équipe (`ALT-020`) a refusé mon invocation d'essai — « cet Altéré
n'est pas dans votre équipe ». Elle fonctionne, mais elle rend le test du Kroma impossible sans
composer le deck, et **le deck ne se compose que par le panneau du client**, pas par une commande.
C'est le vrai obstacle à la reproduction.

---

### ALT-037 · **M5 ne mesure plus rien — parce qu'il mesure la mauvaise chose**
**Domaine** `outillage / mesure` · **Sévérité** `majeur` · **Source** tentative de preuve du 788 · **Statut** `diagnostic CONFIRMÉ en jeu — instrument à refonder`

> ## ✅ CONFIRMÉ PAR UN VRAI JOUEUR (16 août, ~21 h)
>
> Nykaro, dans le client graphique : ses Altérés attaquent, **les monstres perdent de la vie**.
> Le journal du World le corrobore — **7 pertes de vie annoncées** pendant son combat.
>
> **Le serveur n'a jamais été cassé.** Il n'y a pas de régression de la formule de dégâts, et mes
> ajouts du jour (lecteur `DAMAGE`, `OneAirPunishment`, lecteur du 1164) sont innocentés par
> l'observation, pas seulement par la relecture.
>
> Ce que je prenais pour une panne était **le mode de jeu** : le joueur ne frappe pas, ses Altérés
> frappent. Mon instrument mesurait les dégâts du personnage — une quantité qui, sur ce serveur,
> vaut zéro par conception.

> ## 🔑 LE RENVERSEMENT — sur Osatopia, LE JOUEUR NE FAIT PAS DE DÉGÂTS
>
> **C'est une question de Nykaro qui a tout fait basculer** : *« pourquoi tu me donnes le sort
> Ronce, je devrais pas avoir ce sort sur Osatopia ? »*
>
> Il avait raison, et la vérification va bien plus loin que son objection. Balayage des kits de
> classe d'Osatopia 2 (`OneAirBreedSpellData` croisé avec `Spells.d2o` du client, effets 96-100 =
> dégâts élémentaires directs) :
>
> ```
> 105 sorts de classe, 19 classes
> → UN SEUL fait des dégâts directs : « Tempête Quadramentale » (Huppermage)
> ```
>
> **Dix-huit classes sur dix-neuf n'ont aucun sort qui frappe.** Le kit de l'Iop en est
> l'illustration parfaite : Épéiste (passif sur les Altérés), Intimidation (pousse), Parade du
> Duelliste (buff sur un Altéré allié), Poutch (debuff), Cœur Ardent (buff sur les Altérés).
>
> **Ce n'est pas une panne, c'est le mode de jeu.** Osatopia est un jeu à la Pokémon : le joueur
> soutient, **les Altérés frappent**. Un dresseur n'attaque pas.
>
> ### Ce que ça invalide, et il faut le dire franchement
>
> Toute ma soirée de mesure reposait sur « faire lancer un sort au personnage et compter les
> dégâts ». **Sur ce serveur, ça ne peut structurellement rien donner.**
>
> - Les quatre sorts d'épreuve essayés étaient tous **empruntés** au Dofus classique ou étaient
>   des sous-sorts — donc étrangers au serveur.
> - Le témoin Sadida n'avait aucun sort à dégâts, **conformément à son kit**.
> - `Degats.cs` mesure avec **« Ronce » (13516)**, un sort du Dofus classique qu'**aucun joueur
>   d'Osatopia ne possède**. M5 mesure donc une mécanique qui n'a plus cours ici.
>
> « Aucun coup mesurable » n'était pas un symptôme : c'était la bonne réponse à une mauvaise
> question.
>
> ### Ce qu'il faut mesurer à la place
>
> **Les dégâts d'un ALTÉRÉ**, pas ceux du joueur. Et ça tombe juste pour le Châtiment : en
> Osatopia le 788 est posé **sur l'Altéré** (chaîne 26306 → 26307 → 26311, masque `C`), pas sur le
> Sacrieur. Le bon protocole était sous nos yeux depuis le début.
>
> ### Ce qui reste vraiment ouvert
>
> M5 était vert le **13 août** avec Ronce, donc Ronce frappait à ce moment-là. Savoir ce qui a
> changé depuis garde un intérêt — mais **c'est devenu secondaire** : même réparé, M5 mesurerait
> un sort que personne ne joue. L'instrument est à refonder autour des Altérés, pas à réparer.
>
> **La leçon, et elle vaut plus que le bug** : j'ai cherché pendant deux heures une régression du
> serveur, en écartant méthodiquement des pistes — témoin, sort, séquence, exceptions,
> contraintes, mes propres ajouts du jour. Toutes ces éliminations étaient justes. **Aucune ne
> pouvait trouver la réponse, parce que la question était fausse.** Il a fallu quelqu'un qui
> connaît le jeu pour demander « pourquoi ce sort ? ».

En cherchant à prouver l'effet 788, j'ai voulu réutiliser `Degats.cs` (mode `degats`, contrôle
**M5**) plutôt que de réinventer une mesure. Il était **vert le 13 août**. Il rend aujourd'hui :

```
  Force posee 0     -> Force totale 15     aucun coup porte
  Force posee 5000  -> Force totale 5015   aucun coup porte
  Force posee 10000 -> Force totale 10015  aucun coup porte
  M5 INDETERMINE - aucun coup mesurable
```

**Et sur les DEUX témoins** — le personnage neuf du banc `preuves` **comme** le `[Robotix]`
d'origine sur lequel M5 avait été validé. Ce n'est donc ni mon témoin, ni mon choix de sort, ni ma
séquence : c'est M5 lui-même qui ne mesure plus.

**Pourquoi ça compte plus qu'une panne d'outil.** M5 est l'instrument qui a **validé la formule de
dégâts**. Tant qu'il est muet, plus aucune mesure de dégâts n'est possible — donc ni le Châtiment
(788), ni le lecteur `DAMAGE` (283), ni le 1164, ni rien de ce qui se prouve par un nombre de
dégâts. **C'est le goulot de tout ce qui reste à prouver.**

#### Ce qui est déjà écarté

| Piste | Verdict |
|---|---|
| Mon témoin (personnage 27, Sadida neuf) | ❌ écartée — `[Robotix]` échoue pareil |
| Mon choix de sort d'épreuve | ❌ écartée — M5 utilise « Ronce » (13516), qu'il choisit lui-même |
| Ma séquence de sorts | ❌ écartée — le mode `degats` ne l'utilise pas |
| Une exception serveur | ❌ écartée — **zéro** exception, zéro avertissement sur 30 minutes de combats |
| Les contraintes de lancer rendues à Ronce le 14 août | ❌ écartée — relevées en base : 3 PA, portée 1-8, 3 lancers/tour, 2 par cible, **aucun temps de recharge, aucune contrainte de case, aucun critère d'état** |

#### Ce qui reste à examiner

1. **La cible visée par `Degats.cs`.** Toutes les lignes de dégâts observées portent
   `source -1` — des coups **reçus**. Pas une seule ne nous désigne comme source, sur quatre
   sorts différents et deux personnages. Vérifier où le contrôle envoie Ronce, et si un
   combattant s'y trouve encore au moment du lancer.
2. **La date de la régression.** M5 était vert le 13 août ; entre-temps sont passés l'import des
   contraintes de lancer (14 août), puis aujourd'hui le lecteur `DAMAGE` dans `Damage.cs`, le
   `OneAirPunishment`, et le lecteur du 1164 dans `InflictDamage`. **Le journal ne signale rien**,
   mais un effet silencieux ne se signale jamais — c'est exactement pour ça qu'on mesure.
3. **Le plus rentable d'abord** : rejouer M5 sur un serveur reconstruit **sans** les ajouts
   d'aujourd'hui (image précédente), pour trancher entre « régression du 14 » et « régression
   d'aujourd'hui ». Une bissection vaut mieux qu'une relecture de code.

#### Ce que la relecture a écarté, et pourquoi la bissection coince

**Les deux ajouts d'aujourd'hui au chemin des dégâts sont hors de cause :**

- Le lecteur `DAMAGE` dans `Damage.cs` est **purement additif** :
  `fixBonus = allDamageBonus + elementDamageBonus + oneAirSpellFixedDamage`, et le nouveau terme
  vaut **0** en l'absence de modificateur. Il ne peut pas annuler un dégât.
- La garde de nullité qu'on pourrait soupçonner n'existe pas : `Damage.cs` déréférence déjà
  `this.Handler.CastHandler.Cast.Weapon` **vingt lignes plus haut, dans du code d'origine**. Si
  `Handler` pouvait être nul ici, ça aurait cassé bien avant aujourd'hui.
- Mon lecteur du 1164 s'exécute **après** l'application des dégâts, dans `InflictDamage` : il ne
  peut pas les empêcher.

**Et la bissection n'a aucun raccourci disponible :**

| Voie | État |
|---|---|
| Git | ❌ le source de Giny **n'est pas suivi** (`serveur-alteria` est ignoré du dépôt) |
| Une image Docker antérieure | ❌ une seule image `giny/server:latest`, aucune image orpheline |
| Les sauvegardes | ⚠️ elles portent les **données**, pas le code |

Il faut donc **défaire les ajouts à la main puis reconstruire** — et un rebuild recrée `world`,
donc **déconnecte quiconque joue**. C'est précisément ce qu'il ne faut pas faire pendant que Nykaro
teste dans le vrai client.

#### 🔎 Le test qui tranchera tout, et il ne coûte rien

**Nykaro lance un sort d'attaque dans le vrai client et regarde si le monstre perd de la vie.**

- **Le monstre perd de la vie** → le serveur va bien, c'est le robot qui ne voit pas ses propres
  coups. Toute cette fiche se réduit à un défaut d'instrument.
- **Rien ne se passe** → c'est le serveur, la bissection devient prioritaire, et mes ajouts
  d'aujourd'hui sont les premiers suspects malgré la relecture ci-dessus.

Une observation humaine de dix secondes remplace une demi-heure de bissection. **On attend
celle-là avant de reconstruire quoi que ce soit.**

**À traiter avant toute autre preuve** : sans instrument de mesure de dégâts, six chantiers
attendent pour rien.

---

### ALT-039 · **Les conditions d'état de lancer d'Osatopia 2 — mesurées, outillées, PAS activées**
**Domaine** `Osatopia / import + combat` · **Sévérité** `majeur` · **Source** `ALT-032` · **Statut** `mesuré, mode ombre en place, non activé`

Le client grise un sort dont la condition d'état n'est pas remplie. Le serveur, lui, ne l'applique
pas pour Osatopia 2 : la règle tient à l'écran, pas au serveur.

#### 🔧 Deux corrections au constat de départ, dues à la mesure

**Le champ n'était PAS vide partout.** **33 899 niveaux hérités du dump 2.68 portent déjà un
critère, et le serveur les applique depuis toujours** (`Fighter.CanCastSpell` →
`STATE_FORBIDDEN`). Le trou est **strictement Osatopia 2**. Bonne nouvelle : la machinerie est
déjà éprouvée en production, il ne s'agit pas de l'inventer.

**La population réelle est de 2 815, pas 2 822** — mon chiffre comptait des niveaux du **client**.
Côté serveur, 4 691 lignes sont à `NULL`, dont 1 876 pour lesquelles le client ne donne rien non
plus. L'écart est petit, mais il dit lequel des deux comptes on lisait.

#### Le tableau de risque — un seul critère insatisfiable sur 2 815

| Forme | Provenance | Verdict | Niveaux |
|---|---|---|---:|
| `HS=` seul | altéré | satisfait par le sort de départ du grade | 1 275 |
| `HS!` seuls | invocation, altéré+kroma, classe | **vrai par défaut** | 1 068 |
| `HS=` seul | sous-sort | lancé en `Force` → jamais refusable | 396 |
| `HS=` + `HS!` | altéré | satisfait par le sort de départ | 75 |
| `HS=` + `HS!` | **classe** | 🔴 **INSATISFIABLE** | **1** |

**Formes : 100 % `HS=` / `HS!`** — aucun `|`, aucune parenthèse, aucun autre préfixe, aucune valeur
non entière. Ça écarte le risque d'exception en plein tour, `Criterion.Parse` levant sur un
opérateur inconnu.

**Le seul bloquant est `27644 « Laisse Spirituelle »`** — un sort de **classe**, face joueur. Il
exige l'état 5012 « Laisse Spirituelle : Altéré mort », posé par le seul sort **27662 grade 6**,
**absent de tous nos JSON** : la fermeture transitive ne l'atteint pas. Aujourd'hui ce sort part ;
avec l'import il ne partirait **plus jamais**. C'est exactement le désastre qu'`ALT-032` redoutait
en écartant ce champ.

**Deux mesures indépendantes concordent** : les `SpellLevels.d2o` du client, puis les **blobs
protobuf de `spell_levels.Effects` décodés en base**. 1 350/1 350 satisfaits côté altérés,
151/151 monstres recevant leur état, 905/905 sorts de départ présents.

#### ❌ Rien n'a été importé — et c'est la bonne décision

Le code est écrit et compile, **interrupteur sur `Off`** : la colonne reste `NULL`, le
comportement est identique à aujourd'hui.

**La raison** : la sûreté des 1 350 niveaux d'altéré repose sur le fait que `CastInitialSpells`
pose bien l'état **en combat réel**. C'est établi **sur la donnée** — jamais **par l'observation**.
Or la documentation du serveur porte un avertissement : un état posé à la main avait rendu les
altérés **muets**. Importer sans cette observation, c'est risquer de rendre passifs 1 350 niveaux
de sorts d'Altérés.

D'où un **mode ombre** — `ONEAIR_CRITERES_ETAT=off|shadow|on`, `off` par défaut : le critère est
évalué, le refus est **journalisé sans être appliqué** (`unhandled_log`, catégorie
`critere_etat`). Ça transforme une question de données en **mesure de jeu**, sans risque.

Deux garde-fous que je retiens :

- **Les critères vanilla ne sont jamais désarmés** : seuls les niveaux posés par notre import
  passent par le régime. Sans ça, les 33 899 critères du dump 2.68 auraient été désactivés — un
  sort lançable sous Pesanteur, sans que rien ne le signale. Défaut introduit **et corrigé** en
  cours de route.
- Le compteur « aurait refusé » est **distinct** de « évalué » : *« refusé » et « jamais évalué »
  ne rendent pas le même zéro.* La leçon des plafonds d'invocation, appliquée d'elle-même.

#### Deux fois où l'instrument avait tort — et c'est la partie la plus instructive

1. Il comptait **1 465 niveaux bloqués** parce qu'il évaluait un critère **négatif** contre
   l'univers entier des états. Un `HS!` est **vrai par défaut**.
2. Il comptait **63 niveaux bloqués sur le mob spectral** (197 poses sur la carte). Faux : le
   filtre cherchait un `C` dans le masque de cible, alors que la chaîne de sorts pose ses états
   avec le masque **`A,a`** — et `Effect.GetTargets()` traite `A,a` en rendant une liste vide,
   c'est-à-dire **toutes les cibles, lanceur compris**.

#### Ce qui reste ouvert, et un point de documentation à corriger

- **Que l'état soit posé en combat réel** : toute la sûreté en dépend, et ça n'a jamais été
  observé. C'est ce que le mode ombre tranchera.
- **Le sort 27662**, qui pose l'état 5012 : absent de nos imports, et on ne sait pas par quelle
  racine l'atteindre.
- ⚠️ **`IsSilent` n'est lu NULLE PART côté serveur** — une seule occurrence dans tout le code, sa
  déclaration. La documentation attribue à ce drapeau le fait qu'un état posé à la main rendait les
  altérés muets : **le refus était donc client**. Pourquoi doubler la pose changeait quelque chose
  reste inexpliqué.

**Le protocole, quand la voie sera libre** : `shadow`, une campagne robot, puis `/admin#unhandled`
filtré. Zéro « aurait refusé » → on passe en `On`. Des refus sur des sorts d'altéré → l'état n'est
pas posé à l'invocation, on n'importe pas. Des refus sur « Porteur » ou « Pesanteur » → ce sont de
vraies règles de jeu qui commencent à s'appliquer, pas des pannes.

---


## Fermés (38)

### ALT-001 · Enregistrer son point de réapparition depuis le havre-sac fait planter le serveur
**Domaine** `HavenBag` · **Sévérité** `plantage` · **Source** `unhandled_log` 2026-08-10 · **Statut** `CORRIGÉ ET PROUVÉ EN JEU (13 août)`

`ZaapRespawnSaveRequestMessage` lève une `InvalidCastException` :

```
Unable to cast object of type 'Giny.World.Managers.HavenBag.OneAirHavenBagZaapDialog'
to type 'Giny.World.Managers.Dialogs.ZaapDialog'
```

**Cause, vérifiée dans le code actuel** — trois éléments qui se combinent :

| Fichier | Ligne | Ce qu'on y lit |
|---|---:|---|
| `Managers/HavenBag/OneAirHavenBagPatch.cs` | 1711 | `class OneAirHavenBagZaapDialog : TeleporterDialog` — **pas** un `ZaapDialog` |
| `Managers/Entities/Characters/Character.cs` | 968 | `return (T)Dialog;` — **cast dur**, sans `as` |
| `Handlers/Roleplay/Maps/TeleporterHandler.cs` | 30 | `client.Character.GetDialog<ZaapDialog>()` |

Le joueur ouvre le sélecteur de zaap de son havre-sac, demande à y fixer son point de
réapparition : le cast échoue et le message n'est jamais traité.

**Le garde-fou juste en dessous ne sert à rien.** La ligne 32 teste `dialog == null` — mais le
cast de la ligne 30 a déjà levé. Une protection écrite après le point de défaillance.

---

### ALT-002 · L'invocation d'un monstre plantait en combat
**Domaine** `Fights` · **Sévérité** `plantage` · **Source** `unhandled_log` 2026-08-03 et 08-09 · **Statut** `déjà corrigé par Gueks`

`GameActionFightCastRequestMessage` levait une `NullReferenceException` :

```
at FighterStats.ApplyBonusCharacteristics(MonsterBonusCharacteristics bonus, Fighter summoner)
   FighterStats.cs:line 244
at SummonedMonster.CreateStats()  →  Fighter.Initialize()  →  FightTeam.AddFighter()
   →  Fight.AddSummons()
```

Cinq occurrences, dont deux le 9 août.

**Déjà corrigé.** Sa source actuelle porte un garde-fou à cet endroit précis, avec son
explication : un grade sans `BonusCharacteristics` — un monstre hors périmètre de son import
Osatopia 2 — faisait lever l'exception en plein `AddSummons`. Le sort partait avec son
animation, **l'invocation n'apparaissait jamais**, et rien n'était journalisé côté combat.

Plus aucune occurrence après le 9 août.

> **C'est la première fiche à avoir failli être fausse.** Le journal la présentait comme le bug
> le plus grave du serveur — cinq plantages sur le lancer de sort, c'est-à-dire sur le cœur du
> jeu. Elle était déjà réglée. D'où la règle en tête de ce fichier : **relire le code actuel
> avant d'ouvrir une fiche.**

---

### ALT-003 · Les messages du protocole sans gestionnaire
**Domaine** `Protocol` · **Sévérité** `mineur` · **Source** `unhandled_log` · **Statut** `fermée`

⚠️ **Cette fiche accusait quatre messages ; trois avaient déjà leur gestionnaire.** Le journal
raconte onze jours pendant lesquels Gueks a corrigé des choses — le relire comme un état présent
mène droit à des fiches fantômes. Confrontation au code du 13 août :

| Message | Occurrences | État réel |
|---|---:|---|
| `FollowQuestObjectiveRequestMessage` | 12 | ✅ gestionnaire présent |
| `FinishMoveListRequestMessage` | 12 | ✅ présent |
| `PlayerStatusUpdateRequestMessage` | 8 | ✅ présent |
| `ActivitySuggestionsRequestMessage` | 7 | ✅ présent |
| `HaapiBufferListRequestMessage` | 1 | ✅ présent |
| **`ExchangeSellMessage`** | **11** | ❌ **manquait vraiment** → corrigé, voir `ALT-023` |
| `GuidedModeReturnRequestMessage` | 2 | ❌ manquant, sans conséquence |

**Le seul qui comptait était absent de la liste d'origine.** Vendre à un PNJ ne faisait rien —
onze occurrences, le message ignoré le plus fréquent du serveur — et la fiche s'était concentrée
sur les quatre premiers du tri sans aller jusqu'à lui.

**Ce qui reste, et la fiche se ferme dessus** : `GuidedModeReturnRequestMessage`, le retour du
mode guidé d'Ankama. Le mode guidé n'existe pas sur ce serveur (un seul fichier le mentionne) :
lui répondre quelque chose supposerait de décider ce que ce mode fait ici. **On le laisse
volontairement** — deux occurrences, aucune conséquence, et l'implémenter serait du game design.

---

### ALT-004 · Onze PNJ ne répondent pas
**Domaine** `Npcs` · **Sévérité** ~~majeur~~ · **Source** `unhandled_log` · **Statut** `fermé — plus d'actualité`

Onze entrées `npc_action` (TALK, EXCHANGE, BUY2) avec des identifiants **négatifs** — des PNJ
posés par son code, non par les données d'Ankama.

**Confrontation au serveur du 13 août : le problème n'existe plus.**

Sur les huit poses citées, **six n'existent même plus** (poses supprimées ou renumérotées depuis).
Les deux survivantes portent désormais exactement l'action qui leur manquait :

| Pose | PNJ | Actions aujourd'hui |
|---|---|---|
| 295 | Nhinfirmier Joël (recyclage) | `EXCHANGE`, `TALK` |
| 309 | Sophrie Louth (journalière) | `BUY2`, `TALK` |

**Vérifié en jeu** : au Centre des Altérés, Joëlle ouvre bien son dialogue (message 51138).

> Troisième fiche de ce registre à se dissoudre en confrontant le journal au code actuel, après
> `ALT-002` et `ALT-003`. Le journal couvre onze jours pendant lesquels Gueks corrigeait — il
> **raconte**, il ne constate pas.

---

### ALT-005 · ~~Trois objets utilisés sans effet~~ — **les trois marchent aujourd'hui**
**Domaine** `Items` · **Sévérité** `mineur` · **Source** `unhandled_log` · **Statut** `fermée — plus d'actualité`

Les trois ont été utilisés en jeu le 13 août au soir. Les trois produisent leur effet et sont
consommés :

| Objet | Ce que le serveur fait, vérifié en jeu |
|---|---|
| 26989 « Sac de Croquettes mystérieuses » | pose l'altération, consomme l'objet, et le dit : « La croquette embaume vos affaires : +10 % de chances de capture. » |
| 29285 « Diplôme de Dégénéré » | accorde le titre (`TitleGainedMessage`) et consomme |
| 26848 « Grapince » | apprend son sort d'invocation et consomme |

**Encore une fiche que le journal faisait vivre plus longtemps que le défaut.** Ces entrées
datent d'avant les correctifs de Gueks et les nôtres. Relire le code — ou mieux, essayer en jeu —
avant d'ouvrir une fiche.

⚠️ Une remarque tout de même sur la « Grapince » : elle apprend un sort du roster **dormant**
(Osatopia 1). Elle fonctionne, mais elle donne accès à du contenu mis à l'écart. À trancher le
jour où l'on décidera du sort d'Osatopia 1 — ce n'est pas un bug.

---

### ALT-007 · Trois nettoyages supprimaient des PNJ légitimes au démarrage
**Domaine** `Npcs` · **Sévérité** `majeur` · **Source** import depuis le 2.68 · **Statut** `corrigé, vérifié après deux redémarrages`

Porté depuis `DOF-083` du serveur 2.68, où le même défaut effaçait 308 PNJ à chaque lancement —
découvert parce qu'un joueur avait remarqué qu'il manquait des banquiers à Astrub.

**Le défaut.** Trois nettoyages de `OneAirDungeons.cs` raisonnaient sur le **template** ou sur
l'**absence d'action**, jamais sur la pose elle-même :

| Nettoyage | Ce qu'il visait | Ce qu'il emportait |
|---|---|---|
| `CleanupStrayNpcs` — legacy et maîtres | `TemplateId IN (…)` | le template 2471 est posé **303 fois** dans le monde |
| `CleanupStrayNpcs` — Gardien | `TemplateId = 78` | toutes ses poses, légitimes comprises |
| `EnsureDungeonGardiens` | PNJ **sans action** | une pose officielle sans réplique importée n'a pas d'action non plus |

**Le correctif.** Une autorité unique, `PosesOfficielles()` : l'ensemble des couples
*(template, carte)* que les sous-zones d'Ankama déclarent. Si Ankama pose ce PNJ à cet endroit,
aucun nettoyage n'y touche. Le résultat est mis en cache — ces données ne bougent pas.

**Mesuré** : sans le correctif, 311 des 3 332 PNJ importés étaient effacés au redémarrage
suivant. Avec, plus aucun.

⚠️ **La première correction était incomplète.** Elle couvrait deux nettoyages sur trois ; le
troisième a mangé 186 PNJ au premier redémarrage après l'import. Ce n'est pas la relecture du
code qui l'a montré, c'est le redémarrage. **Un correctif sur un nettoyage au démarrage ne se
prouve qu'en redémarrant.**

**Et 173 suppressions restantes ne sont pas un bug.** Ce sont nos propres effigies de donjon,
posées par le serveur 2.68, que son code retire une fois pour poser les siennes. Le deuxième
redémarrage affiche `0 retirée(s)` : le système converge.

---

### ALT-008 · 183 déserialiseurs du protocole remplissaient un tableau jamais alloué
**Domaine** `Protocol` · **Sévérité** `majeur` · **Source** robot · **Statut** `corrigé, vérifié en jeu`

Sept messages arrivaient illisibles au robot (`NullReferenceException` à la désérialisation) :
`ServerSessionConstants`, `SpellList`, `CharacterStatsList`, `ShortcutBarContent`, trois de
métiers — dont les caractéristiques et les sorts, indispensables à toute campagne de test.

**Cause.** Le générateur de son protocole produit des `Deserialize` qui remplissent un tableau
sans jamais l'allouer :

```csharp
uint _xLen = (uint)reader.ReadUShort();
for (...) { ... champ[_i] = _item; }     // champ est resté null
```

**183 méthodes** étaient touchées — 154 messages et 29 types imbriqués. **Son serveur ne le voit
jamais** : ces messages, il les *sérialise*, il ne les lit pas. Le défaut est dormant chez lui et
ne se révèle qu'à un client.

**Correctif** par script (`scratch/corriger-tableaux.py`), qui insère l'allocation avant chaque
boucle. Sauvegarde préalable dans `serveur-alteria/Giny.Protocol-avant-correctif.tar.gz`.
Vérifié : zéro cas restant, et le robot lit tout.

⚠️ Deux pièges de méthode payés en route : une fausse piste (identifiants de protocole en
double — vérifié, il n'y en a aucun), et un détecteur trop étroit (`override` seulement, alors
que les types imbriqués déclarent `virtual`) qui a laissé passer 29 fichiers au premier tour.

---

### ALT-009 · Les PNJ importés étaient visibles mais muets
**Domaine** `Npcs` · **Sévérité** `majeur` · **Source** robot, carte 88083210 · **Statut** `corrigé, vérifié en jeu`

Suite de `ALT-007` : l'import des 3 332 poses ne suffisait pas — le robot voyait 8 PNJ sur la
carte de test, mais aucun ne répondait. On avait importé les *poses*, pas les *dialogues* :
390 `npc_actions` chez lui contre 3 316 chez nous.

**Import.** Les actions référencent la pose par son `Id`, et nos poses ont reçu de nouveaux
identifiants — la correspondance s'est faite par la clé naturelle *(template, carte, cellule)*,
vérifiée **sans aucun doublon des deux côtés** avant toute écriture. Le dump 2.68 a été rechargé
dans une base temporaire et la jointure faite en SQL, plutôt qu'un découpage à la regex qui se
serait trompé en silence sur les champs contenant virgules et apostrophes.

| | Avant | Après |
|---|---:|---:|
| `npc_actions` | 390 | **3 453** |
| dont rattachées | — | 3 146 sur 3 316 (les ~170 restantes visent les effigies retirées) |

**Prouvé en jeu sur deux cartes** : le PNJ 2261 (88083210) répond message 16911, le PNJ 3757
(179308545) répond message 26909 — là même où ils restaient muets avant.

Note : une seule réplique (`npc_replies`) a été ajoutée sur nos 358 — la quasi-totalité visait
des poses non retrouvées ou existait déjà. À réexaminer si un dialogue à choix se révèle
incomplet en jeu.

---

### ALT-010 · Deux consommables spéciaux sans handler — **les deux sont branchés**
**Domaine** `Items` · **Sévérité** `mineur` · **Source** campagne robot M12 · **Statut** `corrigé, prouvé en jeu`

**Correctif du 13 août au soir.** Les deux répondaient « No method found to handle item usage » —
un trou parfaitement muet côté joueur. Les deux ont maintenant un gestionnaire, et aucune règle
n'a été inventée : dans les deux cas la donnée dit d'elle-même quoi faire.

**La potion d'attitude apprend une émote.** L'effet 2823 n'a pas de nom dans l'énumération de
Giny, mais cinq potions examinées donnent cinq valeurs, et chaque émote correspondante porte
**exactement le nom de la potion** — 199 « Attitude Dragombre », 152 « Enragé »,
137 « Élémentaire », 92 « Écrire », 103 « Offrir un gâteau ». Il n'y a pas d'autre lecture
possible de ce chiffre. Le mécanisme existait déjà et refuse de lui-même une émote inconnue ou
déjà apprise — l'objet n'est alors pas consommé.
**Prouvé en jeu** : `EmoteAddMessage` reçu, objet consommé.

**Le parchemin de métier n'a rien à apprendre — et c'est le modèle du serveur.** À la création,
un personnage reçoit **les vingt-deux métiers d'un coup**, à zéro d'expérience. Un parchemin de
métier ne peut donc rien enseigner.
⚠️ **On ne lui a pas inventé un autre rôle.** Sa valeur vaut 100 sur les cinq parchemins
examinés, quel que soit le métier : c'est une constante d'Ankama, pas une quantité
d'expérience. En faire un gain d'XP aurait été inventer une règle de jeu.
Le gestionnaire répond donc clairement et ne consomme rien — exactement ce que le serveur fait
déjà pour un familier déjà apprivoisé.
**Prouvé en jeu** : « Vous connaissez déjà ce métier — sur ce serveur, ils sont tous acquis dès
la création. », objet intact.

**Il reste un troisième objet muet, et lui n'est pas branchable** : « Ordre d'exécution »
(10085), qui porte l'effet « chercher » des chasses au trésor. C'est un système entier qui
n'existe pas sur ce serveur ; lui répondre quelque chose demanderait de l'inventer.

---

#### Le constat d'origine, gardé pour mémoire

La campagne notait M12 « échec ». Le test des quatre consommables un par un tranche : **deux
marchent, deux manquent.**

| GId | Objet | Réponse du serveur |
|---|---|---|
| 8425 | Bourse de 10000 Kamas | crédite les kamas, l'objet disparaît — ✅ |
| 26824 | Carafon | « Vous connaissez déjà Carafon » — ✅ correct, déjà appris |
| 695 | Parchemin de Bûcheron | `No method found to handle item usage` |
| 20723 | Potion d'attitude | idem |

**Ce n'est pas une régression.** Vérifié : notre serveur 2.68 ne gérait pas non plus ces deux
GId — ils ne sont dans aucun `OneAirItemUses`, ni le sien ni le nôtre. Ce sont des consommables à
effet spécial (XP de métier, apprentissage d'émote) que Giny vanilla ne sait pas exécuter. Le
serveur ne plante pas : il répond proprement « No method found ».

À implémenter si Osatopia en a besoin. Sinon, à laisser tel quel — c'est un manque, pas un défaut.

---

### M27 — faux échec : c'est le test qui suppose un haut niveau, pas le serveur
**Domaine** `Vérification` · **Statut** `test à corriger, serveur correct`

La campagne notait M27 « échec ». En réalité **le serveur applique correctement les critères** :
l'objet 12332 (niveau requis) est bien refusé avec `msgId=34`. L'échec vient du second volet, qui
attend qu'un objet soit *accepté* — mais le personnage `[Robotix]` est de bas niveau et ne
satisfait aucun des deux critères.

Le test doit d'abord monter le personnage, ou choisir un objet sans condition de niveau.
**Aucun bug serveur.** Noté pour ne pas reperdre du temps à requalifier au prochain passage.

---


### ALT-014 · ~~Le gardien ne propose pas « Reprendre »~~ — **ANNULÉE : le serveur avait raison**
**Domaine** `Donjons` · **Sévérité** ~~majeur~~ **aucune** · **Source** campagne robot M20 · **Statut** `fermée — défaut de test`

**Cette fiche accusait le serveur à tort.** Je l'ai ouverte sur une mesure fausse ; la
fonctionnalité marchait déjà. Elle reste ici parce que la façon de se tromper est instructive.

Le contrôle M20 exigeait **« au moins deux options »** dans le dialogue du gardien, et concluait
« aucune Reprendre » dès qu'il n'en voyait qu'une. Or entre l'entrée et le retour, le personnage
a **dépensé sa clef** : « Donner la clef et entrer » porte le critère `PO=<clef>` et la consomme.
Sa disparition est le comportement correct d'Ankama — et **l'unique option restante ÉTAIT
« Reprendre »**.

Le test comptait au lieu de regarder.

**Ce qui l'a démasqué : deux mesures contradictoires du même gardien, dans la même campagne.**

```
M18 :  le gardien propose 2 option(s) : 10529, 10532     ← la reprise est là dès l'entrée
M20 :  le gardien ne propose que 1 option(s)             ← « donc pas de reprise »
```

Et le serveur journalisait sa décision à chaque dialogue, sans ambiguïté :

```
[OneAir] GetExtras char=20 dungeon=1 ADD replyId=10532 (saved=121374209)
```

**Correctif** — le garde-fou devient « aucune option du tout », et la preuve reste ce qu'elle
aurait toujours dû être : **la carte d'arrivée**. Résultat après correction :

```
le gardien propose 1 option(s) : 10532
[OK] M20  Reprise de donjon — ramené en salle 121374209, celle qui avait été quittée
```

Au passage, une hypothèse intermédiaire s'est aussi révélée fausse : j'avais d'abord soupçonné
le tampon de messages (`AttendreAsync` rend le plus ancien) et ajouté une purge. L'échec a
persisté — la purge était inutile, elle est restée parce qu'elle est correcte, mais **elle
n'expliquait rien**. Corriger le premier suspect plausible n'est pas diagnostiquer.

> **Les deux leçons.**
>
> 1. **Compter n'est pas observer.** Un contrôle qui exige « N options » se casse au premier
>    changement d'état légitime du personnage. Ce qui se vérifie, c'est l'EFFET — ici, la salle
>    où l'on atterrit.
> 2. **Une contradiction interne au rapport vaut alerte.** M18 et M20 décrivaient le même
>    gardien de deux façons incompatibles, dans le même fichier de sortie. C'était visible sans
>    lire une ligne de serveur.

---

### ALT-016 · Posséder un Altéré décernait le succès de CAPTURE — et ses Tempotons
**Domaine** `Osatopia / Mobédex` · **Sévérité** `majeur` · **Source** robot, mode `osatopia` C2e · **Statut** `corrigé, prouvé en jeu`

**Le premier vrai défaut du serveur trouvé dans la couche Osatopia**, et il touche à l'économie.

`EnsureBackfill`, exécuté **à chaque connexion** (`Character.cs:1308`), parcourt les Altérés
possédés et appelle deux choses :

```csharp
foreach (var owned in OneAirCharacterAltereRecord.GetAll(character.Id).ToArray())
{
    OnAltereOwned(character, template, owned.IsKroma, silent: true);        // ✔ légitime
    OnCapturedInFight(character, template, owned.IsKroma, silent: true);    // ✘ le défaut
}
```

La première ligne est juste : la **découverte** au Mobédex tient à la possession. La seconde
décerne « **Chasseur de X** » (7300-7449), dont le libellé officiel dit « Obtenir l'objet X à la
**fin d'un combat** » — donc une capture, jamais une remise.

Résultat : l'Altéré **reçu** au parcours de départ, une éclosion de couveuse, une mégaltération,
un jackpot de roulette ou un échange décrochaient tous le succès de capture à la connexion
suivante.

**Le module se contredisait lui-même.** Deux lignes au-dessus de l'appel légitime, dans
`OneAirAltereManager` :

> « Chasseur de X » reste ici : le succès exige une capture en fin de combat — c'est précisément
> ce chemin-ci, **jamais l'échange**.

**Ce n'était pas cosmétique.** Chaque « Chasseur » paie **2 Tempotons** :

```
succès 7304  →  RewardIds 11154  →  ItemsReward 20763 × 2
```

Les Tempotons font avancer la **frise**, qui débloque la Potion de Troud'ver et les cinq Altérés
« ??? ». Sur 150 espèces obtenables sans capture, c'est jusqu'à **300 Tempotons** non gagnés.

**Correctif** — l'appel est retiré du rattrapage. On ne peut pas faire mieux : **rien en base ne
dit COMMENT un Altéré a été obtenu** (`characters_alteres` n'a pas de colonne de provenance).
Ne rien décerner est la seule option honnête ; un joueur qui capture à nouveau récupère le succès
par le chemin normal. Inventer une heuristique de provenance aurait été une règle inventée.

**Preuve en jeu, par deux témoins** — le personnage déjà passé par le parcours ne pouvait rien
prouver (un succès fini le reste), d'où un personnage **neuf** :

| | `Robotix` — avant | `Temoindeux` — après |
|---|---|---|
| Catégorie 150 (visibles) | **1 fini : `7304`** | **0 fini** |
| Succès caché 7004 | fini ✔ | fini ✔ |
| Altéré obtenu | reçu au départ | reçu au départ |

La découverte reste, le « Chasseur » indu disparaît.

**L'AUTRE MOITIÉ, vérifiée le même jour (`C3d`).** Retirer un faux vert sans vérifier le vrai,
c'est troquer un bug contre un autre : le correctif aurait pu rendre le succès **inatteignable**.
Après une capture réelle en combat — spectre posé, « Un altéré se révèle : Zébuffle », certificat
au butin — les succès de chasse **sont bien finis** (`[7308, 7311]`). Le chemin légitime est
intact.

> **Comment il a été trouvé.** Le contrôle `C2d` ne faisait que compter les succès finis de la
> catégorie visible. La ligne « 1 fini » n'avait rien d'alarmant — jusqu'à ce qu'on demande
> **lequel**. Un compteur ne dit jamais qu'il compte la mauvaise chose : afficher les
> identifiants a suffi, et `C2e` a été écrit pour que la question se pose toute seule à l'avenir.

**Déploiement : NE PAS déployer seul.** C'est du correctif de règle de jeu — il retire une source
de Tempotons aux joueurs de Gueks. Il doit être décidé avec lui, pas glissé dans un lot.

---

### ALT-019 · `.alteregive` donne un Altéré inutilisable — **corrigé et prouvé en jeu**
**Domaine** `Osatopia / outils admin` · **Sévérité** `mineur` · **Source** mise en place de C5 · **Statut** `corrigé, prouvé en jeu`

**Correctif du 13 août au soir.** La commande ne donne plus que le **certificat** ; c'est son
ouverture qui inscrit l'Altéré et apprend l'invocation — exactement le chemin du joueur, puisqu'une
capture ne crée pas la ligne non plus, elle ne remet que le parchemin.

L'ordre était le problème, et la commande se contredisait elle-même : son propre commentaire
disait vouloir éviter « un altéré inutilisable », mais le certificat était posé **après** la ligne
de possession qui l'annule (l'ouverture refuse une espèce déjà possédée, sans consommer).

Repli conservé : si l'espèce n'a pas de certificat en base, l'ancien comportement s'applique
plutôt que de ne rien donner.

**Prouvé en jeu, chaîne complète :**

```
.alteregive 7501
  → « Certificat de Céléki remis. Ouvrez-le pour apprendre son invocation… »
ouverture du certificat 28795
  → sort 26588 appris · « Céléki rejoint votre équipe ! »
    For -7 % · Int +13 % · Cha -1 % · Agi -3 % · Vit -14 %
```

Les valeurs individuelles sont tirées au passage : l'Altéré obtenu par la commande est désormais
identique à un Altéré capturé.

---

#### Le constat d'origine, gardé pour mémoire
**Domaine** `Osatopia / outils admin`

Constaté en jeu : le témoin affiche **11 Altérés** dans `.alteres`, mais la liste des invocations
n'en contient que **4**. Les sept accordés par `.alteregive` ne sont pas jouables.

La commande fait deux choses :

```csharp
var record = OneAirAltereManager.Instance.GrantAltere(character, template, false); // crée la LIGNE
bool scroll = OneAirAltereManager.Instance.GiveScroll(character, template);        // pose le CERTIFICAT
```

Or c'est l'**ouverture** du certificat qui apprend le sort d'invocation — et
`OneAirUseAltereCertificate` refuse d'ouvrir quand l'espèce est déjà possédée (`HasSpell`,
« un seul exemplaire par espèce », refus **sans consommer**). La ligne venant d'être créée par
`GrantAltere`, le certificat est inutilisable.

Résultat : un Altéré dans la collection, un certificat mort dans le sac, aucun sort. C'est
exactement l'état que le commentaire de la commande dit vouloir éviter :

> « `GrantAltere` ne fait qu'inscrire l'altéré dans la collection : le sort d'invocation vient du
> certificat. **Sans lui la commande donnait un altéré inutilisable.** »

L'ajout de `GiveScroll` n'a pas suffi, parce qu'il arrive **après** la ligne qui le neutralise.

**Portée : outil d'administration seulement.** Aucun chemin joueur ne passe par là — la capture
ne crée pas la ligne, justement (`RollCaptures` ne remet que le certificat). Rien à déployer en
urgence.

**Piste, non appliquée** : n'appeler que `GiveScroll`, et laisser l'ouverture faire son travail —
ce serait aussi plus fidèle au chemin réel. À trancher avec Gueks, c'est sa commande.

**Contournement en attendant**, utilisé par le contrôle C5 : apprendre directement le sort
(`.spell <SummonSpellId>`).

---

### ALT-020 · L'équipe de six Altérés ne sert à rien : `IsInDeck` n'a aucun appelant — **corrigé et prouvé en jeu**
**Domaine** `Osatopia / équipe` · **Sévérité** `majeur` · **Source** relecture pendant C5 · **Statut** `corrigé, prouvé en jeu` — **deux plafonds sur trois prouvés le 16 août**

> ## ✅ LES PLAFONDS D'INVOCATION — 16 août, deux prouvés, un non éprouvé
>
> | Règle | Verdict | Chiffres |
> |---|:---:|---|
> | **doublon** — un Altéré déjà vivant ne se réinvoque pas | ✅ **prouvé** | 2 lancers · **1 sortie** · 1 refus « doublon » |
> | **plafond joueur = 2** | ✅ **prouvé** | 6 lancers · **2 sorties** · **4 refus** « plafond joueur » |
> | **plafond équipe = 3** | ❓ **non éprouvé** | jamais vu s'exécuter |
>
> Les deux verdicts verts reposent sur **deux faits indépendants** — le message du serveur *et* le
> nombre d'Altérés réellement sur le terrain — et le contrôle vérifie qu'**aucune invocation n'est
> morte** pendant le combat, sans quoi une place se serait libérée légitimement.
>
> ```
>  → invocation du sort 26497 · 26588 · 26493  (trois Altérés DIFFÉRENTS, tous équipés)
>    serveur : « Vous avez déjà 2 Altérés invoqués — attendez qu'il en tombe un… »
>  combat : 21 tours, 6 à nous, 6 invocations tentées, 2 sorties
>  refus comptés — hors équipe 0, doublon 0, plafond joueur 4, plafond équipe 0
> ```
>
> **Les quatre règles ne se contaminent pas** : `RefusHorsEquipe` est resté à 0 dans les deux
> combats, ce qui vaut contrôle négatif — chaque compteur ne compte que sa propre règle.
>
> ### Le plafond d'ÉQUIPE reste écrit et jamais observé
>
> Pour dépasser 3 vivants **sans** dépasser 2 chez l'un des deux joueurs, il faut deux personnages
> **groupés dans le même combat**. Deux blocages réels : le robot sait grouper mais **ne sait pas
> faire rejoindre un combat à un second client** (ni placement, ni tours), et les deux seuls
> personnages pourvus d'Altérés sont sur **le même compte** — une seconde session éjecte la
> première.
>
> ⚠️ **Et Gueks ne l'a pas confirmé non plus.** À la question posée, il a répondu « 2 altérés
> uniquement **par personne** » — sans un mot sur un plafond de groupe. Les deux règles se
> contredisent dès deux joueurs : à 2 chacun, un duo en aurait 4, que ce plafond refuserait.
> **Une règle ni prouvée ni voulue** : à retirer ou à faire confirmer, pas à laisser dormir.
>
> ### 🗑️ RETIRÉ le 16 août — c'était une règle inventée
>
> Trois vérifications l'ont condamnée, et elles se renforcent :
>
> 1. **La donnée ne le mentionne nulle part** — ni les d2o du client, ni les tables du serveur. La
>    règle des six au deck et des deux vivants par joueur, oui ; celle-là, jamais.
> 2. **Gueks ne l'a pas voulue** : « **si il y avait, go, sinon non** ». La condition est
>    vérifiée — il n'y en avait pas.
> 3. **Elle contredisait sa propre règle** dès deux joueurs.
>
> Et elle n'avait **jamais été vue s'exécuter**. Ni voulue, ni fondée, ni observée.
>
> Le plafond **par joueur (2) reste** : il est dans la donnée, confirmé par Gueks, prouvé au robot
> (2 sorties pour 6 lancers, 4 refus) **et constaté par un vrai joueur** — « je peux en invoquer
> que 2 ».
>
> La constante et `AlteresVivantsDeLEquipe()` sont **conservées** : rétablir la règle est une
> ligne, si la décision change. Compilé, **pas encore déployé** — deux campagnes robot tournaient,
> et un `--force-recreate` les aurait tuées (cf. la leçon de coordination plus haut).
>
> ### Trois leçons d'instrument, payées par l'agent qui a mené le contrôle
>
> 1. **« Refusé » et « jamais émis » rendent le même zéro.** Sans compteur de *tentatives*, le
>    troisième lancer semblait refusé alors qu'il n'était jamais parti. `NosLancers` ne pouvait pas
>    servir : la garde refuse **avant** le moteur de sorts, donc un refus n'y laisse aucune trace.
> 2. **La zone de départ d'un combat est un DAMIER.** Les 8 cases proposées sur la Route des âmes
>    sont toutes à distance 2 les unes des autres, et une invocation d'Altéré porte à 1-2 cases :
>    un personnage immobile n'a donc que **deux emplacements**. Le troisième Altéré n'avait
>    nulle part où aller — ce qui ressemblait exactement à un refus de règle.
> 3. **`dotnet publish` échoue en silence quand l'exe est verrouillé.** Une exécution a tourné
>    treize minutes sur l'**ancien binaire**. Diagnostiqué en comparant les horodatages.
>
> **Et une leçon qui m'est destinée** : j'ai reconstruit et recréé le World **six fois** pendant
> que ce contrôle tournait. Chaque `--force-recreate` tue la socket, et le robot lit alors
> paisiblement un tampon vide en rapportant « 0 tour, 0 invocation ». **Un contrôle de combat dure
> un quart d'heure et ne survit pas à un redéploiement** : ne pas reconstruire pendant qu'une
> campagne joue.

> ## ✅ CORRECTIF DU 13 AOÛT — la garde d'équipe existe, et elle tient
>
> `CharacterFighter.CastSpell(spellId, cellId)` consulte désormais
> `OneAirAlteredex.IsAltereSummon` puis `IsInDeck` avant de laisser partir le lancer. Un Altéré
> hors équipe est refusé **avec un message au joueur** — un refus muet se lirait comme un bug.
>
> Trois précautions dans la garde, chacune pour une raison :
>
> - **elle ne s'applique qu'à nos propres sorts** (`IsFighterTurn`) : la branche du dessous laisse
>   un joueur piloter un combattant contrôlé — une invocation prise en main — et ce n'est plus son
>   grimoire ;
> - **un sort qui n'est pas une invocation d'Altéré passe toujours** : la règle ne concerne qu'eux,
>   pas les invocations de classe ;
> - **si la garde plante, elle laisse passer.** Une règle de confort ne doit jamais empêcher de
>   jouer.
>
> **Prouvé en jeu le 13 août, dans un SEUL combat** — deux témoins, deux tours, mêmes PA, même
> terrain, donc comparaison honnête :
>
> ```
> → invocation du sort 26503 sur la case 356 (distance 2)
>   serveur : « Cet Altéré n'est pas dans votre équipe — ajoutez-le dans
>              « Sorts et Altérés » pour pouvoir l'invoquer. »
> → invocation du sort 26497 sur la case 356 (distance 2)
>   invocation : combattant -2
> [OK] C6a  L'invocation sort en combat — 1 invocation(s)
> [OK] C6b  L'invocation a de quoi jouer — 7 PA et 3 PM hérités de l'invocateur
> [OK] C6c  Un Altéré hors équipe est refusé — une seule invocation pour deux lancers
> ```
>
> **Ce qui reste, et qui n'est PAS fait** : les plafonds d'invocations simultanées (2 par joueur,
> 3 pour le groupe, jamais deux fois le même). Ils exigent un compteur d'Altérés vivants par
> combat, pas une simple lecture d'équipe. À reprendre à part.
>
> ⚠️ **Visible par les joueurs — ne pas déployer sans l'accord de Gueks.** Un joueur qui invoquait
> hier un Altéré hors équipe ne le pourra plus.

**Deux instruments faux découverts en corrigeant, et tous deux auraient menti sur le serveur :**

1. **`C6c` affirmait exactement l'inverse de la règle.** Il invoquait exprès un Altéré hors équipe
   et notait « ECHEC : l'équipe de six ne protège rien » — juste tant que la garde n'existait pas.
   Laissé tel quel, il aurait fait échouer `C6a` (« aucune invocation ») sans jamais dire pourquoi.
   C'est la cinquième fois de cette campagne : **quand on corrige un défaut, on relit les tests
   voisins.**
2. **`C5` remplissait l'équipe avec les six PREMIERS Altérés de la liste**, sans regarder lesquels.
   Le personnage de test porte aussi des invocations du roster d'**Osatopia 1**, qui est dormant :
   elles s'équipent sans broncher mais ne sortent pas en combat. Premier essai après correctif :
   `C6a` en ECHEC sur le sort 22213 — un Altéré d'un roster éteint, qui n'avait aucune raison de
   sortir. **Le serveur n'y était pour rien.** Les deux contrôles choisissent désormais leurs
   témoins dans le roster en jeu, et `C6` répond « je ne sais pas » plutôt que « ECHEC » quand il
   n'a qu'un témoin dormant sous la main.

Deux défauts latents du robot corrigés au passage : l'index de `SequenceSorts` n'était **jamais
remis à zéro** (une seconde séquence serait repartie au milieu de la première), et un lancer refusé
par la garde **laisse le drapeau d'attente levé** — elle refuse avant le moteur de sorts, donc
n'émet aucun `GameActionFightNoSpellCastMessage`, et le premier refus d'un adversaire se serait lu
comme le nôtre. Exactement la confusion déjà payée avec la diffusion des messages de combat.

---

#### L'état d'avant le correctif

Le joueur compose une équipe de six Altérés dans le panneau « Sorts et Altérés ». Le serveur la
persiste, tient la limite, la resert après reconnexion — tout cela **fonctionne** (`C5`, 4/4).

Mais **rien ne la consomme**. La méthode qui devrait faire respecter la règle existe, et porte
même la règle dans son commentaire :

```csharp
/// L'altéré est-il jouable en combat ? Un altéré appris mais hors
/// équipe ne peut pas être invoqué.
public bool IsInDeck(Character character, short spellId)
```

**Zéro appelant** dans les 2 806 fichiers du serveur. La composition n'a donc aucun effet : tout
Altéré possédé s'invoque, qu'il soit dans les six ou non. Les six emplacements sont une
décoration à laquelle le joueur consacre du temps.

C'est la famille de défauts la plus coûteuse du projet — **un effet sans lecteur** — et cette
fois il porte sur un pan entier du mode de jeu.

> ⚠️ **JE M'Y SUIS LAISSÉ PRENDRE, ET J'AI PUBLIÉ LE FAUX.** J'ai écrit dans la matrice que
> « l'équipe est persistée et `IsInDeck` conditionne l'invocation » — en lisant le **commentaire**
> de la méthode, sans vérifier qu'on l'appelle. Le commentaire du handler, lui, disait la vérité
> (« purement cosmétique tant qu'on n'a pas de règle qui la consomme ») et je l'avais écarté comme
> périmé. Corrigé dans l'heure.
>
> **La règle : un commentaire décrit une intention, un appelant décrit un comportement.** Avant
> d'affirmer qu'une garde protège quelque chose, chercher qui l'invoque.

**Confirmé en jeu (13 août, contrôle `C6c`)** — pas seulement par lecture du code. Le robot a
invoqué en combat un Altéré délibérément laissé **hors de l'équipe** (sort 26495, Mimistrale) :

```
→ invocation du sort 26495 sur la case 302 (distance 2)
   invocation : combattant -2
[OK] C6b  L'invocation a de quoi jouer — 6 PA et 3 PM hérités de l'invocateur
```

Il sort, il a de quoi jouer, et l'équipe n'y est pour rien.

> ## ✅ LA RÈGLE OFFICIELLE EST CONNUE — ce n'est plus une question de game design
>
> Recherche du 13 août au soir. Ankama et les guides donnent la règle complète :
>
> - **l'équipe compte au maximum 6 Altérés**, tous différents ;
> - **il faut qu'un Altéré soit dans l'équipe pour pouvoir l'invoquer** en combat ;
> - **2 Altérés invoqués au maximum par joueur**, et **3 vivants au total pour le groupe** ;
> - jamais deux fois le même Altéré invoqué.
>
> Notre serveur n'applique **aucune** de ces quatre règles : `IsInDeck` n'a pas d'appelant, et
> les Altérés ne consomment pas de slot d'invocation — donc ni filtre d'équipe, ni plafond.
>
> La fiche passe donc de « à trancher » à **« à implémenter selon la règle officielle »**. Il n'y
> a plus rien à inventer, seulement à brancher — et c'est la règle qui donne tout son sens aux
> six emplacements que le joueur configure.
>
> ⚠️ **Changement visible par les joueurs** : brancher la garde EMPÊCHERA d'invoquer un Altéré
> hors équipe. À dire à Gueks avant tout déploiement, pas après.
>
> Sources : [Gamosaurus — équiper un Altéré et créer son équipe](https://www.gamosaurus.com/jeux/dofus/dofus-temporis-8-equiper-un-altere-et-creer-son-equipe) ·
> [FAQ officielle Osatopia](https://www.dofus.com/fr/forum/1081-dofus/2373177-temporis-vii-osatopia-faq)

**Ce que je croyais devoir trancher, et qui était en fait documenté.** J'avais écrit « soit on
branche la garde, soit on assume — ne rien inventer ici ». C'était prudent mais paresseux :
la règle existait, publiée, et deux minutes de recherche l'auraient donnée. **« Je ne sais pas »
n'est une réponse acceptable qu'après avoir cherché.**

---

### ALT-023 · Vendre à un PNJ ne faisait rien — le message n'avait aucun gestionnaire
**Domaine** `Échanges` · **Sévérité** `majeur` · **Source** journal des actions non gérées · **Statut** `corrigé, prouvé en jeu`

Le joueur ouvrait la boutique d'un PNJ, cliquait « vendre », et **il ne se passait rien**. Aucune
erreur, aucun message : le serveur recevait la demande et la jetait.

**C'était le message ignoré le plus fréquent du serveur** — onze occurrences dans le journal,
devant tout le reste.

**Ce qui rend le cas instructif : tout le travail était déjà fait des deux côtés.**
`BuySellExchange.Sell(uid, quantity)` est écrite, et la boutique en Osatons la **surcharge** même
(`OneAirOsatonShopExchange.Sell`) pour refuser la revente. Il manquait uniquement le fil entre le
message du client et cette méthode — dix lignes, calquées sur l'achat qui, lui, était branché.

**Preuve en jeu** (robot, mode `vendre`) :

```
boutique ouverte chez le PNJ 4344 — 318 article(s)
ExchangeSellOkMessage reçu   : oui
kamas   128 875 → 128 876
l'objet a quitté l'inventaire : oui
```

Les deux moitiés comptent : de l'argent sans objet retiré serait un cadeau, un objet retiré sans
argent serait un vol.

> ⚠️ **Un contrôle vert le couvrait pourtant.** La campagne a une ligne « Achat / vente à un
> PNJ » au vert depuis le premier jour — elle n'a jamais rien vendu. Le nom promettait plus que
> le test ne mesurait, et personne ne relit le contenu d'une ligne verte.

---

### ALT-025 · Quatre instruments de mesure ont accusé le serveur de leurs propres défauts
**Domaine** `Outillage` · **Sévérité** `mineur` · **Source** session du 13 août · **Statut** `corrigé`

Prouver `ALT-024` a demandé **quatre essais**, tous soldés par « l'effet reste inerte ». Le
serveur était juste à chaque fois.

1. **Viser l'ennemi le plus proche pour prouver une attirance.** Il était à une case : on ne
   rapproche pas ce qui touche déjà. Le serveur acceptait le lancer, exécutait l'effet, et
   n'avait rien à déplacer. → mode « viser le plus loin, à portée ».
2. **Choisir un sort sans regarder sa ZONE.** « Attraction cellulaire » a une zone en croix qui
   **exclut sa propre case** : elle attire ce qui entoure la cible, jamais la cible.
3. **Choisir un sort sans regarder ses CONTRAINTES DE LANCER.** « Rétrogradation » exige un tir
   en ligne droite ; le robot ne vise pas en ligne, tous ses lancers étaient refusés.
4. **Enchaîner deux mesures avec un scénario neuf.** La seconde ne trouvait plus la carte : on ne
   change pas de carte entre les deux, donc le serveur ne renvoie pas ses informations, et l'objet
   neuf ne les avait jamais vues. → un seul scénario, remis à zéro entre les deux.

**La règle qui en sort, et qui vaut pour tout test de sort à venir :** un sort d'épreuve doit
avoir une **zone d'une seule case**, un **masque de cible ennemi**, **aucune contrainte de
lancer**, et **le moins d'effets possible** — un seul si l'on veut attribuer ce qu'on observe
sans discussion. La route `/OneAirAudit/porteurs?effet=N` a été écrite pour appliquer cette règle
en une requête : elle montre zone, masque, coût, portée et nombre d'effets côte à côte.

Autre garde-fou posé au passage : « quelqu'un a glissé » ne prouve rien — un monstre qui en pousse
un autre produit le même message. Le robot tient désormais à part les déplacements dont le serveur
**nous désigne comme lanceur**.

---

### ALT-027 · ~~Aucun joueur ne peut infliger de dégâts~~ — **C'EST LA MÉCANIQUE DU JEU**
**Domaine** `Combat` · **Sévérité** ~~bloquant~~ **aucune** · **Source** mesure du 13 août au soir · **Statut** `fermée — comportement voulu`

> ## ⚠️ REQUALIFIÉE APRÈS RECHERCHE — ce n'était pas un bug
>
> **Dans Osatopia, le personnage joueur n'est pas un combattant : c'est un dresseur.**
> Ankama et les guides sont formels :
>
> > « Dans Dofus Temporis 8 – Osatopia 2, le personnage joueur ne peut pas attaquer directement
> > avec des sorts de dégâts classiques comme sur les serveurs habituels. Il combat
> > principalement en invoquant et en contrôlant ses Altérés. »
>
> L'état « Disciple » fait donc exactement ce qu'Ankama a voulu. Le serveur est fidèle.
>
> **Nuance à garder en tête** : certains actifs et ultimes infligent bien des dégâts, mais
> **par des entités** — les bombes du Roublard, les portails de l'Eliotrope, la lance du
> Forgelance. Un personnage qui ne frappe pas lui-même reste compatible avec ça. Si un jour un
> sort de classe doit frapper EN PROPRE, c'est là qu'il faudra regarder.
>
> **Ce que cette erreur a coûté, et pourquoi elle mérite d'être écrite** : cinq tentatives de
> mesure des bonus en pourcentage, toutes vouées à l'échec par construction, parce qu'elles
> mesuraient un bonus de dégâts sur un personnage qui n'en inflige pas *par conception*. La
> mesure doit porter sur les dégâts d'un **Altéré**.
>
> **Et la leçon de méthode, la plus chère de la journée** : j'avais le nom sous les yeux —
> l'état s'appelle « Disciple » et son profil dit « ne participe pas au combat » — et j'ai
> conclu à un bug parce que je raisonnais en Dofus classique. **Chercher ce que le JEU fait
> avant de décider que le SERVEUR a tort.** Une recherche web de deux minutes aurait évité
> toute la soirée.
>
> Sources : [Changelog des classes Osatopia](https://www.dofus.com/fr/mmorpg/actualites/news/1471351-osatopia-changelog-classes) ·
> [Gamosaurus — passifs et actifs Temporis 8](https://www.gamosaurus.com/jeux/dofus/dofus-tous-les-passifs-actifs-des-classes-temporis-8-osatopia-2) ·
> [FAQ officielle Osatopia](https://www.dofus.com/fr/forum/1081-dofus/2373177-temporis-vii-osatopia-faq)

Le constat mesuré reste juste, et il est gardé tel quel ci-dessous : c'est son interprétation qui
était fausse.

---

#### Le constat d'origine, gardé pour mémoire
**Domaine** `Combat` · ~~**Sévérité** `bloquant`~~

**Le constat, mesuré.** Trois combats, trois sorts différents, et **pas un seul dégât venant de
nous** — alors que le serveur annonce parfaitement ceux que les monstres nous portent. Le sort
part, le serveur l'accepte et l'annonce, et rien ne touche personne.

**La chaîne, en clair.** À l'ouverture de chaque combat, le serveur lance le passif de la classe.
Celui-ci exécute aussitôt un sous-sort nommé « Disciple », qui pose sur le lanceur un état du même
nom, **pour tout le combat**. Et cet état porte, en base, le drapeau « ne peut pas infliger de
dégâts ».

| Maillon | Ce qu'il fait |
|---|---|
| Le passif de la classe | lancé à l'ouverture du combat |
| → sous-sort « Disciple », déclencheur **immédiat**, cible **le lanceur** | s'exécute aussitôt |
| → pose l'état « Disciple », durée **illimitée** | |
| → l'état interdit d'infliger des dégâts | le serveur refuse tout coup venant de lui |

**Et ce n'est pas une classe : ce sont les DIX-NEUF.** Chacun des dix-neuf passifs porte
exactement la même ligne — le même sous-sort, le même déclencheur immédiat, la même cible. Vérifié
un par un dans les données du serveur vivant. Le mode de jeu entier est concerné.

**Le profil de l'état ne laisse pas de doute sur son intention** : « ne participe pas au combat »,
« ne peut pas infliger de dégâts », « ne peut ni taper au corps à corps ni être tapé ». C'est le
portrait d'un **non-combattant**. Le même sous-sort porte d'ailleurs un effet **« tuer »** visant
le lanceur — qui, lui, ne se déclenche pas, car il attend une condition. Deux effets du même
sous-sort, deux comportements : le signe que **ce sous-sort n'est pas fait pour le joueur**.

**Ce qu'on sait, et ce qu'on ne sait pas.** Ni l'import ni le moteur ne sont pris en défaut : la
chaîne est fidèlement importée des données d'Ankama et fidèlement exécutée. Le moteur distingue
même correctement les déclencheurs — « immédiat » pour celui-ci, « à chaque invocation » et « en
fin de tour » pour ses voisins — et il gère les groupes d'effets et leurs tirages.

Ce qu'on ignore, c'est **ce qui empêche cette chaîne de se produire dans le vrai jeu**. Deux
hypothèses, aucune vérifiée :

- « Disciple » est le sort d'une **entité sacrifiée** (d'où l'effet « tuer ») et ne devrait jamais
  atterrir sur le joueur ;
- un critère présent chez Ankama a été perdu à l'import.

⚠️ **On ne corrige rien tant que ce point n'est pas tranché.** Neutraliser l'état à la main serait
inventer une règle de jeu, et le faire sur les dix-neuf classes d'un coup serait le pire moment
pour se tromper. C'est une décision de Nykaro, à prendre avec Gueks — c'est son mode de jeu.

**Piste la moins risquée, si décision de corriger** : ne pas toucher aux données, mais empêcher ce
seul sous-sort de s'appliquer au joueur. Toute autre approche touche les dix-neuf passifs.

**Conséquences immédiates :**

- **le mode `degats` du robot rend « aucun coup mesurable »** — c'est le verdict exact, pas une
  panne ;
- **la preuve des bonus en pourcentage est bloquée** : cinq tentatives se sont brisées sur ce mur
  sans le voir, parce qu'elles mesuraient un bonus de dégâts sur un personnage incapable d'en
  infliger. Elle attend la décision ci-dessus ;
- et la ligne « Effets de sorts appliqués » de la campagne est au vert depuis le premier jour
  **sans avoir jamais vu un seul de nos coups** : elle compte les points de vie échangés, ceux
  qu'on encaisse compris. Encore une ligne verte qui ne mesure pas ce que son nom promet.

---

### ALT-028 · « Le butin donne toujours des kamas » — un contrôle qui mesurait sa chance
**Domaine** `Vérification` · **Sévérité** `mineur` · **Source** campagne du 13 août au soir · **Statut** `corrigé`

La campagne est passée de 38/0/0 à **37/1/0** sans qu'aucune ligne du serveur n'ait changé de
comportement. Le contrôle du butin exigeait des kamas et notait échec sans eux.

Ce soir-là, le robot est tombé sur un **groupe d'Altérés** : victoire nette, un certificat de
capture au butin… et **zéro kama**. Le serveur n'avait rien fait de mal — tous les groupes ne
portent pas de kamas. Le même contrôle avait rendu « 303 kamas et trois objets » quelques heures
plus tôt, sur un autre groupe.

**Un contrôle dont le verdict dépend du groupe qu'on croise ne mesure pas le serveur.** Il a été
resserré sur ce qu'il voulait vraiment prouver, et qui est plus solide : **ce que le serveur
ANNONCE, il le VERSE**. Un butin annoncé mais jamais crédité reste un échec ; une victoire pauvre
n'en est pas un, et une victoire qui ne rapporte rien du tout devient « indéterminé » — il n'y a
rien à mesurer.

C'est la deuxième fois dans la journée : le contrôle du renvoi de dommages avait le même défaut
(il dépendait d'être frappé pendant le tour où le buff tient). **À surveiller partout où un test
attend un événement aléatoire.**

---

### ALT-030 · Tous les sorts importés ont perdu leur plafond d'empilement — **corrigé et prouvé en jeu**
**Domaine** `Osatopia / import` · **Sévérité** `majeur` · **Source** une mesure au résultat trop beau · **Statut** `corrigé, prouvé en jeu`

**Le défaut.** Ni l'extracteur (`client/extract-osatopia-spells.py`) ni l'import
(`OneAirO2Import.ImportSpells`) ne portaient le champ `maxStack` d'Ankama. Tout sort importé est
donc arrivé à **zéro**, et zéro veut dire « empilement sans limite » pour
`Fighter.BuffMaxStackReached`. Ampleur mesurée en comparant la base aux `SpellLevels.d2o` du
client 2.69 :

| | |
|---|---|
| niveaux de sort Osatopia en base | 4 977 |
| divergents du client | **4 461** |
| dont le client déclare une limite RÉELLE (valeur > 0) | **1 596**, sur **476 sorts** |
| `MaxCastPerTurn` divergent | **0** — cette colonne-là était saine |

**Comment il est sorti de l'ombre — et c'est le plus intéressant.** Un buff qui s'empile trop ne
se voit que si quelque chose LIT son cumul. Personne ne lisait les modificateurs de sort, donc le
défaut dormait depuis l'import. Le jour où le lecteur de « lancers maximum par tour » est arrivé
(`ALT-024`), « Barristion » — qui s'accorde +1 lancer **à chaque lancer** — est devenu infini :

```
avant correction : 8 lancers acceptés dans un tour (la fiche en autorise 2)
après correction : 3 lancers acceptés dans un tour  ← 2 + 1, exactement
```

**Mon correctif n'a pas créé la faille, il l'a révélée** — mais il l'aurait bel et bien mise en
jeu, et c'est ce qui compte : un défaut de données inoffensif devient une faille le jour où on
branche son lecteur. **Brancher un lecteur, c'est aussi mettre à l'épreuve la donnée qu'il lit.**

**Le correctif.** `OneAirO2Import.ImportMaxStack` relit `o2/spell-maxstack.json` — exporté tel
quel des `SpellLevels.d2o` du client, 43 071 niveaux, aucune valeur inventée — et ne corrige que
les divergences. **4 492 plafonds rattrapés au premier démarrage.** L'attribut `[Update]` a dû
être posé sur `SpellLevelRecord.MaxStack` : l'ORM n'écrit que les propriétés marquées.

Vérifié **après avoir refermé** — la règle qui a déjà servi : la base montrait encore 0 juste
après le boot (`UpdateLater` écrit par lots), il a fallu forcer la sauvegarde pour relire
`MaxStack = 1` sur les cinq grades de Barristion. Les 154 niveaux restés à zéro sont ceux que le
client déclare à zéro.

**Ce qui reste à faire** : l'extracteur ne porte toujours pas `maxStack`, donc un futur import
réintroduirait le défaut pour les sorts qu'il crée. Le rattrapage au démarrage le rattraperait au
boot suivant, mais la vraie place de ce champ est dans le JSON de sorts.

---

### ALT-032 · L'import perdait SIX contraintes de lancer sur tous les sorts d'Osatopia 2 — **corrigé et prouvé en jeu**
**Domaine** `Osatopia / import` · **Sévérité** `majeur` · **Source** suite d'`ALT-030` · **Statut** `corrigé, prouvé en jeu`

`ALT-030` avait trouvé un champ perdu (`maxStack`). En allant le porter dans l'extracteur, il est
apparu que **la liste des champs copiés est courte et qu'il en manque six autres**.
`client/extract-osatopia-spells.py` ne recopie que dix champs de niveau ; tout le reste arrive à
zéro ou à faux. Mesuré en comparant les 4 977 niveaux d'Osatopia 2 aux `SpellLevels.d2o` du
client 2.69 :

| Champ | Niveaux divergents | Ce que ça donnait en jeu |
|---|---|---|
| `MinCastInterval` | **1 344** | **aucun temps de recharge**, dont un sort qu'Ankama limite à une fois par combat (63 tours) |
| `NeedFreeCell` | **996** | un sort qui exige une case libre s'acceptait n'importe où |
| `MaxCastPerTarget` | **690** | plafond par cible inexistant |
| `RangeCanBeBoosted` | **483** | portée non modifiable alors qu'elle devrait l'être |
| `NeedTakenCell` | **324** | — |
| `InitialCooldown` | **130** | disponible dès le premier tour |

**Pourquoi ça n'a jamais sauté aux yeux** : une contrainte absente ne produit aucune erreur. Elle
rend le jeu **plus permissif**, ce qui ne ressemble pas à une panne — jusqu'au jour où quelqu'un
lit le cumul et où un sort devient infini (`ALT-030`).

**Le correctif** : `OneAirO2Import.ImportMaxStack` devient `ImportContraintesDeLancer` et rattrape
les huit champs d'un coup, depuis `o2/spell-contraintes.json` — exporté tel quel des
`SpellLevels.d2o` du client, 43 071 niveaux, aucune valeur inventée. **2 503 niveaux rattrapés** au
premier démarrage. Six `[Update]` posés sur `SpellLevelRecord` (l'ORM n'écrit que les propriétés
marquées).

**Prouvé en jeu** sur « Manipulation Poupesque » (26122), sort de classe Sadida dont la fiche du
client est sans ambiguïté — 2 lancers par tour, **1 par cible** :

```
lancers demandés sur la même cible : 5
acceptés par le serveur           : 1
```

Un seul. Avant le rattrapage le serveur en acceptait **deux** (le plafond par cible valait zéro,
donc illimité, et seul celui par tour bornait). La mesure est discriminante : 1 contre 2.

⚠️ **`StatesCriterion` est VOLONTAIREMENT laissé de côté**, alors que 4 272 niveaux divergent.
C'est le seul de la famille qui peut **empêcher** un lancer qui passait : le poser ferait refuser
côté serveur tout sort dont le lanceur n'a pas l'état — comportement correct au regard d'Ankama
(le client grise déjà ces sorts) mais qui doit être éprouvé à part, pas glissé dans un lot de
données. Fiche à ouvrir.

**Ce qui reste** : l'extracteur ne porte toujours pas ces champs, donc un futur import recréerait
le défaut pour les sorts qu'il crée — le rattrapage au démarrage le corrigerait au boot suivant,
mais la vraie place de ces champs est dans le JSON de sorts.

---

### ALT-033 · Deux sorts du Sram mouraient en plein lancer, faute de leur sous-sort — **corrigé et prouvé en jeu**
**Domaine** `Osatopia / import + combat` · **Sévérité** `bloquant` · **Source** journal de production · **Statut** `corrigé, prouvé en jeu`

Un sort qui pose un **piège**, un **glyphe**, un **portail** ou une **rune** désigne dans son effet
le sous-sort qui s'exécutera au déclenchement. Sur les 627 sous-sorts ainsi désignés, **44
n'existaient nulle part en base** — et deux d'entre eux sont des **sorts de classe du Sram** :
« Piège Scélérat » (27546 → 27592) et « Piège de Dérive » (27547 → 27593).

**La donnée d'Ankama était complète ; c'est mon extracteur qui ne la lisait pas.**
`client/extract-osatopia-spells.py` fermait bien le graphe des sous-sorts, mais uniquement à
travers les effets « exécuter un sous-sort » (792, 1160…). Les effets de **marque** (400 piège,
401/402 glyphe, 1091 aura, 1165 glyphe immédiat, 1181 portail, 2022 rune) portent l'identifiant
au même endroit, dans `diceNum`, et n'étaient pas suivis.

**Deux correctifs, et ils ne se remplacent pas.**

1. **L'extracteur** — `MARK_REF_EFFECTS` ajouté à la fermeture transitive. Les 20 sous-sorts
   d'Osatopia 2 concernés sont revenus ; **21 importés au démarrage**, vérifiés en base
   (27592 « Piège Scélérat », 27593 « Piège de Dérive », 26263/26282 « Protecteur »,
   27655 « Lance Ultime », et les seize sorts d'Altérés).
2. **Le garde-fou** — `EffectDice.GetSpell()` rend désormais `null` au lieu de bâtir un `Spell`
   sur un record absent, et les cinq gestionnaires de marque renoncent proprement. Un sort qui
   pose une marque inerte vaut mieux qu'un tour de combat perdu. `SpawnPortal` et `SpawnRune`
   renoncent **avant** de retirer la marque en place : sinon un sous-sort manquant détruirait un
   portail existant pour rien.

**Un piège au passage, payé.** Le mode `subs` de l'extracteur **se relit lui-même** : son propre
fichier fait partie des `*spells*.json` qu'il balaie, donc ce qu'il contient déjà ne ressort
jamais des racines. Écrire le résultat tel quel **efface** tout ce qu'un passage précédent avait
extrait — c'est arrivé au premier essai (471 → 334). Le mode fusionne maintenant, et converge en
deux passages sur 445 sorts.

**La preuve en jeu**, `osatopia-robot combat robotix … 200 40894464 "~27546"` — **deux fois dans
le même combat** :

```
  invocation du sort 27546 sur la case 464
  sort 27546 (niv. 5) lancé
  marque posée : sort porteur 27546, type 2, cellule 464, 1 case
  sort 27592 (niv. 5) lancé          ← le sous-sort qui n'existait pas
```

La chaîne est complète, et chaque maillon est nécessaire :

1. le sous-sort **27592 est en base** (vérifié en SQL) ;
2. la **marque est posée** — et depuis le garde-fou, `SpawnTrap` renonce sans rien poser quand le
   sous-sort manque : une marque qui apparaît prouve donc que `GetSpell()` a rendu autre chose que
   `null` ;
3. le **27592 est réellement lancé** juste après. Il ne peut venir que de `Mark.Trigger` —
   `SpawnTrap` ne lance rien lui-même. Le piège s'est donc bien déclenché.

Journal du World sur toute la séance : **zéro exception, zéro « sous-sort introuvable »**.

**Un instrument corrigé au passage.** Le robot annonçait `markSpellId` comme « le sous-sort ».
C'est faux : Giny y met `MarkSpell`, c'est-à-dire le sort **porteur**, et garde `TriggerSpell`
pour lui. Le sous-sort ne voyage jamais dans ce message. Le libellé disait le contraire de ce que
la donnée contient — exactement le genre de commentaire qui aurait fait lire « 27546 » comme une
preuve que le sous-sort est bon.

**Ajouts au robot** : lecture de `GameActionFightMarkCellsMessage` (sans elle, un piège posé et un
piège avalé en silence se ressemblent exactement), et le préfixe de visée `~` du mode `combat` —
une marque exige `NeedFreeCell`, donc viser un ennemi donnait un refus nu, indistinguable d'un
sort non implémenté.

---

### ALT-035 · Le Châtiment du Sacrieur (effet 788) — **PROUVÉ EN JEU le 17 août**
**Domaine** `combat / effets` · **Sévérité** `majeur` · **Source** `ALT-034` · **Statut** ✅ `prouvé en jeu`

#### La preuve du 17 août — trois combats joués par Nykaro, chaîne instrumentée

**La chaîne complète a été vue fonctionner, maillon par maillon**, sur un vrai Sacrieur
(`[Sacritest]`) jouant dans le vrai client, avec un Tapipou invoqué :

```
792  : [Sacritest] doit faire lancer le sort 26307 par 1 cible(s) : [Sacritest]
1160 : [Sacritest] lance le sort 26307 (grade 2) vers 1 cible(s) : Tapipou
792  : [Sacritest] doit faire lancer le sort 26311 par 1 cible(s) : Tapipou
788  : declencheurs 'D', lanceur Tapipou, 1 cible(s) : Tapipou
accumulation : +2 sur Tapipou, cumul 2/100 … 16/100, contexte relu après écriture
```

Et la paire qui clôt le dossier — la formule de dégâts **voit** le cumul, sur le même objet :

```
lecture : Tapipou lance 26815 — Puissance vue 0        (avant tout coup encaissé)
accumulation : +2 sur Tapipou — même objet : True
lecture : Tapipou lance 26815 — Puissance vue 2        (tous les lancers suivants)
```

La Puissance entre dans le numérateur `jet × (100 + …) / 100`, dont la sensibilité est prouvée
par le contrôle Force 0 → 1 000 du 16 août (35 → 147-159 PV).

**Ce que le Châtiment d'Osatopia fait réellement** — le registre disait « +5 de Force par coup
reçu », c'était faux (une confusion avec le Châtiment Forcé du Dopeul, sort 2144). La donnée et
le jeu disent : **un paquet à trois volets, posé sur l'ALTÉRÉ**
1. **+2 % de Puissance par coup encaissé, plafonné à +100 %** (le 788 en `D` du sort 26311) ;
2. **+1 PA (2 tours) par coup au corps à corps** (792 → 26313, déclencheur `DM`) ;
3. **+1 PM (1 tour) par coup à distance** (792 → 26313, déclencheur `DR`).
Les volets 2 et 3 sont visibles dans l'infobulle du client (capture de Nykaro : « Châtiment /
Lanceur : Tapipou / 1 PA (2 tours), 1 PM (1 tour) ») et sur son panneau (9 PA au lieu de 8).

#### ⚠️ La fausse alerte qui a coûté la matinée — mon analyse était le 12ᵉ instrument menteur

Le premier combat a montré un cumul de 16 avec des dégâts « plats » (28-31), et j'ai ouvert une
enquête pour « effet écrit mais jamais lu ». **L'effet était lu depuis le début.** L'erreur :
comparer des dégâts **entre cibles différentes** (résistances inconnues) et conclure sur des
écarts attendus de +0,6 à +4,8 PV — **dans le bruit des dés** (28-30) et du critique. À +2 % par
coup, le Châtiment est invisible à l'œil avant ~25 coups encaissés. La leçon rejoint ALT-028 :
**calculer l'écart attendu AVANT de qualifier une série de plate.**

Reste ouvert (mineur, cosmétique) : le client affiche « Puissance : 0 » sur le panneau de
l'Altéré — le serveur ne rediffuse pas la caractéristique après un buff de contexte. Sans
conséquence mécanique.

#### L'historique d'avant la preuve

**Domaine** `combat / effets` · ancien statut `branché, à prouver`

**L'effet sans lecteur le plus fréquent du serveur** — 109 occurrences, 19 sorts — et le passif
Sacrieur d'Osatopia 2 en dépendait, donc la classe était partielle.

Sa spécification est dans les d2o du client, entière : `diceNum` = la caractéristique visée
(118 Force, 119 Agilité, 123 Chance, 124 Sagesse, 126 Intelligence, **138 Puissance**),
`diceSide` = le plafond du cumul, `value` = le montant par déclenchement, `triggers = 'D'` = à
chaque fois que le porteur SUBIT des dommages. Giny avait déjà `TriggerTypeEnum.OnDamaged`.

**Ce que le web en disait était faux.** La recherche renvoyait la jauge de Souffrance du Sacrieur
(paliers de +1 % à +50 % selon la vie perdue). Ça ne décrit pas cet effet. La règle d'`ALT-031`
tient : **lire le client avant de chercher ailleurs.**

#### Le montant : une lecture contestée, puis tranchée par la progression des grades

Deux lectures possibles — `value` forfaitaire par déclenchement, ou montant proportionnel aux
dommages. Premier argument retenu : deux descriptions indépendantes comptent des **événements**
(« **lorsqu'il** perd des points de vie » chez le Dopeul, « **cada vez que** pierde PdV » sur le
23673).

**Cet argument a failli tomber.** La description de l'effet lui-même est
« Châtiment de #2 sur #3 tour(s) » — soit `diceSide`, puis **`value` libellé « tour(s) »**. Si
`value` est une durée, ce n'est pas un montant, et toute la lecture s'effondre. Sur le sort 2144,
`value` = 5 **et** `duration` = 5 : la coïncidence rendait le libellé crédible.

**Ce qui tranche, c'est la progression par grade** — 54 lignes relevées :

| | grade 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 2144 Châtiment Forcé, `diceSide` | 60 | 80 | 100 | 120 | 140 | 200 |
| 2144, `value` | 5 | 5 | 5 | 5 | 5 | 5 |
| 26306 Châtiment (O2), `diceSide` | 100 | 200 | 300 | 400 | 500 | — |
| 26306, `value` | 2 | 2 | 2 | 2 | 2 | — |

**`value` est constant d'un grade à l'autre ; `diceSide` grandit.** C'est la signature d'un
montant fixe par déclenchement sous un plafond qui s'améliore avec le grade — et l'inverse exact
de ce qu'on attendrait d'une durée, qui vit déjà dans son propre champ (`duration` = 5, invariable
lui aussi, et **différent** de `value` sur 3055, 3397, 26306, 429…). Le libellé « tour(s) » est un
gabarit approximatif d'Ankama, pas une spécification.

**Piste écartée au passage** : `maxStack` = `value` sur le sort 23673 (63 et 63) laissait croire
que `value` comptait des charges. Vérifié sur les 54 lignes : **la coïncidence ne se produit qu'une
fois.** Ce n'est pas ça.

#### Ce que le branchement fait, et ce qu'il refuse de faire

Un seul compteur qui s'incrémente, **pas une pile de petits buffs** : `Fighter.AddBuff` applique
le `maxStack` du niveau (5 sur le 26311, 3 sur le 26306), donc une pile se serait auto-évincée à
10 points de Puissance, très loin du plafond de 100 que la donnée annonce.

**`diceNum = 407` est refusé, pas écrit dans le vide.** Sa description est « (PV rendus) » et son
champ `characteristic` vaut 0 : ce n'est pas une statistique, aucune `CharacteristicEnum` ne lui
correspond, aucun lecteur n'existe. 6 occurrences (Rafraîchissement, Cognedur, Châtiment trouble,
Châtiment Vivifiant) ignorées avec un avertissement. C'est la règle « jamais d'effet inerte »
appliquée à l'envers : mieux vaut un refus visible qu'une écriture sans effet.

**L'effet frère 672 n'est PAS branché**, et c'est délibéré. Sa donnée a deux trous : « % de la vie
de l'attaquant » ne dit pas *quelle* vie (courante ou maximale), et les sorts porteurs annoncent
une modulation — « plus la vie du Sacrieur est proche de **la moitié** de son total, plus les
dommages sont importants » — dont **la courbe n'existe nulle part**. À plat, ça donnerait des
dégâts faux, pas approximatifs.

#### Ce qui reste ouvert

- **La sémantique de `duration`** : le châtiment entier vit N tours, ou chaque incrément vit N
  tours et décroît séparément ? Sans conséquence pour Osatopia (`duration = -1`), déterminant pour
  les Châtiments du Dopeul.
- **Les occurrences en déclencheur « I »** (le 788 du sort 26306 est instantané) : un châtiment
  sans événement de dommages reçoit un montant, pas une accumulation. Convertir « I » en « D »
  aurait été inventer un déclencheur.
- **La portée du plafond** : le compteur est indexé par (lanceur, effet, cible), donc deux sorts
  de châtiment visant la même caractéristique s'accumulent séparément. La donnée ne dit pas si
  Ankama les fusionne.

#### Comment le prouver

`.spell 4177` (« Châtiment éternel » : durée -1, plafond 100, pas de 5), puis un combat contre un
groupe qui frappe. Trois observations, et **seule la troisième prouve quelque chose** :

1. une ligne de buff apparaît après le premier coup encaissé (le poseur marche) ;
2. elle passe à 10 puis 15, et **cesse de bouger à 100** malgré les coups suivants (le plafond
   porte bien sur le cumul) ;
3. **les dégâts d'un même sort augmentent.** C'est le seul test du LECTEUR — un buff qui grossit
   sans que les dégâts suivent, c'est exactement l'effet inerte que la règle interdit.

Contrôle négatif : `.spell 8371` (`diceNum = 407`) doit produire **un** message d'avertissement et
aucun bonus.

Serveur : démarrage sans une seule exception, et `/OneAirAudit/porteurs?effet=788` répond
désormais `"lecteur": true`.

#### ✅ La moitié « écriture » est PROUVÉE en jeu (16 août)

`osatopia-robot combat preuves … 180 40894464 "@4177"` — quatre coups encaissés, quatre
déclenchements :

```
    sort 4177 (niv. 2) lancé
    bonus annoncé : combattant 27 effet 788 delta +5
    bonus annoncé : combattant 27 effet 788 delta +5
    bonus annoncé : combattant 27 effet 788 delta +5
    bonus annoncé : combattant 27 effet 788 delta +5
```

**`+5` est exactement le `value` du sort 4177**, et il tombe une fois par coup reçu. La lecture
forfaitaire (« montant par déclenchement ») est donc confirmée **par le jeu**, et l'hypothèse
concurrente — `value` serait une durée, d'après le libellé « Châtiment de #2 sur #3 tour(s) » —
est écartée pour de bon : une durée ne se ré-annoncerait pas à chaque coup.

**Ce qui reste à prouver, et c'est la moitié qui compte** : que ces +5 fassent réellement monter
les dégâts. Un bonus annoncé n'est pas un bonus appliqué — c'est la distinction qui a révélé la
moitié des bugs de ce projet. Il faut relever les dégâts d'un même sort avant et après, et voir le
plafond de 100 arrêter la montée.

**Le banc d'essai est en place** : compte `preuves` (rôle 5, personnage niveau 150, sort 4177
appris) et un second exemplaire du robot dans `runtime/robot-preuves`, pour ne pas se disputer le
binaire avec une campagne en cours. Les noms de personnages **ne sont pas uniques** en base — deux
`[Robotix]` coexistent sur deux comptes —, donc les deux bancs ne se marchent pas dessus.

**Le robot sait désormais jouer une SÉQUENCE** — indispensable ici, puisqu'un bonus ne se prouve
qu'en comparant le même sort avant et après, **dans le même combat** (mêmes PA, même terrain, même
tirage) :

```
osatopia-robot combat preuves … "26117,@4177,26117,0,26117"
```

Un sort par tour, séparés par des virgules, chacun gardant son préfixe de visée
(`@` sur soi, `~` sur une case libre, rien = l'ennemi le plus proche) ; `0` est un tour de pause,
pour les sorts à intervalle de relance. Vérifié en jeu : la séquence se déroule bien dans l'ordre,
avec la bonne visée à chaque tour.

**Ce qui bloque encore la mesure**, et c'est l'instrument, pas le serveur : **aucun des sorts du
témoin ne pose de dégâts mesurables**. Son kit de Sadida est
`26116 Poison de Proximité` (Debuff), `26117 Tremblement` (Agressive), `26118 Racine Empoisonnée`
(Debuff), `26122 Manipulation Poupesque` (None), `26125 Intoxication` (Agressive). Les deux
agressifs partent — le journal montre le lancer — et **n'infligent rien** : `dont infligés : 0` sur
six tours. Poison et Intoxication sont des dégâts **différés** (ils tombent au tour suivant, hors
de la fenêtre où le contrôle les rattache au sort mesuré) ; Tremblement est une **zone**, dont
l'impact dépend de qui s'y trouve.

**Le sort emprunté est trouvé** : **« Javeline » (272)** — effet 100 (dommages Neutre), dés 11-15,
**un seul effet**, zone `P1` monocible, déclencheur immédiat, 4 PA, portée 8. Choisi sur trois
critères mesurés, pas au jugé : un seul effet (pas de poison qui brouille), immédiat (pas de
report au tour suivant), monocible (pas de zone). Et les dommages Neutre sont portés par la
**Force**, qui est précisément ce que le 4177 fait monter — le signal attendu est un doublement,
loin devant le bruit des dés.

**Et le contrôle ne mesure toujours rien. Deux défauts trouvés et corrigés, un troisième ouvert —
tous côté instrument, aucun côté serveur.**

**① Un mort restait une cible.** `m_combattants` retenait la position de tous les combattants vus,
**morts compris**, et « l'adversaire le plus proche » désignait donc un cadavre, tour après tour.
Le serveur refusait chaque lancer **sans message** — indiscernable d'un sort non implémenté. La
trace le montrait pourtant : trois `lancement … sur la cellule 131` d'affilée, aucun acquitté.
**Corrigé** (`m_mortsEnCombat`, exclu du ciblage), et la correction se voit : le robot vise
désormais trois cellules différentes au lieu de marteler la même.

**② J'avais choisi un sort que le serveur ne pouvait pas accepter.** « Javeline » porte
`minRange = 2` **et** `castTestLos = true`. Or le robot vise l'ennemi **le plus proche**, donc
souvent collé — sous la portée minimale. Ma requête de sélection filtrait la portée maximale, les
PA, le nombre d'effets et la zone… et **ni la portée minimale ni la ligne de vue**. Le refus était
juste ; c'est le sort qui était mal choisi.

> **La règle à retenir pour choisir un sort d'épreuve** : un seul effet, immédiat, zone `P1`,
> **`minRange = 0`**, **`castTestLos = false`**, et peu coûteux en PA. Quatorze sorts du client
> remplissent tout cela — dont **12271 « Métaplasme »** (dés 19-26, 1 PA) et **16288 « Foène »**.
> Vérifié en jeu : Métaplasme **est accepté** là où Javeline était refusée.

**③ Les sorts « sans contrainte » que j'avais trouvés sont des SOUS-SORTS.** Métaplasme (12271) et
Foène (16288) portent une **portée 63** — la signature d'un sous-sort, exactement comme la portée
`0-0` déjà documentée. Un joueur peut les lancer, **le serveur acquitte**, et l'effet ne se résout
sur personne : leur ciblage est piloté par le sort parent qui les déclenche. Cinq lancers
acquittés, **zéro ligne de dégât dont nous soyons la source**.

Mon filtre de sélection ne regardait ni la portée minimale, ni la ligne de vue, ni le masque de
cible, ni le caractère de sous-sort. En les ajoutant tous, **un seul sort du client survit**
(4780 « Tournoyade ») — et il ne mesure rien non plus.

**④ Et il existe déjà un instrument qui, lui, mesure les dégâts.** `Degats.cs` (mode `degats`,
contrôle M5) est validé depuis longtemps. Je réinventais ce qu'il fait déjà, et moins bien. Il
apporte les deux choses qui me manquaient :

- **un sort d'épreuve qui fonctionne vraiment** — « Ronce » (13516) au grade 3, jet lu dans les
  données ;
- **une méthode qui annule les inconnues.** Comparer un coup à une valeur théorique demanderait de
  deviner la résistance de la cible et ses bonus fixes — on trouverait toujours un jeu de valeurs
  qui « colle ». Le résultat étant **affine en Force**, `D(F) = a·F + b`, des **pas de Force égaux
  doivent produire des pas de dégâts égaux**, quels que soient `b` et la résistance. Une
  prédiction sans aucun paramètre libre, impossible à faire coller après coup.

**C'est la bonne forme pour le Châtiment**, et elle tombe juste : le 788 ajoute **+5 de Force par
coup reçu**, donc des pas rigoureusement égaux. Trois coups encaissés doivent produire trois
incréments de dégâts identiques. Il n'y a même pas besoin de connaître la résistance des monstres.

⚠️ **Un piège que `Degats.cs` documente et qu'il ne faudra pas retrouver à la dure** : `FighterStats`
est un **clone** des statistiques, pris au début du combat. Poser la Force par une commande **en
plein combat** ne toucherait que le personnage hors combat — on mesurerait trois fois la même
valeur en croyant en mesurer trois différentes. Le Châtiment, lui, passe par le chemin des buffs,
qui agit sur le clone : c'est justement ce qui rend la mesure possible **pendant** le combat.

**Une hypothèse fausse, retirée.** J'avais écrit que l'attribution était en cause parce que la
trace portait `sortMesuréAnnoncé=False`. Relecture : cette ligne concernait un coup **reçu**
(`source -1, cible 27`), où ce drapeau vaut faux à juste titre. Elle ne prouvait rien. À ne pas
réintroduire sans une trace où le drapeau est faux sur un coup dont **nous** sommes la source.

**C'est la règle du projet appliquée à la lettre** : vingt instruments ont menti dans ce projet,
presque tous écrits par nous. Ici l'instrument ne ment même pas — **il se tait**, et un zéro qui
se tait ressemble exactement à un effet qui ne marche pas.

---

### ALT-038 · **L'authentification locale renvoyait les clients sur la PRODUCTION de Gueks** — corrigé
**Domaine** `infrastructure / configuration` · **Sévérité** `bloquant` · **Source** « dis-moi si tu me vois » · **Statut** `corrigé, vérifié`

Découvert parce que Nykaro s'est annoncé connecté et que **je ne le voyais pas** : zéro ligne dans
`online_clients`, aucune connexion dans le journal du World depuis dix minutes.

```
.env                 SERVER_HOST = 127.0.0.1        ← local, comme prévu
world_servers.Host   IP-DU-SERVEUR:15556            ← la VM de PRODUCTION de Gueks
```

**L'authentification tourne bien en local, et elle renvoie le client ailleurs.** Le flux Dofus se
fait en deux temps : le client s'authentifie auprès de l'Auth, qui lui répond « le monde est à
telle adresse ». Cette adresse vit dans `giny_auth.world_servers`, **pas** dans `.env` — et le
rapatriement du 12 août avait adapté le second sans toucher au premier.

**Conséquence, et elle est grave sur deux plans :**

1. **Tout essai dans le vrai client mesurait le serveur de Gueks**, pas le nôtre. Un test qui
   répond juste sur la mauvaise machine est pire qu'un test qui échoue.
2. **Ça contredisait frontalement le garde-fou le plus strict du projet** — « ne jamais toucher à
   la VM de Gueks, c'est sa production, avec ses joueurs ». Le garde-fou tenait pour nos scripts et
   nos commandes ; il ne tenait pas pour un simple lancement du client.

**Pourquoi personne ne l'avait vu** : le robot **court-circuite** cette adresse et se connecte
directement en `127.0.0.1:15556`. Toute la campagne d'essais passait donc à côté du défaut — la
trace le disait pourtant à chaque connexion, à qui la lisait :

```
  authentifié : preuves
  monde 291  IP-DU-SERVEUR:15556      ← annoncé
  [world] connecté à 127.0.0.1:15556  ← ce que le robot fait vraiment
```

Deux lignes qui se contredisent, imprimées côte à côte depuis le début.

**Corrigé** par `UPDATE world_servers SET Host = '127.0.0.1' WHERE Id = 291`, puis recréation du
seul service `auth`. Vérifié : le robot lit désormais `monde 291 127.0.0.1:15556`.

**Règle à retenir** : l'adresse que le client reçoit ne se lit pas dans `.env`, elle se lit **en
base**. À vérifier après tout rapatriement, et à ne pas déduire du fichier de configuration.

#### Et ce n'était pas un endroit, mais TROIS

Dès que Nykaro a lancé le vrai client, deux autres pointages vers la VM sont sortis :

| Où | Valeur trouvée | Effet |
|---|---|---|
| `giny_auth.world_servers.Host` | `IP-DU-SERVEUR:15556` | le client était renvoyé sur le World de Gueks |
| `client/build/OneAir-Windows/config.xml` → `connection.host` | `OneAir:IP-DU-SERVEUR:15555` | il s'authentifiait chez Gueks |
| l'URL gravée dans `OneAir.exe` (le launcher) | `http://IP-DU-SERVEUR:80` | **404** — le launcher refuse de démarrer |

Les deux premiers sont corrigés (`127.0.0.1`). **Le troisième ne peut pas l'être sans reconstruire
le client** : cette adresse est gravée dans l'exécutable du launcher (`PUBLIC_WEB_URL`), c'est la
seule qui le soit, et il s'en sert pour aller chercher son manifeste de mise à jour.

**Contournement** : `JOUER-EN-LOCAL.bat` à côté du client, plus un raccourci sur le bureau. Il
lance `Dofus.exe` **directement**, sans passer par le launcher et **sans les arguments Zaap** — le
client affiche donc son propre écran de connexion, ce qui est précisément ce qu'on veut pour
tester à la main. `config.xml` porte déjà l'adresse locale, l'ancienne version est gardée en
`config.xml.avant-local`.

**La signature n'est pas un obstacle** : `config.template.xml` porte un
`connection.host.signature` rempli, mais le `config.xml` produit par le launcher le laisse
**vide**. Un hôte sans signature est donc accepté — vérifié sur le fichier que le launcher a
lui-même écrit.

**À faire proprement quand le client sera reconstruit** : mettre `PUBLIC_WEB_URL` sur l'hôte local
dans `.env` avant `./client/build.sh windows`, et le contournement disparaîtra de lui-même.

---

### ALT-040 · La Provocation (effet 1072) — **PROUVÉE EN JEU le 17 août**
**Domaine** `combat / IA` · **Sévérité** `majeur` · **Source** `ALT-034` · **Statut** ✅ `prouvé en jeu`

Le seul effet de la liste qui se prouve **sans mesurer un dégât** : il change une décision
d'intelligence artificielle. Lecteurs posés le 16 août à deux endroits —
`CastOnEnemyAction.GetEfficiency` (+100 pour le provocateur, contre +10 aux règles ordinaires)
et `MoveToTarget.Apply` (marcher vers le provocateur plutôt que vers le plus proche).

**La preuve** — combat joué par Nykaro aux Champs d'Astrub, `[Sacritest]` + Élémort (7548), seul
porteur d'Osatopia 2 via « Ondulation » (27231). Journal des dégâts, cible du Pissenlit -1 :

| Tour | Sa cible |
|---|---|
| 3, 4, 5, 6 | `[Sacritest]` — quatre tours de témoin |
| 6 | ← Ondulation lancée sur lui |
| **7, 8** | **Élémort** — les 2 tours du buff, conformes à la donnée |
| 9 | `[Sacritest]` — expiration propre |

Nykaro a vu le déplacement à l'écran — ce que le journal ne montre pas. La provocation a vaincu
la proximité (le personnage était resté sa cible préférée pendant quatre tours), a tenu
exactement sa durée, et s'est éteinte sans reliquat.

⚠️ Piège de perception, à garder pour les prochains tests : « 2 tours » se comptent **à partir
du tour suivant** — le monstre a déjà joué quand l'Altéré le provoque. Un observateur qui
s'attend à « le tour du lancer + le suivant » conclut à tort que le buff s'éteint trop tôt.

Au passage, un défaut d'outillage corrigé : le robot ne savait pas **libérer un emplacement**
d'équipe pleine (6/6) — l'EQUIP échouait en silence et la garde d'ALT-020 refusait l'invocation.
`AltereDegats.cs` déséquipe désormais le premier Altéré non concerné, par le même message que le
panneau du client (action 2, UNEQUIP).

### ALT-041 · « Les dégâts subis soignent » (effet 1164) — **PROUVÉ EN JEU le 17 août**
**Domaine** `combat / effets` · **Sévérité** `majeur` · **Source** `ALT-034` · **Statut** ✅ `prouvé en jeu`

Lecteur : `Fighter.OneAirSoignerLesDommagesSubis`, appelé depuis `InflictDamage` après le retrait
effectif des PV — on soigne un pourcentage de la perte RÉELLE, pas des dégâts annoncés.

**Porteur jouable** : « Transposition Vitalesque » (26320), sort de classe du **Sacrieur** —
coûte 10 % de vitalité au lanceur, soigne les Altérés (état 4494) de 10 %, et pose sur eux
« les dégâts subis soignent de **30 %** » pendant 1 tour.

**La preuve** — combat de Nykaro, arithmétique du journal des dégâts sur Tapipou, au point près :

| Coup encaissé | PV après le coup | Soin intercalé | Attendu (30 %) |
|---|---|---|---|
| 17 | 773 | +5 | ⌊17 × 0,3⌋ = 5 ✓ |
| 35 | 743 (= 773 − 17 + 5 − 35 + 10… la chaîne tombe juste) | +10 | ⌊35 × 0,3⌋ = 10 ✓ |
| 24 | 729 | — | — |

Le journal écrit la vie APRÈS la perte et AVANT le soin déclenché : le soin du coup N se lit
dans la vie du coup N+1. Deux coups consécutifs vérifiés exactement — pas de coïncidence
possible. Soins verts vus à l'écran par Nykaro.

**Observation mise de côté (pas une fiche)** : Élémort (7548) se blesse lui-même à chaque lancer
de 27229/27230 (~30 PV sur 10 700). Mécanique de sacrifice probable — à confronter à la donnée
avant d'en dire plus.

### ALT-042 · Les six modificateurs de sort — **branchés, et volontairement NON mesurés**
**Domaine** `combat / effets` · **Sévérité** `mineur` · **Source** `ALT-034` · **Statut** ✅ `clos — hors périmètre Osatopia`

Les lecteurs de `283` (dommages fixes du sort), `284` (bonus de soin), `287` (coup critique),
`314` (cases occupées), `1035` (intervalle de relance) et `2906` (portée minimale) ont été posés
le 16 août. Le chantier prévoyait de les prouver en jeu — **il est clos sans mesure, et c'est le
bon résultat.**

**Aucun des six n'a le moindre porteur dans Osatopia 2.** Vérifié par deux sources indépendantes,
qui concordent : l'API d'audit (`/OneAirAudit/porteurs?effet=N`, la base telle que le serveur la
lit) et les fichiers d'import du client (`o2/*.json`). Zéro porteur dans la plage 26000-28999,
des deux côtés.

Leurs seuls porteurs sont des sorts de classe **2.68** — « Molch », « Gro'Molch », « Ossature
solide », « Fulmisoin », « Soin Fulminant », « Visé critique », « Folie », « Retardement »,
« Lance Immortelle »… Or le kit d'Osatopia 2 **remplace intégralement** le kit vanilla
(`OneAirBreedSpells`) : aucun joueur de ce serveur ne possède ces sorts, et les monstres croisés
au banc en lancent d'autres (4257, 8563, 10214…).

Mesurer ces six effets reviendrait donc à mesurer du contenu que personne ne peut déclencher.
C'est exactement l'erreur documentée le 16 août — *« j'ai classé les effets manquants par nombre
brut d'occurrences et lancé un chantier de 61 occurrences qui ne touche pas Osatopia 2 »*. La
règle tient : **filtrer sur 26000-28999 avant de prioriser**, et la vérifier sur les DEUX sources.

Les lecteurs restent en place : ils ne coûtent rien, ils sont justes, et ils serviront le jour où
Osatopia 1 (dormant) ou un contenu maison utilisera ces effets. Ce qui est refusé, c'est la
dépense de mesure, pas le code.

### ALT-043 · L'ultime de l'Osamodas était injouable — **CORRIGÉ ET PROUVÉ EN JEU le 17 août**
**Domaine** `combat / sorts de classe` · **Sévérité** `majeur` · **Source** `test joueur 17 août` · **Statut** ✅ `corrigé et prouvé en jeu`

#### ⚠️ LE VRAI BUG N'ÉTAIT PAS LA DONNÉE : **un mourant effaçait son propre legs**

Le sort manquant n'était que la moitié du problème. Une fois `27662` importé et armé, la
chaîne s'exécutait **de bout en bout** — les sondes le montrent, six maillons, la mort de
l'Altéré remonte jusqu'au dresseur — et l'état 5012 était **bel et bien posé** :

```
[OneAir/Ultime] 792  depuis [Osatemoin] : grade 2 → [Osatemoin]
[OneAir/Ultime] 1160 depuis [Osatemoin] : grade 3 → Tapipou
[OneAir/Ultime] 792  depuis [Osatemoin] : grade 4 → Tapipou
[OneAir/Ultime] 792  depuis Tapipou     : grade 5 → Tapipou      ← la mort déclenche
[OneAir/Ultime] 1160 depuis Tapipou     : grade 6 → [Osatemoin]  ← ça remonte
[OneAir/Ultime] 950  : pose de l'état 5012 par Tapipou sur [Osatemoin]
```

**Et l'état disparaissait aussitôt.** `.buffs` ne le montrait jamais. La cause est dans
`Fighter.Die()`, et c'est un défaut de Giny, pas d'Ankama :

```csharp
TriggerBuffs(OnDeath, token);   // le mourant pose son legs
Alive = false;
KillAllSummons();
RemoveAllCastedBuffs();          // ← efface TOUT ce dont il est la source
```

`RemoveAllCastedBuffs` balaie tous les combattants et retire chaque buff dont la source est le
mort. Le legs vient précisément de lui : il est la **première victime du nettoyage**, deux lignes
après avoir été créé.

**Portée du défaut, bien au-delà de l'Osamodas** : sur ce serveur, **aucun effet à déclencheur
`X` (OnDeath) ne pouvait rien laisser à qui que ce soit.** L'ultime n'était que le premier
endroit où ça se voyait — parce qu'il en dépend entièrement.

**Le correctif** (`Fighter.Die`, `OneAirRetirerBuffsPoses`) : relever les buffs du mourant
**avant** le déclenchement, et ne retirer que ceux-là. Le nettoyage garde son sens — un mort ne
porte plus personne — mais il ne peut plus annuler ce qu'il vient de léguer.

**Prouvé en jeu** par Nykaro, le 17 août : l'ultime se déverrouille après la mort de l'Altéré et
le ressuscite. « ça fonctionne nickel ».

#### Ce qui a mené jusque-là

**Le symptôme**, signalé par Nykaro en jeu : « Laisse Spirituelle » (27644), l'ultime de l'Osamodas,
reste **grisé** dans la barre de sorts. Assez de PA (8), portée respectée, tour tardif, **et un
Altéré bel et bien mort** — le sort refuse quand même. Refus purement client, aucune trace
serveur.

**La cause**, dans les d2o du client : le sort porte
`statesCriterion = 'HS!4378&HS!2767&HS!3076&HS=5012'`. Il **exige l'état 5012**, dont le nom dit
tout : **« Laisse Spirituelle : Altéré mort »**.

Cet état n'est posé par **personne** chez nous. Balayage des 43 072 niveaux de sort du client :
un seul poseur, le sort **27662**, et il n'est dans **aucun** de nos imports.

#### La chaîne d'Ankama, entièrement lisible dans la donnée

`27662` est une machine à états déguisée en grades — le même schéma que le Châtiment du Sacrieur
(`ALT-035`) :

| Grade | Cible | Déclencheur | Action |
|---|---|---|---|
| 1 | le lanceur (`C`) | `CI` — à chaque invocation | lance le grade 2 |
| 2 | l'Altéré qui vient de sortir (`i,u,E3372`) | instantané | lance le grade 3 |
| 3 | idem | instantané | lance le grade 4 |
| 4 | lui-même (`C`) | **`X` — à la mort** | lance le grade 5 |
| 5 | son invocateur (`h,P`) | instantané | lance le grade 6 |
| 6 | l'invocateur | instantané | **pose l'état 5012** (+ effet 406 de nettoyage) |

Le déclencheur `X` est déjà compris par le moteur (`Effect.cs` → `TriggerTypeEnum.OnDeath`).
L'état 5012 est déjà en base. **Tout existe sauf le sort.**

#### Ce qui bloque, et pourquoi je n'ai rien implémenté

**Aucune donnée ne dit qui arme le grade 1.** Vérifié : zéro référence à 27662 dans
`SpellLevels.d2o` (hors ses propres grades), zéro dans `CustomModeBreedSpells.d2o`, zéro dans
`Modsters.d2o`. Il n'apparaît que dans `Spells.d2o`, comme une entrée isolée. **Ankama le lance
depuis son code serveur**, exactement comme nous lançons les passifs de classe — et ce code, on
ne l'a pas.

La signature du grade 1 (`cible C`, `durée -1`, déclencheur `CI`) est **celle d'un passif de
début de combat**, et c'est le seul montage qui fait fonctionner la chaîne. Mais il n'est pas
dans le kit Osamodas (`{ 2, BreedSpells(27631, { 27631, 27641, 27642, 27643, 27644 }) }`) : ce
serait donc un **second passif caché**, décision de jeu que la donnée ne signe pas.

**À trancher :** l'armer au début de chaque combat pour tout Osamodas (le seul montage cohérent),
ou attendre confirmation de Gueks. Le reste — import de 27662, ses six grades — est mécanique et
sans risque.

### ALT-044 · Les monstres ignoraient les Altérés et fonçaient sur le dresseur — **corrigé**
**Domaine** `combat / IA` · **Sévérité** `majeur` · **Source** `test joueur 17 août` · **Statut** ✅ `corrigé` · ⚠️ `équilibrage à confirmer par Nykaro`

**Le symptôme**, signalé en jeu : « il focus mon perso au lieu des Altérés ». Nykaro se plaçait à
l'autre bout du terrain, son Altéré collé aux monstres — et le groupe entier venait quand même
le chercher, lui.

**La cause**, dans `CastOnEnemyAction.GetEfficiency` — une heuristique de Giny, pas une donnée
d'Ankama :

```csharp
double value = -distance;                        // la proximité vaut 1 point par case
if (cible != null && !cible.IsSummoned() && …)
    value += 10;                                 // ← bonus « ce n'est pas une invocation »
```

Sur un Dofus classique, préférer le joueur à ses invocations est sain. **Sur Osatopia c'est à
l'envers** : le joueur est un dresseur — 105 sorts de classe, **un seul** à dégâts directs. Il ne
se bat pas, ses Altérés le font. Cette règle envoyait donc tous les monstres sur le seul
combattant incapable de riposter, et faisait ignorer ceux dont c'est le rôle de tenir la ligne.

Et elle pesait lourd : la distance ne valant qu'un point par case, il fallait être à **plus de
dix cases** de plus que son Altéré pour que les monstres le regardent. En pratique, jamais.

**Le correctif** : la ligne est retirée, la proximité décide seule. Le déplacement
(`MoveToTarget`) suivait déjà le plus proche — c'était bien le choix de cible qui faussait tout.
La provocation (`ALT-040`, +100) garde tout son poids.

⚠️ **C'est un choix d'équilibrage, pris sur la demande explicite de Nykaro** (« faudra régler ça
pour que les mobs focus bien le plus près »). Conséquences à surveiller : les Altérés encaissent
à la place du joueur — leur rôle — donc ils **meurent plus souvent**. Rétablir le bonus est une
ligne, le raisonnement complet est dans le code.

### ALT-045 · 3 074 PNJ posés au centre de leur carte — **corrigé et déployé**
**Domaine** `Npcs / monde` · **Sévérité** `majeur` (visuel, dès les premières minutes) · **Source** Nykaro, 23 août : « ils sont tous mal placés » · **Statut** ✅ `corrigé, vu en jeu, déployé sur la VM le 23 août`

**Le symptôme** : sur la Route des âmes `[2,-3]`, Pipelette, Jonquille et Fée Risette empilées
sur un rocher ; partout, des PNJ en tas au milieu de la route.

**La cause est à moi, et elle date du 2.68.** La donnée d'Ankama (`Subareas.d2o`, champ `npcs`)
ne porte que `[idPNJ, idCarte]` — **jamais la case**. Vérifié dans le `SubAreas.d2o` du client
2.69 : `npcs: [[164, 87821825], …]`, deux nombres. Quand j'ai « restauré » les PNJ manquants
sur le 2.68 (`DOF-083`), `/OneAirAudit/pnj-manquants` choisissait *la case marchable la plus
proche du centre (279)*. Puis le 12 août j'ai importé ces poses telles quelles (`ALT-007`).
Mesuré : **563 PNJ sur la case 279**, 255 sur la 265, 183 sur la 293.

**Ce qui a été cherché** (une matinée) : DofusDB (API + 20 endpoints sondés : rien de
positionnel), Perplexity (rien de précis), 15 dépôts GitHub d'émulateurs. Presque tous vides
côté PNJ — Stump 2.71 a la table mais **0 ligne**, Giny 2.68 en a 70, Jondo (Dofus 3) 53.
Trois sources utiles : **Inquisition 2.51** (424 poses), **Sunshine 2.3.7** (1 165, mais
cartes anciennes), Symbioz 2.38 (158). Croisées sur la clé *(PNJ, carte)* : **225 vraies
cases**, 7 rejetées après validation contre la carte actuelle (décodage du blob `maps.Cells`,
protobuf : case entourée de bloqué = carte redessinée depuis), **217 appliquées**.

**Pour les 2 856 autres, aucune donnée n'existe nulle part.** Deux options écartées : supprimer
(retour au monde vide de Gueks) et laisser. Retenu, sur décision de Nykaro : un **placement
provisoire plausible**, calculé et non deviné — adossé à un décor (2 voisins bloqués), dans la
zone marchable principale, loin des bords et des changements de carte, à ≥ 4 cases des autres
PNJ, orienté face caméra. **Ce n'est pas la position d'Ankama**, et c'est écrit partout où ça
compte.

⚠️ **Le premier jet avait un biais que seule la mesure a montré** : à score égal, le tri
retenait la case au plus grand numéro — 97 PNJ en case 498, en bas de l'écran. Corrigé : à
score égal, la plus proche du centre.

**Vu en jeu par Nykaro le 23 août** : Route des âmes, Village d'Amakna, Cimetière, banque de Sufokia,
Forêt Sombre — **bon**. Une faute : à la banque d'Astrub, le placement provisoire avait collé Essiac
d'Engrape derrière le comptoir, à côté des deux Banquiers (Inquisition 2.51 en a bien deux, cases
288 et 244). Al Etsop et Essiac sont des PNJ de mon import (2836, 2837), pas de Gueks comme je
l'avais écrit le 18 août. Puis Nykaro a produit une capture de référence du vrai jeu : **un seul Banquier**, Al Etsop assis au
bureau devant le coffre-fort, et un chat (Essiac) qu'il ne veut pas. Fait par le robot admin, sans
coupure : Banquier 46 retiré (le seul doublon de banquier du jeu, `BUG-048` enfin tranché), Al
Etsop en 317 face sud-ouest, épinglé, Essiac retiré — 0 action orpheline. **Banque d'Astrub = 2 PNJ**,
état confirmé après un redémarrage du World (5 poses épinglées chargées). Les deux
sont **hors du lot VM** ; à refaire là-bas en jeu après le lot : `.rmnpc 46`, puis `.npclist` pour
lire les numéros d'Al Etsop et d'Essiac (différents sur la VM) et `.mvnpccell` / `.rmnpc`.

**Outil né ici** : le mode `commande` du robot prend une carte en dernier argument et la réclame
au serveur avant d'envoyer — sans ça, `.npclist` et `.mvnpccell` répondent « Carte inconnue. »
(`Character.Map` n'existe qu'après `OnEnterMap`). `osatopia-robot.exe commande robotix <mdp>
".npclist" Robotix 192415750`.

**État** : 3 073 poses déplacées en local, trois redémarrages, 0 exception, 3 442 poses (les
deux de la banque retirées). **Vu en jeu sur sept cartes** ; les PNJ déplacés parlent (robot,
messages 10763 et 318) — cartes à contrôler : Route des âmes `[2,-3]`, Cimetière
d'Amakna `[10,16]`, banque de Sufokia `[14,25]`, et une carte de ville au hasard.

**✅ DÉPLOYÉ SUR LA VM le 23 août, 15 h 24** — `transfert/pnj-cellules/deployer-pnj-cellules.sh`,
par clé naturelle *(PNJ, carte, ancienne case)*, en deux temps (52 anciennes cases réoccupées par
un voisin du même modèle), rejoué à blanc avant sans divergence. Résultat : 3 055 poses déplacées,
case 279 de 562 à 13, 0 case temporaire, 0 doublon, 3 428 poses après boot, 0 exception. Les 11
poses faites à la main sur la VM sont intactes. Banque d'Astrub refaite en jeu par Nykaro (`.rmnpc
46`, `.addnpc 522` → 14188, `.mvnpccell 14188 317`) ; dialogue d'Al Etsop inséré en base, lu au
prochain redémarrage du World.

⚠️ **Le premier lancement s'est fait À VIDE, et le script disait « ✓ SQL appliqué ».** Le lot 2
faisait voyager le SQL en base64 *dans la ligne de commande ssh* ; à 605 Ko, sshd coupe la
connexion (« closed by remote host »), stderr était jeté, et le message de succès était
inconditionnel. Les contrôles d'après (562 toujours en 279) l'ont montré, pas le script. Corrigé :
le fichier part par l'entrée standard, sa taille est vérifiée à l'arrivée, et « appliqué » dépend
du code retour. **Un script de déploiement qui ne relit pas ce qu'il vient d'écrire ment aussi
bien qu'un instrument.** `deployer-base-chez-gueks.sh` a le même défaut latent (fichiers petits
jusqu'ici) — à corriger avant de le réutiliser sur un gros lot.

**La leçon** : « on n'implémente jamais ce que les données ne spécifient pas » vaut aussi pour
une *case*. La restauration de 2.68 inventait une position sans le dire ; elle aurait dû
l'écrire noir sur blanc comme provisoire. Cette fiche le fait.

### ALT-046 · Le trousseau de clefs n'existait pas — **construit, prouvé, vu en jeu, déployé sur la VM le 23 août**
**Domaine** `Donjons / objets` · **Sévérité** `majeur` (fonctionnalité attendue par les joueurs) · **Source** Nykaro, 23 août : « debug le trousseau : à la création il pop dans l'inventaire, il fonctionne, cooldown 24 h » · **Statut** ✅ `construit, prouvé par le robot sur deux donjons, vu en jeu par Nykaro, déployé sur la VM le 23 août à 17:45`

**Ce n'était pas un bug mais une absence.** Gueks avait **débranché** le trousseau : sa réplique
« Utiliser le trousseau de clefs » était un simple Teleport sans critère — une entrée gratuite et
illimitée — et il l'a retirée des dialogues seedés (« mécanique Ankama qu'on n'implémente pas »).
Il ne restait qu'une ligne vanilla chez Klasmor (Crypte de Kardorim), toujours gratuite.

**La mécanique officielle** (recherche Perplexity à la demande de Nykaro — changelog 2.31/2.45,
forums JOL et Ankama, guides de donjons) : le trousseau est une **liste de droits d'entrée
virtuels, un par donjon couvert. On n'y ajoute jamais de clef** — ni par double-clic, ni en la
donnant au gardien. Au gardien, « Utiliser le trousseau » consomme le droit du donjon ; avant la
2.45 chaque droit revenait **7 jours après usage**, de la 2.45 à la 2.69 tous les droits se
réinitialisent le **mardi à 7 h**. Les donjons couverts sont ceux dont la clef figure dans les
effets de l'objet — **106 clefs, soit 105 de nos 120 donjons à clef** ; Ankama en exclut
volontairement 15 (Frigost 3 — Nidas, Malléfisk, Phossile, Ekarlatte, Toxoliath, Cour Sombre,
Fraktale, XLII, Vortex — Pounicheur, Ush, Chalœil, Orukam, Imagiro, Aurore Pourpre), qui exigent
toujours une vraie clef. **Ma première version exigeait de donner une clef une fois pour
l'« enregistrer » : c'était inventé.** Nykaro l'a vu tout de suite (« ça fait rien »), la
recherche a tranché, le code a été réaligné.

**Le client 2.69 ne gère rien** : les messages `DungeonKeyRing*` existent dans le protocole mais
aucune classe ne les écoute (décompilation FFDec, classe par classe — l'export complet meurt en
mémoire). L'infobulle n'affiche que les effets que le serveur envoie.

**Ce qui a été construit** (`Managers/Dungeons/OneAirKeyring.cs`, crochets dans `NpcTalkDialog`,
`AbstractItem.GetObjectItem`, `Character.OnConnected`, `WorldServer`) :

| Règle | Comment |
|---|---|
| Dans le sac **dès la création** | `initial_items` (écrit au démarrage) ; les personnages d'avant le reçoivent à la connexion s'ils ne l'ont ni en sac ni en banque |
| « Utiliser le trousseau » ouvre **tout donjon couvert, sans clef**, puis **24 h** de recharge **par donjon** | réplique ajoutée dynamiquement quand le joueur a l'objet ; en recharge, refus avec le temps restant ; `ONEAIR_TROUSSEAU_RECHARGE_HEURES` pour changer (24 par défaut — le modèle « par donjon, après usage », avec la durée choisie par Nykaro) |
| Une **vraie clef ouvre toujours**, recharge ou pas, et elle est consommée | inchangé — c'est ce qui garde leur valeur aux clefs |
| L'ancienne entrée gratuite de Klasmor | retirée de la liste des répliques et interceptée avant le routage vanilla ; « Non. » remis quand le dialogue serait vide |
| Infobulle | construite à l'envoi : une ligne par clef disponible (rendu vanilla, 814), une ligne texte par clef en recharge (« Clef X : dans 17 h 05 »), un total (« 104 clef(s) disponible(s), 1 en recharge ») |
| `.trousseau` (admin) | remet ses donjons à disponible — indispensable pour tester sans attendre 24 h |
| Option non officielle, **éteinte** | `ONEAIR_TROUSSEAU_CLEF_REQUISE=1` : n'ouvre un donjon qu'après y avoir donné une clef une fois (la première version, conservée parce que prouvée) |

**Preuve** — robot, mode `trousseau` (`Trousseau.cs`), sur le **Donjon des Bworks** (dialogue
seedé) et la **Crypte de Kardorim** (dialogue vanilla de Klasmor), avec un personnage **neuf**
(Trousselin, créé par le protocole — trousseau reçu par la création, pas par le rattrapage) et
un ancien (Sacritest) : sans aucune clef, « Utiliser le trousseau » est proposée et fait entrer
en première salle ; l'infobulle rafraîchie porte **104 clefs par nom + le donjon en recharge**
en texte + le total ; seconde tentative → refus « sera disponible dans 24 h », le personnage
reste devant la porte ; une vraie clef donnée pendant la recharge ouvre et **disparaît du sac** ;
`.trousseau` → entrée à nouveau. **7 OK, 0 échec** sur chaque donjon, 0 exception.

**Ce que le robot ne voit pas** : le **rendu de l'infobulle** — les lignes texte passent par
l'effet 990 (« #4 »), utilisé par Giny mais jamais vu à l'écran sur ce serveur. À regarder dans
le vrai client : survoler le trousseau après l'avoir utilisé. Si les lignes texte n'apparaissent
pas, seules les clefs disponibles se liront (effet 814, vanilla) — rien ne casse.

**Déploiement — fait le 23 août à 17:45**, après le « c'est bon ça marche » de Nykaro dans le vrai client. **Par greffe, pas par copie** (`transfert/trousseau/greffe-vm.py`) : d'autres sessions travaillent directement sur la VM et `Character.cs` y porte une correction absente en local — chaque fichier existant est modifié par ancrage unique, tout-ou-rien, avec sauvegarde. Sauvegarde de base `manual-20260823-164526.sql.gz`, compilation OK, World recréé, **0 exception**, ligne « prêt — 105 donjons couverts », table `dungeon_keyring` créée, trousseau dans `initial_items`. Retour arrière : `bash transfert/trousseau/deployer-trousseau-chez-gueks.sh --retour` ou `RETOUR-ARRIERE-trousseau.txt` sur la VM. Chaque joueur existant reçoit le trousseau à sa prochaine connexion.

**Et le kit de départ (17:58, même jour)** : Nykaro a demandé dans la foulée que la **Panoplie de l'intrépide** (panoplie 150 — amulette, anneau, bottes, Épée Tulante, bouclier, ceinture, cape, chapeau ; niveau 1, « Lié au personnage », 8 Initiative / 8 Vitalité au complet) soit elle aussi dans le sac à la création. `Managers/Items/OneAirStarterKit.cs` tient la liste des objets de départ (trousseau + 8 pièces) et l'écrit dans `initial_items` au démarrage, idempotent. Les objets arrivent dans le sac, à équiper — comme au tutoriel d'Ankama. Prouvé : personnage neuf créé par le robot, **8/8 pièces + trousseau présents** (`T1b`). Déployé par la même greffe (`9/9` objets de départ en base, 0 exception). Les personnages existants ne reçoivent **pas** la panoplie (seulement le trousseau, au rattrapage).

**Deux leçons.** Une mécanique de jeu se cherche **sur le web avant de se deviner** — vingt
secondes de Perplexity contre une heure de code à refaire. Et l'instrument d'abord, encore : le
premier passage du robot donnait deux faux échecs (`AttendreAsync(…, 0)` n'attend 0 seconde et
ne regarde même pas le tampon).

---

### ALT-047 · Le relevé du 31 août : 90 actions non gérées — **dépouillées, corrigées, déployées le 31 août**
**Domaine** `Combat / protocole / objets / PNJ` · **Sévérité** `plantage` (trois exceptions) puis `majeur` et `mineur` · **Source** Nykaro, 31 août : « concentre-toi sur les erreurs de l'onglet non géré » · **Statut** ✅ `9 fichiers corrigés, compilés, déployés sur la VM le 31 août à 13:25 — 0 exception, 221 gestionnaires contre 217`

**Le relevé.** 90 lignes dans `unhandled_log`, du 29 août 15:23 au 31 août 10:46, **toutes venues
de vraies parties** (Saphir, Rick, Zeek, Xeek, Agiro, Rhecks, Rhecksounet, Genpashi, Ipeluro,
Afavu). La base locale, elle, en a zéro : la réplique n'a jamais été jouée.

| Catégorie | Lignes | Sort |
|---|---:|---|
| `item_use` | 28 | ✅ toutes traitées |
| `item_effect` | 24 | ✅ 21 (bruit) taries ; 3 laissées volontairement |
| `net_error` | 14 | ✅ 12 déjà corrigées avant le relevé, 2 corrigées ici |
| `net_message` | 10 | ✅ les 4 messages branchés |
| `spell_effect` | 8 | ⏳ deux mécaniques entières, non bâclées |
| `npc_action` | 3 | ✅ les 3 |
| `interactive_err` | 4 | ⚠️ rendues diagnosticables, cause non tranchée |

---

#### Les trois plantages

**Le combat qui ne démarrait pas.** `FightChallenges.RandomizeChallenges()` tirait un défi au
hasard dans `proposal.Challenges` — et `CollectionsExtensions.Random()` rend `default(T)`,
c'est-à-dire **null**, sur une liste vide. La ligne suivante appelait
`Selected.GetChallengeInformation()` : `NullReferenceException` remontée jusqu'à
`GameFightReadyMessage`, donc **le combat ne se lançait jamais** (Rhecks, 30 août 09:52). Une
proposition est vide quand aucun défi n'est `IsValid()` pour ce combat. Corrigé aux deux
endroits : on saute la proposition, et `OnFightStart` filtre les `null` avant `Initialize()`.

**Le sort qu'une invocation ne connaît pas.** `MonsterFighter.GetSpell` et
`SummonedMonster.GetSpell` indexaient sèchement `Record.SpellRecords[spellId]` →
`KeyNotFoundException` (sort 26101, Saphir, 29 août). Or le contrat de
`Fighter.CastSpell(spellId, cellId)` est déjà « null = je ne sais pas lancer ça » : il suffisait
de le respecter. `TryGetValue`, et null si absent.

**Le métier de niveau 0** — `GetExperienceForLevel(0)`, 12 des 14 `net_error` (sélection de
personnage ×8 et craft ×4) — **était déjà corrigé sur la VM** le 29 août, après les incidents.
Le journal raconte l'histoire, pas le présent : la règle a encore servi.

#### Les quatre messages sans gestionnaire — `Handlers/OneAir/OneAirMissingHandlers.cs` (neuf)

| Message | Le geste | Ce qui se passait | Correctif |
|---|---|---|---|
| `ObjectDropMessage` | jeter un objet | rien (Agiro a réessayé 3×) | retrait d'inventaire, garde-fous de `ObjectDelete` |
| `ExchangeReplayStopMessage` | arrêter une série de crafts | atelier figé sur « en cours » | `ExchangeItemAutoCraftStopedMessage(USER)` |
| `GameCautiousMapMovementRequestMessage` | marche prudente | personnage immobile | confié au trajet normal |
| `MountInformationRequestMessage` | onglet monture | ligne de journal | no-op (montures hors périmètre, cf. BUG-049) |

⚠️ **Point de vigilance** : « jeter » retire désormais vraiment l'objet. Le client 2.69 a deux
gestes distincts (`ObjectDropAction` et `DeleteObjectAction`, deux classes séparées de
`logic.game.roleplay.actions`, vérifié dans le SWF vivant) pour la même charge utile, et Dofus 2
n'a pas d'objets au sol : « jeter » ne peut être qu'un retrait. **À prouver en jeu** — c'est le
seul point du lot qui enlève quelque chose d'un inventaire.

#### Les trois PNJ — `Npc.cs`

Diagnostic en base, pas au jugé : **Tavernier du Ripate** (spawn 9307) et **Tek Abir** (9536)
n'ont qu'une action `TALK` (dialogue Osatopia) et on leur a cliqué « acheter » ; **Jean Balle**
(74) n'a qu'une action `BUYSELL` et on lui a cliqué « parler ». Le repli existait déjà dans un
sens (BUY2 → dialogue, Hairvé Terran) : étendu à `BUYSELL` et au sens inverse (TALK → boutique).
Pas de récursion possible, chaque repli exige que sa cible existe.

#### Les objets — `OneAirItemUses.cs`

**L'effet 193 n'était pas un mystère : il porte l'identifiant d'un AUTRE objet.** Sans nom dans
l'énumération, description vide dans le i18n 2.69 — mais le paramètre parle tout seul, sur les
420 objets porteurs : Œuf de Larve Dorée → Petite Larve Dorée (suiveur), Voile Eidolonique →
Eidolon (roleplay buff), Parchemin de Camouflage → Camouflage, Bonbon → Goût de Bonbon. Toujours
un objet « invisible » de catégorie spéciale, d'où le passage par un objet plutôt qu'un état.

Où lire l'identifiant, selon d'où vient l'effet — les deux cas sont gérés :

| Provenance | Type | Champ |
|---|---|---|
| le template (d2o) | `EffectDice` | `Min` (= `diceNum`) |
| l'objet en inventaire | `EffectInteger` | `Value` — `EffectDice.Generate` a résolu le dé |

Vérifié jusque dans le blob protobuf de la base de prod : objet 7423, effet 193, `Min=7425`.

**Ce qu'on n'a délibérément pas inventé**, avec message clair et objet **non consommé** :

- **Coffres (effet 222)** — 11 lignes. Les 235 coffres ont chacun une `value` différente (1 à
  237) : un numéro de table de butin qui vit chez Ankama. Ni `Pack.d2o` ni aucun autre d2o ne la
  publie. Pour en ouvrir un : un `[ItemUsageHandler]` par GId, comme les coffres des Songes — il
  passe devant celui-ci.
- **Potions de percepteur vanilla** (Splendide 27908, Extraordinaire 27912) — 10 lignes. Le
  percepteur d'Alteria est maison et se pose avec la potion de l'Agent Jeannot (27635). Les
  accepter serait décider qu'elles la valent : décision de jeu, pas correctif — et Saphir en a
  **110** en poche. Une ligne à changer si on tranche autrement (élargir aussi la recherche de
  potion dans `Hire`).
- **Pierres d'âme pleines (effet 628)** — `value` = l'identifiant du monstre capturé, `diceNum`
  son grade. L'ouverture déclenche un combat en jeu officiel : ni le lieu autorisé ni le sort de
  la pierre en cas de fuite ne sont spécifiés nulle part.

#### Le bruit — `ItemEffectsManager.cs`

**L'effet 795, à lui seul, faisait 21 des 90 lignes.** C'est « Arme de chasse » (libellé de la
table `effects`) : un marqueur d'infobulle qui ne donne aucune caractéristique. Il criait à chaque
fois qu'un chasseur équipait son arme → `OneAirSilentEffects`. En revanche **148 « Quelqu'un vous
suit ! » et 2881 « Autopiloté » restent bruyants exprès** : le système de suiveurs n'existe pas,
et cette liste est notre liste de travail.

#### Ce qui reste ouvert

- **Comtoise (3646)** et **Cuivrasse (23092)**, 8 lignes. La donnée donne les chiffres — rotation
  du cadran Xélor (effets 770-775, horaire et contre-horaire, degrés/Pi2/Pi4) ; esquive
  30/60/90/100 % en reculant de 4 cases pour Cuivrasse — mais **pas les règles** (que se passe-t-il
  si le recul est bloqué ?). Deux mécaniques de combat entières, à ouvrir comme un chantier.
- **Les 4 clics sur éléments interactifs.** Les trois branches d'échec de
  `MapInstance.UseInteractive` journalisaient la **même** ligne : impossible de savoir laquelle.
  Elles portent maintenant une `cause=` distincte (`element_absent_de_la_carte`, `joueur_occupe`,
  `usage_refuse`, `no_action_handler`). Ce qui est établi : l'élément 489431 n'est pas sur la carte
  cliquée, et les trois autres (deux téléporteurs, un zaap) **sont bien gérés** — donc c'est
  probablement le joueur « occupé » au moment du clic. La prochaine occurrence tranchera.

#### Les doublons de `interactive_skills` — **33 nettoyés le 31 août**

53 groupes portaient la même carte et le même identifiant. Sur ces 53, **33 étaient des copies
strictement identiques** — dont **10 que seul un saut de ligne parasite dans `Param1` distinguait**
(`TRIM` de MySQL n'enlève pas `CHAR(10)`). Tous des `Teleport`, réinjectés deux fois par des
campagnes successives. Supprimées, en gardant toujours **le plus petit `Id`** : c'est celui que
`GetInteractiveSkill` résout en premier (`FirstOrDefault` sur le conteneur), donc **le comportement
du jeu ne peut pas avoir changé**. 18 788 lignes → 18 755, 0 doublon strict restant.

> ⚠️ **La simulation a rattrapé une erreur, et c'est elle qui compte.** Un premier script
> sélectionnait les lignes à supprimer en joignant sur le seul couple `(MapId, Identifier)` : il
> désignait **65** lignes au lieu de 33, et aurait effacé des téléporteurs aux **destinations
> différentes** (la carte 153092354 porte 18 lignes pour l'élément 489318, avec 17 destinations
> distinctes). La sélection doit porter sur le **groupe complet normalisé**, jamais sur le couple
> carte/identifiant. Le mode simulation de `nettoyer-doublons.sh` est ce qui a évité la casse —
> comme `reparer-sorties.py` l'avait apprise à nos dépens le 30 août.

Sauvegarde `manual-20260831-134519.sql.gz` avant l'opération ; les 33 lignes sont exportées en
clair dans `/opt/oneair/server/backups/interactive_skills-doublons-20260831.sql` (retour arrière :
réinjecter ce fichier). Aucun redémarrage nécessaire — les lignes gardées étaient déjà les lignes
actives.

**Ce qui n'a PAS été touché, et pourquoi :**

- **20 groupes qui diffèrent vraiment** (une destination ou une cellule d'arrivée distincte).
  Choisir laquelle garder est une décision de **contenu** : il faut savoir où mène l'escalier.
  À trancher en jeu, pas au jugé.
- **328 lignes dont `Param1` contient un retour à la ligne** — sans effet aujourd'hui, `int.Parse`
  tolère l'espace de fin. Sale, mais inoffensif : rien touché.

#### La résolution sans la carte — **corrigée et déployée le 31 août à 14:05**

`MapRecord.ReloadMembers` résolvait la compétence d'un élément par
`GetInteractiveSkill(element.Identifier)` — un `FirstOrDefault` **sur le seul identifiant, sans
filtrer la carte**. Or 45 identifiants sont partagés entre plusieurs cartes (76 avant le nettoyage
des doublons). Toutes les cartes concernées recevaient donc **la même** ligne : la première du
conteneur.

**Ce n'est pas théorique.** L'identifiant 503672 existe sur trois cartes — `[-53,16]`, `[-52,17]`,
`[-52,16]` — avec trois destinations distinctes (24118274/215, 24118787/276, 24118786/186). Les
trois recevaient la première : **deux sorties sur trois téléportaient au mauvais endroit.** Idem
pour 504448 (quatre cartes), 511031 (trois), 504155, 504157, 505744-505746, 511464, 511487…

**Le correctif ne peut rien retirer à personne.** Nouvelle surcharge
`GetInteractiveSkill(identifier, mapId)` : elle préfère la ligne de la carte demandée et, à défaut,
**retombe sur l'ancien comportement**. Ce repli n'est pas une facilité, c'est une nécessité : des
éléments fonctionnent aujourd'hui par héritage volontaire — un comptoir d'hôtel des ventes dessiné
à cheval sur deux cartes n'a de ligne que d'un côté (`OneAirMarketplaces` le documente), et les
portes du hub attachent exprès une compétence définie ailleurs (`OneAirHubDoors`). Filtrer sans
repli **leur retirerait leur action**. Un seul parcours du conteneur : le démarrage ne coûte pas
plus cher qu'avant.

**La mesure, journalisée à chaque démarrage** (`[OneAir/Interactifs]`) :

| | |
|---|---:|
| compétences **rendues à leur carte** | **32** |
| servies par héritage (comportement inchangé) | 11 536 |

Les 32 sont des téléporteurs et sorties, toujours par paires ou triplets de cartes voisines :
`[-59,-7]`/`[-60,-7]`, `[-55,25]`/`[-56,25]`, `[-53,16]`/`[-52,17]`/`[-52,16]`,
`[-82,-48]`/`[-83,-48]`, `[-77,-75]`/`[-78,-75]`, `[15,21]`/`[16,21]`, `[3,17]`/`[3,16]`/`[4,17]`,
`[35,8]`/`[37,10]`, `[-55,15]`/`[-54,15]`/`[-54,16]`, `[-4,-6]`/`[-3,-6]`/`[-2,-6]`. **À vérifier
en jeu** : emprunter une de ces sorties et regarder où l'on arrive.

Déploiement : sauvegarde `manual-20260831-135922.sql.gz`, code d'avant dans
`/opt/oneair-sources-avant-resolution-20260831-140043`, compilation propre, World en ligne après
90 secondes, **0 exception**, même bilan qu'en local (32).

> ⚠️ **Une autre session éditait la VM pendant ce temps** (`Character.cs`, `OneAirActionPoller.cs`,
> `OneAirStaffRights.cs`). Contrôle fait avant d'écrire : les deux fichiers du lot étaient **mot
> pour mot** ceux rapatriés, rien de leur travail n'a été écrasé. Comparer avec
> `diff --strip-trailing-cr` — sans ça, les fins de ligne font passer tout le fichier pour
> modifié.

#### Déploiement — 31 août, 13:19 → 13:25

Sources de la VM **rapatriées d'abord** (101 fichiers y avaient bougé depuis la synchro locale du
28), patchées par-dessus, compilées et démarrées en local (0 exception) avant d'y toucher.
Annonce en jeu à 5 min puis à l'instant, sauvegarde `manual-20260831-131937.sql.gz` (12 Mo, dump
vérifié), copie du code d'avant dans `/opt/oneair-sources-avant-nongere-20260831-132000`,
compilation propre, World en ligne après **105 secondes**. Contrôle : **0 exception**,
**221 gestionnaires chargés contre 217 avant** — les 4 nouveaux sont actifs. Retour arrière dans
`/opt/oneair/RETOUR-ARRIERE.txt`.

**À prouver en jeu** (rien de tout cela n'a encore été vu à l'écran) : jeter un objet, ouvrir un
Œuf de Larve Dorée, cliquer « acheter » sur le Tavernier du Ripate.

---

### ALT-048 · Un squelette marqué « sortie » avalait la destination des `sun` — **corrigé le 1er septembre 2026**
**Domaine** `Maps / interactifs` · **Sévérité** `majeur` · **Source** stimilord, retour bêta du 30 août (« TP de arbre Hakam à Srambad ») · **Statut** ✅ `corrigé, prouvé en local, déployé en prod`

**Le symptôme.** Dans le Feuillage de l'arbre Hakam, la sortie vers le haut ne menait pas au
Village de la Canopée mais sur une autre plateforme de l'arbre — et **pas toujours la même
case** : cellule 444, puis 498, puis 508 selon les essais.

**La fausse piste.** Le `sun` était pourtant correct. `.sun 503732 20973569 472` répondait
« Sun added on element 503732 », la base portait bien la bonne destination, et le comportement
ne changeait pas d'un pouce. On a d'abord soupçonné la commande, puis un connecteur de bord,
puis un rechargement de map manquant — trois hypothèses fausses.

**La cause.** `OneAirHavenBagPatch.HandleTeleportInteraction` commençait par regarder le
**BonesId** de l'élément. Si ce squelette figure dans `havenbag_interactives` avec le type
`exit`, il appelait `TryExitBuilding` et sortait de la fonction — **sans jamais lire la
destination du sun**. Or ce binding est *global* : il vaut pour tout élément portant ce
squelette, partout dans le jeu. Le 3507 y était inscrit depuis le 1er août.

Et `TryExitBuilding` cherche une map *sœur extérieure au même point world* : à [-52,17], le
Feuillage de l'arbre Hakam en compte plusieurs. D'où l'arrivée sur une plateforme voisine, et
la cellule qui changeait à chaque fois.

**Le correctif.** Une destination **explicite et valide** prime désormais sur le repli :

```csharp
bool destinationExplicite = targetMapId > 0 && MapRecord.GetMap(targetMapId) != null;
...
if (globalType == "exit" && !destinationExplicite)
```

Les vraies sorties de bâtiment gardent leur comportement — elles n'ont pas de destination
configurée. Un `sun` posé à la main gagne toujours.

> **Si le symptôme revient ailleurs**, la signature est reconnaissable : un `sun` correct en
> base, une commande qui répond « Sun added », et une arrivée **dont la cellule change d'un
> essai à l'autre** sur une map du même point world. Vérifier alors :
>
> ```sql
> SELECT * FROM havenbag_interactives WHERE BonesId = <bones de l'élément>;
> ```
>
> Le BonesId se lit avec `.elements` sur la map. S'il ressort en `exit`, c'est ce piège.
> Depuis le correctif il ne devrait plus mordre, mais le binding global reste une mécanique à
> connaître : **il s'applique par squelette, jamais par élément**, donc marquer une seule
> sortie affecte toutes les autres qui partagent le même modèle 3D.

---

### ALT-049 · Échec immédiat du challenge Versatile au lancement du combat — **corrigé et déployé le 5 septembre**
**Domaine** `Combat / IA / Challenges` · **Sévérité** `majeur` · **Source** Ticket Discord 1543558481439756368 (Squalltest) · **Statut** ✅ `corrigé et déployé en jeu (lot fix-versatile-fail)`

**Le symptôme.** Au lancement d'un combat comportant le challenge Versatile (notamment boss de donjon comme Mob l'éponge, id 120, critère `SAt0`), le challenge échoue instantanément dès l'ouverture du combat avec une croix rouge, avant même le début du tour 1.

**La cause.** Dans `OneAirVersatileChallenge.cs`, `OnSpellCasted` ne filtrait ni les lancers forcés (`handler.Cast.Force`), ni les sorts lancés hors tour (`Fight.FighterPlaying != fighter`), ni les invocations. Au lancement du combat, l'application automatique des passifs de classe (ex. Passif Iop 26285 multi-cibles via l'effet `CasterExecuteSpell`) et des sorts d'état Osatopia (28333) déclenchait l'exécution de sous-sorts identiques sur plusieurs cibles avant le tour 1, faisant immédiatement échouer le challenge.

**Le correctif.**
- `OneAirVersatileChallenge.cs` :
  - Ignore les lancers avec `handler.Cast.Force == true`.
  - Restriction stricte au tour du personnage (`Fight.FighterPlaying == fighter`).
  - Ciblage des `CharacterFighter` (les altérés/invocations ne font pas échouer Versatile).
  - Réinitialisation de la liste des sorts utilisés à chaque début (`TurnStarted`) et fin (`TurnEnded`) de tour.
  - Ajout de `[Challenge(6)]` pour le proposer également en combat classique de catégorie 1.
- Lot de déploiement : `alterya-doc/transfert/fix-versatile-fail/`
- Déploiement : Sauvegarde `manual-20260905-162120.sql.gz`, compilation OK, World rechargé en ~90s sans exception (0).

---


### ALT-050 · Caverne du Koulosse : composition de la salle du boss et ordre des salles — **corrigé le 5 septembre 2026**
**Domaine** `Donjons / Spawns` · **Sévérité** `critique` · **Source** Lox, ticket 1545375884935172166 · **Statut** ✅ `corrigé, prouvé en local, déployé en prod` · **Lot** `koulosse-mansot`

**Le symptôme.** En combat solo / modulaire, le Koulosse n'apparaissait pas ou était accompagné de Koalaks au lieu de Bouftous des Cavernes. Les salles comprenaient également des doublons d'extérieurs et la première salle figurait en dernière position.

**La cause.**
1. La réduction de groupe modulaire (`ModularMonsterGroup.cs`) pouvait écarter le boss en combat solo (corrigé précédemment).
2. Le dump 2.68 plaçait la première salle en index 11 et polluait `Rooms` avec des maps extérieures.
3. `OneAirDungeonFixes.FillEmptyDungeons` tirait les accompagnateurs du boss dans le pool brut de la sous-zone 223 (10 Koalaks différents) au lieu de restreindre aux Bouftous des Cavernes (671).

**Le correctif.**
- `RoomOrders[30]` : séquence stricte des 5 salles de combat + sortie en 6e.
- `CustomBossEscorts[30] = [ 671 ]` : escorte imposée pour le Koulosse constituée uniquement de Bouftous des Cavernes (671).

---

### ALT-051 · Excavation du Mansot Royal : entrée et sortie Waldos — **corrigé le 5 septembre 2026**
**Domaine** `Donjons / PNJ` · **Sévérité** `majeur` · **Source** Nykaro, session du 5 septembre 2026 · **Statut** ✅ `corrigé, prouvé en local, déployé en prod` · **Lot** `koulosse-mansot`

**Le symptôme.**
1. En salle finale de sortie (56103936), cliquer sur Waldos affichait `No (TALK) action linked to this npc...(30601)`.
2. Sur la carte d'entrée en surface (54165815), Waldos proposait à tort l'option « Quitter l'Excavation du Mansot Royal ».

**La cause.**
1. Le spawn 30601 créé en salle de sortie n'avait pas d'action `TALK` liée dans `npc_actions`.
2. `OneAirDungeonResume.cs` définissait `ExitReplyId = 7851` sur l'entrée du donjon, injectant la réplique de sortie de donjon sur le dialogue de la surface.

**Le correctif.**
- `OneAirMansotEntrance.cs` : nouveau module assurant le spawn et l'action TALK (dialogue 7834) du Waldos de sortie avec la réplique de téléportation 7851 vers la surface (54165815:292). Câblage des paniers de l'ascenseur entre surface et grotte.
- `OneAirDungeonResume.cs` & `OneAirDungeonResumeData.cs` : `ExitReplyId` passé à `0` pour le Mansot Royal.

### ALT-052 · Challenges de donjon qui ne se valident jamais (Misanthrope, Mauvaise graine) + Collant infaisable en Osatopia — **corrigé en local, à déployer**
**Domaine** `Combat / Challenges de donjon` · **Sévérité** `majeur` · **Source** Ticket Discord 1545819561897758751 (mcnito-Marlon, « Bug succès dj ensablé ») · **Statut** 🧪 `déployé en prod et World rechargé le 7 sept (lot fix-challenges-misanthrope-collant, sauv manual-20260907-090800/091002, 0 exception) — à tester en jeu`

**Le ticket = quatre choses distinctes** (le testeur mélange défis de combat et succès permanents) :

1. **Misanthrope ne se validait jamais** (Château Ensablé). Le défi *« ne jamais finir son tour adjacent à un allié »* (id 39, `CompletionCriterion = TD>1,hc0,hc0` — l'inverse exact de Collant `TD<2`) **n'avait aucune classe C#**. Proposé en combat, y compris en défi de boss (catégorie 3, réutilisé par `OneAirBossChallenges` via le critère), il n'était jamais évaluable → jamais validé. Corrigé : nouvelle classe `Misanthrope.cs` (`[Challenge(39)]`), calquée sur `Glued` en condition inverse.

2. **« Les défis Versatile/Duo réapparaissent »** → **pas un bug** : un défi de combat réussi est retiré du combat, chaque nouveau combat en re-tire au hasard. En plus, `ALT-049` (Versatile) a été déployé ~45 min APRÈS son test.

3. **Collant** (dj des Champs) : il a un handler (`Glued`, id 37), mais `GetAffectedFighters` incluait les invocations → **le tour de l'altéré était jugé**, et un altéré qui s'éloigne faisait échouer le défi — infaisable puisqu'un altéré est toujours sur le terrain. Corrigé : on exclut les invocations des combattants **jugés** (`!x.IsSummoned()`), sans toucher au test d'adjacence — le perso collé à son altéré valide toujours le défi. **Mauvaise graine** (id 978, boss Tournesol Affamé 799, défi `Ma=1`) : *« les invocations du Tournesol doivent être achevées avant le début de leur 2ᵉ tour »* — défi `Ma` **non couvert**. Corrigé : `OneAirMaTournesol.cs`, échec si une invocation ennemie entame son 2ᵉ tour en vie.

4. **Boss dj Champs absent des « succès Temporis 1ère vague »** → autre système (succès de donjon, critère `EM`/`EH`). Le succès **normal** existe (id 40 « Grange du Tournesol Affamé », `EM>799` — et le testeur dit que les normaux se valident). Les **succès Temporis de donjon (cat. 104-113) ne sont pas importés** (choix documenté par Gueks). **Non corrigé** : besoin que Nykaro pointe le succès exact en jeu (capture de la section) avant tout câblage — on n'invente pas.

**Décision de règle (Nykaro, 7 sept)** : sur les défis de position, **un altéré/invocation ne compte pas comme allié jugé**. Appliqué aussi, par cohérence, aux défis Ma « loin des alliés » / « pas en ligne d'un allié » (`OneAirMaChallenges3.cs`).

**Fichiers** : `Misanthrope.cs` (créé), `OneAirMaTournesol.cs` (créé), `Glued.cs`, `OneAirMaChallenges3.cs`. Compilé (`build auth` OK), World local rechargé (0 exception).
**Preuve à faire (Nykaro, client local)** : combat proposant Misanthrope → finir à 2+ cases de tout autre joueur allié (adjacence à l'altéré OK) → coche verte. Collant → rester collé à son altéré → coche verte. Mauvaise graine → tuer les invocations du Tournesol dans le tour de leur apparition.

---


### ALT-053 · La taverne interdite de Pandala était close : une porte manquait dans le mur — **validé par Nykaro et livré en production le 7 septembre 2026**
**Domaine** `Cartes / Connecteurs` · **Sévérité** `majeur` · **Source** Nykaro, suite d'ALT-052 · **Statut** 🟢 `validé en local par Nykaro, livré en production le 7 septembre 2026`

**Le symptôme.** L'autopilotage « va jusqu'à la taverne » mais n'entre pas ; le voyage automatique
de monture vers la carte 211028226 répond « Aucun itinéraire n'a été trouvé ».

**Ce que dit la donnée**, mesuré des deux côtés (les cellules du client par `d2p.py`, celles du
serveur en décodant le blob `maps.Cells`) :
- la carte **206308353 « Portes de la taverne interdite » a deux composantes de cases marchables
  RÉELLEMENT disjointes** — 298 cases (l'enceinte) et 49 cases (la rue du village) — et elles
  coïncident exactement avec ses deux zones de déplacement `linkedZoneRP`. Client et serveur
  donnent les mêmes 347 cases et la même coupure ;
- les 16 cartes de la sous-zone 960 n'ont que **trois** liens vers l'extérieur, tous vers la
  zone 1 de cette carte, et la zone 1 ne mène nulle part ailleurs : **l'enceinte est un îlot
  clos**, dans le graphe du client comme dans notre base ;
- sur la frontière se tient l'élément **520766** (gfx 101087, deux exemplaires dans tout le jeu,
  à deux cases de chaque côté du mur) — **sans aucune action**, ni chez nous ni chez Ankama.

Un seul élément non câblé, posé pile sur le seul mur qui sépare la rue d'une enceinte autrement
inaccessible : c'est la porte.

**Le correctif.** `OneAirPandalaTavernGate.cs` la câble, avec une action nouvelle
(`GenericActionEnum.OneAirTavernGate`) : une ligne `interactive_skills` n'a qu'un `Param1`, or
cette porte traverse un mur **dans les deux sens sur la même carte**. Le handler regarde de quel
côté se tient le joueur — parcours des cases marchables depuis la case d'arrivée côté enceinte,
la même mesure qui a établi les deux composantes — et l'envoie en face (353 ↔ 393).

**Ce que ça ne règle pas, et c'est structurel.** Le graphe du client n'a **pas une seule arête
intra-carte** sur ses 30 728 : il ne décrit que des changements de carte, jamais un passage d'une
zone de déplacement à l'autre. Aucun trajet automatique ne peut donc franchir cette porte — chez
Ankama non plus. Le joueur la clique lui-même, une fois, et l'autopilotage reprend à l'intérieur.
Pour que le trajet soit automatique de bout en bout il faudrait ajouter une arête dans le
`world-graph.binary` qu'on distribue (format documenté dans `client/decode-world-graph.py`, un
encodeur reste à écrire) — chantier client, décision de Nykaro.

**La preuve à faire.** `.gotomap 206308353`, se placer côté village, cliquer la porte du mur :
on doit se retrouver dans l'enceinte, et pouvoir revenir en la recliquant. Ensuite seulement,
l'autopilotage vers 211028226 depuis l'intérieur.

**Le libellé des portes — corrigé le 6 septembre.** Nykaro, après avoir prouvé la porte en jeu
(elle traverse dans les deux sens) : « il porte juste un nom bizarre ». Le client affichait
« [NO_TRAD]Any IE ».

Ce titre est le **nom du type interactif**, pas celui de l'élément : nos portes sont posées en
type **129** (« Any IE », le type générique d'Ankama), dont la traduction française n'existe pas.
Il concernait donc les 4 400 portes du module de l'autopilotage, pas seulement celle-ci.

**On ne pouvait pas s'en sortir côté serveur.** Passer au type 70 (« Porte ») ferait apparaître
EN PLUS son action par défaut « Entrer » à côté de la nôtre — le doublon déjà payé sur les portes
de banque — et le skill doit rester 184, celui que l'autopilotage cherche sur l'élément. Le
libellé vient du client : c'est là qu'on le corrige.

`client/patch-d2i.py` gagne donc une seconde table, `RENAMES_I18N`, pour les clés de traduction
qui ne passent pas par un item : la clé **176188** devient « Porte » (complétée d'espaces, la
longueur d'octets étant intangible). Appliqué au bundle et au client local ; taille des deux
fichiers inchangée, vérifiée. **À rejouer après tout nouveau bundle** — et le manifeste doit être
régénéré avant que les joueurs le reçoivent.

**Le voyage automatique franchit la porte — 6 septembre, second temps.** Nykaro : « l'autopilote
du coup n'arrive toujours pas à passer la porte », et « sans monture j'ai : *il faut être sur une
monture ayant la capacité Autopilotée* ».

**À retenir, ça change la lecture de tout le chantier : il n'existe PAS d'autopilotage piéton
dans Dofus 2.69.** `WorldPathFinder` n'a qu'un seul appelant dans tout le client,
`MountAutoTripManager`. Tout ce qu'on appelle « autopilotage » depuis le début — le ticket de
Marlon compris — est le voyage automatique de monture.

Le blocage restant était celui annoncé : le graphe d'Ankama ne décrit que des changements de
carte, jamais un passage d'une zone de déplacement à l'autre, donc aucune étape ne pouvait
franchir cette porte. Sauf que **le client sait le faire** : `startNextTripStage` ne vérifie
qu'une chose, que la carte où l'on se trouve est bien celle d'où part l'étape suivante — une
porte qui ramène sur la même carte satisfait ce test.

D'où `client/patch-world-graph.py` : il **ajoute** au graphe qu'on distribue les deux arêtes
(206308353 zone 2 ↔ zone 1), avec la transition INTERACTIVE qui active la porte 520766 en
skill 184. Il relit son propre résultat avant d'écrire (un graphe mal formé ne casse rien
bruyamment : il fait juste échouer tous les voyages, ce qui est indiagnostiquable en jeu),
sauvegarde en `.oneair-bak` et il est idempotent.

Appliqué au bundle et au client local : 30 728 → **30 730 arêtes**. Le trajet [20,-29] →
211028226 est désormais trouvé en **5 étapes / 17 itérations** en rejouant l'A* du client
(critères, sous-zones interdites et plafond de 10 000 itérations compris), et l'audit confirme
que le serveur honore les deux nouvelles arêtes.

**Piège du format, payé** : une transition fait **30 octets** plus la longueur de son critère,
pas 22 — les quatre champs de queue sont carte visée (double), cellule (int32) et élément
(double). Un décodeur à 22 déraille dès la deuxième arête.

**La sauvegarde du bundle a été sortie du bundle** (`client/world-graph.binary.avant-porte-taverne`) :
un `.bak` laissé dedans entre dans le manifeste et se télécharge chez tous les joueurs.

**Le voyage automatique à pied — 6 septembre, troisième temps.** Nykaro : « tu peux pas faire en
sorte que je puisse use l'autopilotage sans monture ? »

**Le drapeau existait déjà, et le serveur l'envoyait déjà.** `ServerSettingsMessage` porte
`hasFreeAutopilot`, et `WorldClient.cs` le met à **true** depuis toujours. Mais chez Ankama ce
drapeau ne dispense que de la **capacité** Autopilotée — jamais de la monture : les deux gardes
qui exigent une monture sont en amont de son test, dans
`CharacterDisplacementManager.autoTravel` (le refus, avec le message que Nykaro voyait) et dans
`CartographyBase.hasAutoPilot` (l'entrée « Voyage automatique » du menu de la carte du monde).

Deux patchs ajoutés à `client/patch-swf.py`, tous deux pilotés par ce même drapeau serveur — le
comportement reste donc pilotable depuis le serveur, et remettre `hasFreeAutopilot` à false rend
le comportement d'Ankama :
- `CharacterDisplacementManager` : court-circuit en tête d'`autoTravel` (résolution de la carte
  de destination, puis `initNewTrip`) ;
- `CartographyBase.hasAutoPilot` : le drapeau testé en PREMIER.

**Une boucle de FFDec réparée au passage.** `hasAutoPilot` contenait exactement le motif de
décompilation fautive décrit dans le guide : un `while(true)` dont l'incrément de `i` ne vit que
dans la branche prise. Réimportée telle quelle, elle gèle le client dès qu'une monture sans
capacité est montée. Le patch réécrit le corps entier avec la sémantique correcte, ce qui la
supprime.

**Le `--check` global de `patch-swf.py` rend des faux négatifs, et il faut le savoir.** Sur ce
SWF il a annoncé jusqu'à trois patchs « MANQUE » (LogLogger, ChatFrame, AuthentificationManager,
RoleplayEntitiesFrame selon les passages), et **la liste changeait d'une exécution à l'autre** :
c'est le timeout de décompilation qui frappe les grosses classes quand plusieurs sont traitées
d'affilée. Vérification faite classe par classe sur les SWF produits — `initAESKey() : ByteArray`,
`speedAdjust = 10`, `_enabled = true`, `__ONEAIR_UI__` : **tous présents**. Contrôler classe par
classe avant de conclure à une régression.

Appliqué au bundle et au client local, qui **divergent** (7 920 898 vs 7 961 327 octets) : la
greffe a été refaite séparément sur chacun, jamais une copie de l'un vers l'autre. Sauvegardes
dans `client/*.bak-avant-autopilotage`, hors du bundle.

**L'île du Wabbit — 6 septembre, quatrième temps.** Nykaro : « il faudrait qu'il fonctionne aussi
sur l'île wabbit ».

Ce n'était pas un défaut de nos données : **Ankama ferme le voyage automatique sur toute l'île**,
via `mountAutoTripAllowed = false` dans `SubAreas.d2o`. Les neuf sous-zones concernées sont les
quatre îlots (Cawotte, Waldo, Tombeaux, Couronne), les Souterrains des Wabbits, le Château et le
Terrier du Wa Wabbit, les Laboratoires et les Galeries abandonnées. Le client refuse alors à deux
endroits : `MountAutoTripManager.initNewTrip` (départ et destination) et
`AStar.hasValidDestinationSubarea` (chaque arête qui change de sous-zone).

**Le graphe, lui, décrit très bien l'île** : 423 liaisons internes dont le serveur en honore 418,
et 167 des 184 cartes se joignent les unes aux autres. Rien n'empêchait d'y voyager sinon ce
drapeau. `client/patch-d2o.py` gagne donc une passe `patch_subareas` qui l'ouvre — un booléen d'un
octet, réécriture à taille constante comme le reste du fichier.

**Puis Nykaro a tranché : « ouvre tout, il faut que l'on puisse l'utiliser partout ».** Les
23 sous-zones sont ouvertes, plus aucune fermée sur 460.

**Ouvrir ne fabrique aucun chemin**, et c'est ce qui rend l'opération sûre : le client cherche son
itinéraire dans son propre graphe, qui décrit ces zones très inégalement — mesuré avant d'ouvrir :

| Sous-zone | cartes | liaisons | honorées |
|---|---|---|---|
| Dédale du Dark Vlad | 60 | 166 | 164 |
| Canyon sauvage | 45 | 155 | 154 |
| Labyrinthe du Minotoror | 26 | 80 | 80 |
| Labyrinthe du Dragon Cochon | 29 | 72 | 46 |
| Labyrinthe des Vents Délétères | 13 | 44 | 44 |
| Cauchemar de Rodak | 14 | 38 | 38 |
| Anomalies temporelles | 21 | 20 | 20 |
| Songes Infinis, Puits des Songes, Cours de l'Akeranzu, Imaginarium | 34 | **0** | 0 |

Les premières marcheront ; les dernières resteront sur « Aucun itinéraire n'a été trouvé », comme
avant et sans rien casser. Un labyrinthe traversé par des pièges et des téléporteurs peut par
ailleurs mener le trajet ailleurs que prévu — c'est la raison pour laquelle Ankama les avait
fermés, et c'est le seul effet de bord à surveiller.

**Ce que ça ne change pas** : on ARRIVE sur l'île par le zaap, jamais au trot. Le graphe n'a
aucune liaison terrestre depuis le continent — c'est une île, et c'est conforme.

**L'île des Wabbits : ce n'était pas la sous-zone, c'étaient les critères — 6 septembre, cinquième
temps.** Ouvrir les 23 sous-zones n'a pas suffi : depuis le zaap de l'Île de la Cawotte, aller au
Terrier du Wa Wabbit [28,-12] répondait toujours « Aucun itinéraire ».

**La cause est dans `AStar.hasValidTransition`, et elle est brutale** : le client refuse
**sèchement** toute transition dont le critère est simple et commence par
`Ad DM MI Mk Oc Pc QF Qo Qs Sv` — sans même l'évaluer. Un `Qo>7888` (« tel objectif de quête est
fait ») n'est donc **jamais** emprunté, pas même par un joueur qui a fini la quête. Les autres
critères passent par `GroupItemCriterion`, donc dépendent de l'inventaire et du carnet.

Or les passages internes de l'île portent exactement ça : `Qo>7880`, `Qo>7882`, `Qo>7888`,
`(Qo>7887&PO>14489,0)` et `(PO>960,0&Qf=827&CE>0)` — le dédale du Wa Wabbit s'ouvre au fil d'une
quête. **Cinq arêtes, et l'itinéraire n'existait pour personne.** Mesuré : 49 étapes avec les
critères levés, **aucun** sans. C'est aussi ce qui explique qu'Ankama ferme ces sous-zones au
voyage automatique — le drapeau n'était que la conséquence.

`client/patch-world-graph.py` **lève donc les 663 critères** du graphe qu'on distribue. Le
passage reste gardé là où il doit l'être : c'est le SERVEUR qui accepte ou refuse le
franchissement, pas le graphe. Au pire un trajet s'arrête en chemin sur une porte fermée — visible
et sans conséquence.

**Le script décode et réencode le fichier entier**, et sa garantie tient en une ligne : sur un
fichier non modifié, **l'aller-retour rend le même fichier octet pour octet**, vérifié avant toute
écriture. Sans cette preuve, réécrire 1,8 Mo de binaire non documenté aurait été un pari — et un
graphe mal formé ne casse rien bruyamment, il fait juste échouer tous les voyages.

**Faux départs écartés en chemin, pour ne pas les repayer** : le client de Nykaro était bien à jour
(lancé après tous les patchs, vérifié par horodatage) ; la carte de départ et celle d'arrivée
n'ont qu'une seule zone RP, toutes deux présentes dans le graphe ; et le client vise bien la carte
extérieure 99617026 pour [28,-12] — elle porte `hasPriorityOnWorldmap`, ce qui lui donne 10 000
points dans le tri de `getOrderedMapIdsFromCoords`, loin devant les sept salles du donjon.

### Livraison commune ALT-052 / ALT-053 — 7 septembre 2026

### ALT-054 · « Sortir du donjon » proposé par le gardien à l'ENTRÉE d'un donjon — **livré en production le 7 septembre 2026**
**Domaine** `Donjons / PNJ` · **Sévérité** `mineure` · **Source** ticket bêta 1545197121131511869 (mcnito-Marlon, 3 septembre 2026) · **Statut** 🟢 `livré en production le 7 septembre 2026, preuve en base`

**Le symptôme.** À l'entrée de la Clairière du Chêne Mou, en -14,-13, Josette Taplane propose
« Sortir du donjon. » alors que le joueur est **dehors**, devant la porte. Le clic ne fait rien.

**La cause.** `OneAirDungeonResume.EnsureEntranceDialogs` recopie `ExitReplyId` sur le PNJ
d'**entrée**. Or ce champ décrit la réplique de la **salle de sortie**. Elle est posée sans
critère, donc toujours visible, et en `GenericActionEnum.None`, que `NpcTalkDialog.Reply`
(ligne 130) saute explicitement : elle ne peut téléporter personne. La vraie sortie est ailleurs,
posée par `OneAirDungeonExits.Ensure` sur la carte « … - Sortie », et n'a jamais été en cause.

**Pourquoi ça ne se voyait pas partout.** Le client rend le texte attaché à l'identifiant. Sur les
94 entrées seedées, 70 rendent un texte neutre (« Non. », « S'en aller. ») qui a un sens devant une
porte ; 24 rendent un texte de sortie. Contre-épreuve donnée par Nykaro en jeu : Mawy Ingalsse
(Grange du Tournesol Affamé) ne montre rien, parce qu'elle a un dialogue vanilla et que le seed ne
touche jamais ces PNJ-là — 22 `kept` au journal. Saule (Antre de la Reine Nyée) montre « Non. ».

**Le correctif.** On ne retire pas la réplique : un message sans aucune réponse gèle la fenêtre de
dialogue, c'est la raison d'être du secours d'`OneAirKeyring`. On remplace l'identifiant fautif par
une réplique **neutre du même template NPC**, prise dans ses propres `dialogReplies` — donc du texte
officiel, que le client sait rendre. Table `EntranceDeclineReply` et aide `EntranceDeclineReplyId`
dans `OneAirDungeonResume.cs`, appelées au seed **et** dans le secours d'`OneAirKeyring.cs` : sans
ce second point, un joueur sans trousseau aurait revu la phrase de sortie. Vingt-trois entrées
deviennent « Non. », le Rat Blanc « Prendre Ratagnan par la patte et s'en aller. ». Source de la
table : `Npcs.d2o` + `i18n_fr.d2i` du client 2.69 ; aucun des 24 identifiants fautifs n'est partagé
avec les 70 entrées restées neutres.

**La preuve.** En base, local puis production : 94 répliques mortes conservées (le dialogue n'est
jamais vide), **0 restante avec un texte de sortie** contre 24 avant. Carte 149422080 : la réplique
2929 « Sortir du donjon. » est devenue 20287 « Non. ». Carte 149159936 inchangée. Binaire chargé
vérifié (`EntranceDeclineReply` présent, DLL du 7 septembre 17:37 UTC), World ONLINE, IPC établi,
zéro exception au boot. Aucune vérification visuelle en production n'est revendiquée.

**Ce que ça ne règle pas.** La case d'arrivée de chaque téléportation seedée est tirée au hasard et
retirée à chaque redémarrage du serveur (98 entrées, 81 sorties) : le joueur n'atterrit jamais deux
fois au même endroit d'une première salle. Hors ticket, à ouvrir séparément.

**Lot** `transfert/sortie-a-l-entree-20260907` (3 greffes ancrées, 2 fichiers, retour par `--retour`).

### ALT-056 · L'autopilotage traverse mal le monde : 24 % des trajets du client étaient injouables — **validé par Nykaro et livré en production le 7 septembre 2026**
> Ex-ALT-052 (renuméroté le 15 septembre 2026 : le numéro était utilisé deux fois).
**Domaine** `Cartes / Connecteurs` · **Sévérité** `majeur` · **Source** mcnito-Marlon (post Discord 1545793841230250004, autopilotage Pandala), puis Nykaro (Koalaks, Wabbit) · **Statut** 🟢 `validé en local par Nykaro, livré en production le 7 septembre 2026` · **Lot** `transfert/synchronisation-20260907/livraison`

**Le symptôme.** Un autopilotage vers un point d'intérêt s'arrête en route, ou emmène ailleurs
que demandé. Signalé sur trois zones sans lien apparent : Pandala (le personnage clique une
bouteille sur le bar de la taverne et se retrouve enfermé), la Montagne des Koalaks, l'île du
Wabbit. Nykaro : « il faudrait que l'autopilotage fonctionne partout sur le serveur. »

**La cause, et pourquoi on la cherchait au mauvais endroit.**
L'autopilotage ne demande RIEN au serveur. Le client lit son propre
`content/maps/world-graph.binary` — 30 728 arêtes, 31 086 transitions — et joue les étapes une
par une : marcher vers un bord, puis **cliquer telle porte, de telle carte, avec telle
compétence**. Quand le serveur ne sait pas honorer une étape, le trajet s'arrête là.

Ce fichier n'avait jamais été décodé. On cherchait donc la panne dans les « sorties mortes » des
bords de carte (3 368 relevées par `audit-maps.py --deep`) — **fausse piste** : les 2 649 cartes
d'arrivée manquantes sont absentes des `maps*.d2p` du client 2.69 aussi. Liens fantômes d'Ankama,
rien à réparer, et le client ne propose jamais ces trajets.

Confrontation faite, le serveur n'honorait que **76,4 %** des arêtes du graphe. Trois trous :
- **la compétence attendue n'existait nulle part** : le client cherche le skill **184**
  (« Utiliser », type interactif 129) sur les portes ordinaires — la base n'en avait **pas une
  seule**, tout était en `USE114`. Le clic manuel marchait, l'autopilotage non ;
- **2 900 portes du graphe n'existaient pas en base**, alors que leurs éléments sont là
  (le dump 2.68 a perdu les `interactive_skills`, pas les éléments) ;
- **1 078 sorties de bâtiment** sans destination, ou avec une destination périmée : Giny la
  recalcule alors seul (`TryExitBuilding`) et se trompe dès qu'un point du monde porte deux
  extérieurs.

**Le correctif.**
- `client/decode-world-graph.py` — décodeur du graphe (format retrouvé par lecture du binaire ;
  le piège est la longueur du critère, sur **quatre** octets : lue sur deux, tout déraille à la
  39ᵉ arête, la première qui en porte un).
- `client/auditer-autopilotage.py` — confronte chaque arête à ce que le serveur sait faire.
- `client/generer-portes-world-graph.py` → `OneAirWorldGraphDoors.cs` (**généré**, ne pas
  l'éditer) : 4 441 portes posées avec la compétence et le type interactif du client, 33
  alignées, 1 078 sorties. Les cellules d'arrivée déjà relevées en jeu sont **préservées**.
  Appelé en dernier par `OneAirQuestNpcs`, après les portes relevées à la main.
- `MapsHandler.HandleChangeMap` — le repli géométrique acceptait les 4 voisines cardinales,
  il accepte maintenant les **8** : le graphe déclare 164 passages en diagonale, dont 134
  qu'aucune colonne ne couvrait (« Unknown map transition » à ces coins de carte).

**Le résultat, mesuré.** 76,4 % → **95,4 %** des arêtes honorées. Bords non déclarés : 1 136 → 23.

**Ce qui reste, et pourquoi on n'y touche pas.**
- **716 arêtes** passent par un élément que le client donne à **plusieurs destinations** (un
  téléporteur à choix). Une ligne `interactive_skills` n'en porte qu'une : irréductible sans
  dialogue.
- **399 transitions à critère** (« `Sv=824,0` », « `PG=16` »). Le champ `Criteria` existe sur
  `InteractiveSkillRecord` mais **personne ne l'évalue** — vérifié : aucun lecteur dans tout
  `Giny.World`. Les poser ouvrirait des passages fermés.
- **247 étoiles de sortie** absentes du dump serveur : il faudrait les injecter en mémoire
  comme `OneAirHubDoors` le fait pour le Hub.
- **1 755 portes que nous avons posées et que le client ignore** — listées dans
  `client/portes-hors-graphe.tsv`, à trier à la main, jamais supprimées automatiquement.
- **55 cartes** où l'on entre sans qu'aucune sortie du graphe soit jouable (dont des faux
  positifs : le Hub sort par ses PNJ, pas par le graphe).

**La preuve à faire.** Depuis le zaap de Pandala, lancer l'autopilotage vers la taverne : le
personnage doit franchir les portes au lieu de cliquer la bouteille. Puis un trajet long à
travers la Montagne des Koalaks. Commandes utiles : `.doors` sur la carte de départ (voir les
skills activés), `.gotomap 211026944` (taverne interdite).

**Le piège qui a coûté un cycle.** `./scripts/retest.sh` fait `docker compose restart world` :
le conteneur repart sur l'ANCIENNE image. Après `docker compose build auth`, il faut
`docker compose up -d world` pour le recréer, sinon on mesure du code qui n'a jamais été chargé.

**Suite du 5 septembre, après le premier test de Nykaro.** « Il va jusqu'à la taverne mais pour
aller au zaap ça marche pas. » Une seule porte coupait la route : l'élément **518621** de la
carte 207620104, que le client sert avec **trois destinations selon l'avancement de la quête
« Le réveil de Pandala »**. Il était en base avec la bonne destination mais la compétence 114 —
donc invisible à l'autopilotage — et il est l'unique passage vers la Taverne du Pandazaap, où se
trouve le zaap de l'île. Le chemin village → zaap (10 étapes) était injouable en entier à cause
de lui.

D'où une quatrième liste, `ARendreVisibles` : pour une porte conditionnelle ou à destinations
multiples **déjà présente en base**, on ne touche ni à sa destination ni à sa cellule — on ne lui
donne que la compétence que le client cherchera. 56 portes concernées. Écarter ces cas
entièrement était l'erreur : le risque était de choisir leur destination, pas de les rendre
visibles.

**La mesure qui compte pour « marche partout »** : depuis la Tour du Conseil d'Astrub, le client
sait atteindre 6 903 cartes ; le serveur en honore **5 414**. Il en reste 1 489 injoignables, et
503 arêtes cassées sont des « ponts » (leur départ est atteignable, leur arrivée non). Les plus
rentables sont toutes des téléporteurs à choix multiples — irréductibles sans une mécanique de
dialogue. Le script de mesure est dans le scratchpad de la session ; il tient en trente lignes à
partir de `world-graph.json` et `audit-autopilotage.json`.

