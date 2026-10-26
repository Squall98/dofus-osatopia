# Récolte de bugs — Bro'Fus (à croiser avec Alteria)

> **Pourquoi ce fichier.** Bro'Fus est un serveur privé Dofus **2.68** qui tourne sur le **même
> émulateur que nous** (Giny / OneAir). Leurs bugs sont donc *nos* bugs candidats. Ce document
> récolte tout ce que leurs joueurs ont reporté (`#report-bugs`, 2 114 msg) et tout ce que leur
> dev (Malurxia, qui code aussi avec Claude) a déclaré avoir **réparé** (`#patch-implantée`,
> 73 msg) + la discussion générale. Source : `D:\Dofus Osatopiarchive-NE-PAS-USE\Discord\Export Brofus\`.
>
> **Comment s'en servir.** Chaque ligne = un bug à vérifier chez nous. Coche :
> `[ ]` à vérifier · `[x]` confirmé réparé chez nous · `[!]` présent chez nous, PAS réparé · `[–]` ne nous concerne pas (feature custom Bro'Fus, contenu qu'on n'a pas).
> Quand un bug devient une vraie fiche, renvoie vers son `ALT-xxx`.
>
> **Colonne « chez Bro'Fus »** : `réparé` = ils l'ont corrigé (donc bug confirmé de l'émulateur) ·
> `ouvert` = encore cassé chez eux au 19/08 · `refusé/voulu` = comportement assumé, pas un bug.
>
> Récolté le 19 août 2026.

---

## 0. PRIORITÉ — banque, kamas, combats figés (les plantants)

L'exemple donné par Nykaro (**banques Bonta/Brâkmar buguées**) tombe dans cette section.

- [ ] **Duplication de kamas en banque en changeant de personnage.** Le bug le plus grave de leur début : on dupliquait ses kamas en switchant de perso sur le compte. Un joueur avait « 500M de plus ». → *Bro'Fus : réparé (mais ~500 Md de kamas ont dû être purgés après coup).* **Trou économique à fermer d'emblée chez nous.**
- [ ] **Ateliers manquants à Brâkmar / Bonta** (alchimiste notamment) — n'existaient pas, ont dû être ajoutés. → *Bro'Fus : réparé.* Lié à l'exemple banques Bonta/Brâkmar de Nykaro.
- [ ] **Atelier de FM à Bonta** inaccessible (obligés de passer par la commande `.fm`). → *ouvert/contourné.*
- [ ] **Glyphe repoussante du Féca fige le combat** : quand un mob marche dessus, il ne passe jamais son tour → **combat gelé**. Doit être patché **mob par mob** (champodonte, fancrôme/fantimonier, champa marron, roukouto, dj Kimbo, fungus…). → *Bro'Fus : réparé en continu, mob par mob.* **Le bug n°1 de combats figés du serveur — à auditer en priorité.**
- [ ] **Mobs qui se soignent quand on les tape au corps-à-corps → combat impossible à jouer/passer** : **Nileza**, **Méno** (en songe), autres. Combat gelé. → *ouvert.*
- [ ] **Combat figé impossible à quitter** : pas de `.endfight` joueur, seul un reboot débloque. Suspects : passif **Souffrance** du Sacrieur, larves. → *ouvert (commande `.kill`/`.doom` staff pour tuer le joueur bloqué).*
- [ ] **HP non remis à zéro / mauvais HP en fin de combat.** → *Bro'Fus : réparé.*
- [ ] **Crash à la déconnexion / abandon en combat** (plante le compte). → *ouvert.*
- [ ] **Passage de tour rapide (F1) fait crasher et bloque en combat.** → *réparé.*
- [ ] **Bug des PV en fin de combat non reset au passage niveau 1 après prestige** (spécifique prestige, mais le pattern « HP pas reset » est à vérifier). → *réparé.*

---

## 1. Sorts / classes

### Xélor
- [ ] **Glas injouable** : l'état 707 (« Téléfrag consommé ») existe en base mais **rien dans le code ne l'accorde jamais** ; le vrai suivi des téléfrags passe par une liste interne (`SpellCastHandler.GeneratedTelefrags`) déconnectée de l'état. → *réparé, cap à 6 stacks.* **Pattern « état de sort déconnecté du code » à auditer classe par classe** (c'est exactement le genre de bug que notre ultime Osamodas orphelin `ALT-043` illustrait).
- [ ] **Boost de dégâts sur cible fragée non appliqué** (collatéral du Glas). → *réparé.*
- [ ] **Prémonition** : téléporte mais la nouvelle case n'est pas enregistrée comme case de départ → échoue le challenge « Statut ». → *ouvert.*
- [ ] **Montre (avance/recule le temps) à Xélorium** cassée. → *réparé.*

### Sram
- [ ] **Pièges cassés** : le **répulsif ne repousse pas** ; les pièges **ne se déclenchent pas dans le bon ordre** ; redirection des **pièges superposés** buguée ; double impulsion mal timée (dégâts après le mouvement du répulsif). Réseaux de pièges impossibles. → *réparé (piège répulsif) mais « sram toujours bug » revient plusieurs fois.*
- [ ] **Invisibilité** : les mobs anticipent le placement (comme offi) — perçu comme cassé par les joueurs, mais **voulu**. → *voulu.*

### Pandawa
- [ ] **Karcham** : porter-jeter une fois puis impossible de refaire ; portée non augmentée. **Débuggé 3 fois** avant de tenir ; rendu illimité en utilisation. → *réparé.*
- [ ] **Chamrak** : portée qui ne monte pas, ne soulève pas la cible, état « Sobre » non reconnu → inutilisable. → *ouvert.*
- [ ] **Propulsion** : l'entité jetée ne prend aucun dégât. → *ouvert.*
- [ ] **Bombance / Bombe** : rend le panda invisible. → *ouvert.*
- [ ] **Pugilat** cassé → *réparé.*
- [ ] **Panda passif** : après quelques tours, les sorts ne font plus rien (suspect : mode absent / passage de tour auto casse les états). → *ouvert.*

### Sadida
- [ ] **Rempotage** : déplace l'arbre feuillu mais ne replante pas d'arbre non-feuillu. → *réparé.*
- [ ] **Arbre feuillu invisible bloquant** (après Influence végétale / Puissance sylvestre) : occupe la case, bloque déplacement ET réutilisation du sort d'arbre tout le combat (consomme PA + cooldown sans rien invoquer). → *réparé (récurrent).*
- [ ] **Larme** : l'arbre ne pousse pas en feuillu ; une fois buggé, plus aucun arbre du combat ; pas de passage auto feuillu T2. → *ouvert.*
- [ ] **Tremblement** : attire les arbres censés Indéplaçables + s'applique au sadi lui-même. → *ouvert.*
- [ ] **Sacrifice poupesque** ne soignait pas les alliés en zone. → *réparé.*
- [ ] **Don naturel** : correction. → *réparé.*
- [ ] **IA des poupées (Gonflable/Folle/Surpuissante)** : foncent au càc au lieu d'être fuyardes ; contrôle IA ne marche pas sur la Surpuissante. → *ouvert.* (⚠ **Sadida jugé OP en contrôle d'invoc** — bloque lignes de vue.)

### Féca
- [ ] Voir §0 : **glyphe repoussante = cause n°1 des combats figés**. Aussi **Dremoan** (mob) au Fungus / Champodonte : boucles d'effet infinies qui **crashent le serveur**. → *réparé en continu.*

### Sacrieur
- [ ] **Émeraude** (bouclier/drain) : ne proc pas toujours (souvent une seule fois), affiche « 200 200 200 » pour un seul stack effectif, **180 shield max**, ne prend jamais le ×4 avec les mobs autour. Très pénalisant en mono-compte. → *ouvert.*
- [ ] **Mutilation** : bug non détaillé. → *ouvert.*
- [ ] Passif **Souffrance** suspecté de figer le combat. → *ouvert.*

### Iop
- [ ] **Mise en garde** : correction. → *réparé.*
- [ ] **Forgelance** : les sorts bas niveau ne tapent pas en zone (« les vieux forge »). → *ouvert.*
- [ ] Précipitation / Vitalité « ne font rien » (intermittent, non reproduit côté dev). → *à surveiller.*

### Cra
- [ ] **Flèche ralentissante** : contre boss (blop) en zone, **renvoie les dégâts au lanceur**. → *réparé — mais le fix a re-cassé le **Vacarme de l'Eni** (effet domino à surveiller).*

### Roublard
- [ ] **Bombes debuffables** (ne devraient pas l'être) : après debuff, remontent de +1/tour au lieu de +2. → *réparé (rendues indébuffables).*

### Éliotrope
- [ ] **Portail** : quand l'élio finit son tour sur un portail, il devrait se réactiver dès la case libérée ; reste fermé jusqu'au tour suivant. → *ouvert.*

### Eni
- [ ] **Vacarme** déréglé par le fix du Cra. → *à vérifier.*

### Ouginak / autres
- [ ] **Gloutage** (Ouginak) : correction. → *réparé.*
- [ ] **Lance immortel** : correction. → *réparé.*
- [ ] **Ombre** (Osamodas ?) n'invoquait pas sa silhouette/double. → *réparé.*
- [ ] **EXO % dommage** (sort / mêlée / distance / càc) mal calé — obtenu à 25 % via bug, remis à **3 %**. → *réparé.* **Trou à fermer (exo abusif).**

---

## 2. Mobs / boss

- [ ] **PV des invocations ennemies trop élevés** (pas les vraies valeurs officielles) — Fungus, abras sombres, abra ancestral, invocs « RM ». → *réparé (remis aux valeurs officielles, PV RM ÷2).*
- [ ] **Boustache/Boostache** : les mobs réinvoqués sont des cadavres ressuscités (pas des invocs) → le succès « dernier » cible le mauvais monstre ; tuer Boustache ne dépop pas les réinvocations (contrairement à l'offi). → *ouvert.*
- [ ] **Mob ressuscité ne meurt pas** quand on tue celui qui l'a ressuscité. → *ouvert.*
- [ ] **Sylargh** : n'invoque pas de mobs ; PNJ lance manquant. → *réparé (PNJ repositionné).*
- [ ] **Gobilum (boss Ombre)** : entrer sur 2 glyphes en même temps fige le combat. → *ouvert.*
- [ ] **Hamrak (Songe)** : ne réinvoque qu'une fois (OK en dj) ; limite d'invoc/combat posée pour empêcher le spam. → *réparé.*
- [ ] **Missiz Freezz** : non débuffable 1 tour sur 2-3. → *ouvert.*
- [ ] **Terristocrate** : bug le combat s'il n'est pas tué, continue une fois mort (rdv). → *ouvert.*
- [ ] **Phossile** : reste « os t5 » alors qu'il n'y a plus de boss. → *ouvert.*
- [ ] **Shokkoth** : le clone sous le joueur avait un tour qu'il ne devrait pas avoir. → *réparé.*
- [ ] **Comte Harebourg** : mécaniques horaires / télefrag / debuff invulnérabilité cassées ; états non affichés. → *réparé (affichage des états ajouté).*
- [ ] **Tortues île Moon (lvl 45-50)** : tapent 300 en crit + 2 pong à 50 — trop fort. → *à ajuster.*
- [ ] **Blop multi** : un « nerf » s'est retourné en XP délirante. → *réparé.*
- [ ] **481 archimonstres + avis de recherche** retirés (repop trop lourd). → *choix Bro'Fus.*
- [ ] **Kaulysse Himo** placé sur la mauvaise map. → *réparé.*

---

## 3. Donjons / maps

Symptômes récurrents : **salles vides**, **salles dans le désordre**, **combat figé**, **succès non validé**.

- [ ] **Salles mélangées** : Meulou/Koulosse (démarrage salle 3→4→boss→retour 1-2). → *réparé.*
- [ ] **Salles vides / mauvais mobs** : Imagiro (3e salle vide), Caverne de Nowel, Damadrya/Bambouseraie Pandala, Hell Mina, Jardin d'hiver, dernière salle Comte Harebourg, dernière salle Rakoopeur. → *partiellement réparé.*
- [ ] **Blocages** : Vallée des dames des eaux, Ougah/Toror (fige + tp Incarnam au /quit), **Torkélonia** (glyphe du milieu dépop en début de tour), Kankrelabath (salle boss). → *ouvert/partiel.*
- [ ] **DJ Fraktale** : mécaniques cassées, retravaillées. → *réparé.*
- [ ] **Chaloeil** : les dés ne spawnent pas (retirés exprès) ; le déplacement des cases par le boss buguait les sorts ; combat resté bloqué 2h+. → *contourné.*
- [ ] **Trône de Sang** : donjon impossible à finir (bugué). → *ouvert.*
- [ ] **Hell Mina, état 5 (FULL PM)** : crash de masse → mob retiré le temps de corriger. → *réparé.*
- [ ] **Accès donjons** : Pyramide d'Ombre (clé inutile), Marécage Otomai/arche (pont KO), Caverne Cire Momoro (pas de tp), Gelée (entrée par multigely craft, pas de PNJ), dj Maudit d'Arakanas (se transforme en dj Annerice à la dernière salle), **Merkator** (une seule salle qui boucle / mobs ne spawnent pas). → *ouvert/partiel.*
- [ ] **Sauvegardes de donjon** : Gloursons (pas de save si mort dernière salle), dj Champs (pas de reprise au boss après abandon), dj 1-50 (pas de retour direct au boss). → *ouvert.*
- [ ] **Reine des Voleurs** : jouable T1, plus jouable T2. → *ouvert.*
- [ ] **Trousseau / clés de donjon** non fonctionnels au lancement (dépannés à 1 kama). → *contourné (accès `.dj` sans clé).*
- [ ] **Perte de niveaux / crafts au reboot** selon le timing de sauvegarde (sauvegarde toutes les 3 min). → *risque de rollback à surveiller.*

---

## 4. Maps monde / interactions

- [ ] **Mines** : une seule map extérieure accessible ; deux extérieures mènent à la même mine intérieure (entrées/sorties partagées) ; mine -4/-12 tp à Srambad ; mine Saharash sans sortie propre ; **1 mine sur 2 non débuggée**. → *ouvert/partiel.*
- [ ] **Sorties de bâtiments / grottes / souterrains / ateliers** : tp aux mauvaises cases sur de nombreuses maps (ateliers surtout). → *réparé au compte-goutte.*
- [ ] **Égouts Astrub / Amakna** : interaction « faire sortir » KO. → *ouvert.*
- [ ] **Ateliers Incarnam** (tailleur/cordonnier) inaccessibles. → *ouvert.*
- [ ] **Exploit map** : un joueur a **cassé la map Astrub en achetant 99999… ressources** via `.start` (faille de validation d'entrée sur les quantités). → **Trou à fermer (validation des quantités d'achat).**
- [ ] **80 % des maps de départ de donjon « dégueulasses »** (placement mobs / cases de départ, ex. Crâ). → *chantier en cours.*

---

## 5. Menus sociaux (entièrement à débugger chez eux)

- [ ] **Guilde** : coffre KO, droits du panel réduits, déplacer un rang **force la déconnexion**, création possible seulement au temple des alliances, **XP de guilde non sauvegardée entre reboots**. → *ouvert.*
- [ ] **Alliance** : à débugger. → *ouvert.*
- [ ] **Percepteurs (perco)** : à débugger. → *ouvert.*
- [ ] **Compagnons / ava** : inéquipables. → *ouvert.*

---

## 6. Métiers / craft

- [ ] **FM** : pas de reliquat quand les runes sautent (voulu chez eux) ; runes non consommées sauf la première ; items FM non transférables en banque / non équipables sans déco-reco ; pas de raccourci clavier FM ; tri d'inventaire non sauvegardé ; **Meule à polir (Astrub) inactive**. → *partiel / refusé.*
- [ ] **Pêcheur** : toutes les maps infestées goujon/truite, autres poissons introuvables ; après fix, impossible de pré-sélectionner la ressource suivante pendant la récolte ; Poisskaille manquant. → *partiel.*
- [ ] **Paysan** : utilisation multiple KO sur certains consommables (frêne buggé, blé/orge OK) ; **récolteur de houblon fige le déplacement en fin de combat quand un 2e joueur rejoint** ; trèfle 4 feuilles = variante de quête récoltée à la place. → *partiel.*
- [ ] **Alchimiste** : mandragore manquante ; sève de bois non droppée ; **Orbe Régénérante (60/120/180/200) inutilisable**. → *ouvert.*
- [ ] **Mineur** : ressources à vitalité **aléatoire** → HP différents → craft impossible. → *réparé (vita fixée).*
- [ ] **Succès de métier ne se valident pas.** → *ouvert.*
- [ ] **Abrakleur clair/sombre** : ressources manquantes. → *réparé (ajout des ressources).*

---

## 7. Items / panoplies / cosmétiques

- [ ] **Pano Bouftou** : bonus PA ne s'active pas pour les hauts niveaux. → *réparé.*
- [ ] **Turquoise Indigo (DD)** : 0 stats une fois achetée. → *réparé.*
- [ ] **Dofus Émeraude** : durée des boucliers **infinie** au lieu d'1 tour. → *réparé.*
- [ ] **Dragoune rose** : refonte (+55 sasa au lieu de fuite/retrait PA), bug lexo 55 sasa bleu. → *réparé.*
- [ ] **~400+ cosmétiques / apparats cassés** (visuels manquants, familiers invisibles) — beaucoup **irréparables faute de données**. Liste : Minibora, Ormure, Esprit de Martalo, Tofukwâp, Enumilier, Nonoeul, Dragoune rouge, Gladiatos, Cornes/Cape de Shushu sombre, objets vivants, boubous… → *57 réparés + retraits en masse ; remboursement en ogrines contre screenshot.* **Vérifier l'état de nos apparats / objets vivants (apparences).**
- [ ] **Objets vivants** : mauvaises apparences. → *réparé.*
- [ ] **Familier qui disparaît quand on le nourrit** (lié à Sadikoi) ; apparat qui disparaît de l'inventaire mais reste sur l'item après FM. → *ouvert.*
- [ ] **Runes non rangeables en coffre** (Ré Per Terre, Do Feu, Pa Do Eau — non reconnues). → *ouvert.*
- [ ] **Harnachements muldo / volkorne / dragodinde, costumes, boucliers** : cosmétiques cassés. → *réparé (57 cosmétiques).*
- [ ] **Dofus Cacao** : le sort Bénédiction chocolatée engendre des bugs → **retiré du serveur**. → *retiré.*

---

## 8. Interface / système

- [ ] **Affichage XP des succès faux** (affiche 164 000, donne 19 600). → *ouvert (jamais réglé chez eux).*
- [ ] **`.mob` renvoie « unable to execute »** dans certaines zones (Xélorium, zones piou). → *ouvert.*
- [ ] **Menu chat (étoile des canaux) ne s'ouvre pas** (bug de cache rare). → *contourné (vider le cache).*
- [ ] **VIP transféré mais titre non transféré** à la recréation de perso. → *ouvert.*
- [ ] **Captcha du site KO** → inscription via site supprimée, tout en client. → *contourné.*
- [ ] **Cap de caractéristiques additionnelles** : dépassait 100 (montait à 105) en cumulant des parchemins. → *réparé (remis à 100 max).*
- [ ] **Menu quêtes non fonctionnel** (étapes / objectifs / récompenses non affichés, icônes PNJ, validation chat, archives). → *réparé chez eux (gros chantier journal de quête).* À vérifier si notre journal de quête a les mêmes trous.
- [ ] **Erreur d'identifiant très fréquente** (majuscule oubliée dans le pseudo — « 90 % du temps c'est ça »). → *comportement (sensibilité à la casse du login).*
- [ ] **Actions non gérées** (le fameux `unhandled_log`) : corrections diverses. → *réparé en continu.* ⭐ **On a le même outil (`OneAirUnhandledLogger`) — c'est notre meilleur radar.**

---

## 9. Exploits / trous économiques à fermer d'emblée

Ce sont les failles à **ne pas** reproduire — à auditer chez nous même si personne ne les a signalées.

- [ ] **Dupe kamas via changement de perso** (banque) — cf. §0.
- [ ] **Briser les familiers en runes** (générateur de runes gratuit). → *réparé chez eux.*
- [ ] **Brisage de boucliers % résistance mêlée/distance** en libre (générateur de runes précieuses). → *verrouillé exprès derrière le farm dj.*
- [ ] **Achat de quantités monstrueuses** (99999…) qui casse la map (validation d'entrée). → cf. §4.
- [ ] **Exos abusifs** (25 % dommage distance) obtenus par bug puis cachés en inventaire. → *nerfé à 3 %.*
- [ ] **Items échangés perdus au reboot** (rollback selon le timing de save) — risque de perte **ou** de duplication. → *à sécuriser.*
- [ ] **Reflets oniriques (monnaie Songe) droppent hors Songe.** → *réparé (spécifique à leur contenu Songe, `[–]` probable chez nous).*
- [ ] **Full-vie à chaque début de combat** : confort assumé chez eux, mais trou économique potentiel (tue le marché des soins/pains). → *choix de design, à trancher chez nous.*

---

## Notes de lecture

- **Bugs `réparé` chez Bro'Fus = les plus fiables** : ce sont des bugs confirmés de l'émulateur partagé, quelqu'un les a vus ET corrigés. Prioriser leur vérification.
- **Le pattern le plus important** : *état de sort déclaré en base mais jamais accordé par le code* (cas Glas / état 707). C'est exactement la nature de notre `ALT-043` (ultime Osamodas orphelin). Ça mérite un **audit systématique classe par classe** côté Alteria.
- **Différences de contenu** : Bro'Fus a du custom qu'on n'a pas (Songes infinis, Prestige/Oméga, VIP, boutique ogrines). Les bugs liés = `[–]` chez nous, sauf si on ajoute ces features.
- **Ce qu'on ne peut pas vérifier depuis le code seul** : le mieux reste de **reproduire en jeu** (serveur démarré) — comme pour vos fiches trouvées en jouant. Ce document sert de **liste de courses** pour ces sessions de test.
