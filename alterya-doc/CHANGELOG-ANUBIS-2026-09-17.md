# Changelog d'Anubis — 17 septembre 2026

Publié par **anubis.hystoria** dans `#🛡️｜staff` le 17 septembre 2026 entre 23 h 35 et 23 h 38,
en quatorze messages. Retranscrit ici intégralement, regroupé par thème, sans rien retirer.

> **Ce que ce document est, et n'est pas.** C'est le relevé de ce qu'Anubis annonce avoir fait
> sur **sa** version du serveur et du client. Rien n'a été vérifié en jeu de notre côté, et
> rien n'a encore été déposé : au moment où il poste, il annonce l'upload du client et du
> serveur « demain ». Tant qu'on n'a pas les sources, on ne peut ni contrôler ni fusionner.

Source : https://discord.com/channels/1536365293088153683/1537922246058844160/1550289037019844732
Sauvegarde locale : `D:\Backup Discord\Alterya\2026-09-18\salons\staff\`

---

## Sommaire

- [Nouveautés](#nouveautés)
  - [La barre Altérya](#la-barre-altérya)
  - [Animations de combat au choix](#animations-de-combat-au-choix)
  - [Les équipements Rayonnants](#les-équipements-rayonnants)
  - [Hôtel de vente depuis la barre](#hôtel-de-vente-depuis-la-barre)
- [Équipement et inventaire](#équipement-et-inventaire)
- [Économie et échanges](#économie-et-échanges)
- [Combat](#combat)
- [Carte](#carte)
- [Chat](#chat)
- [Groupes, guildes et alliances](#groupes-guildes-et-alliances)
- [Connexion et compte de jeu](#connexion-et-compte-de-jeu)
- [Serveur : stabilité et performances](#serveur--stabilité-et-performances)
- [Launcher](#launcher)
- [Site et compte](#site-et-compte)
- [Serveurs, bot Discord et outils](#serveurs-bot-discord-et-outils)
- [Ce qu'il annonce pour la suite](#ce-quil-annonce-pour-la-suite)
- [Ce qui nous concerne directement](#ce-qui-nous-concerne-directement)

---

## Nouveautés

### La barre Altérya

Remplace l'ancienne grille de boutons par une barre horizontale en haut à droite, rangée
par thème :

| Groupe | Contenu |
|---|---|
| Progression | Accueil, Profil, Tour du Monde, Classement |
| Collection | Mes altérés, Couveuse, Enclos, Reliques, Compagnon |
| Communauté | Événements, Percepteurs |
| Boutique | Boutique, Hôtel de vente |

Chaque bouton ouvre la même fenêtre qu'avant.

- **Pastilles de notification** : ambre sur la Couveuse pendant une incubation (temps restant
  au survol), verte quand l'œuf est prêt, rouge avec le nombre d'événements en cours.
- **Manipulation** : déplaçable par la poignée `⋮⋮`, repliable d'un clic sur le médaillon,
  remise en place d'un double-clic sur la poignée. L'étoile en haut à droite la masque
  complètement. Elle garde sa place d'une session à l'autre.
- **Réglages** (engrenage au bout de la barre) : orientation horizontale ou verticale (en
  vertical elle s'accroche en haut ou en bas), et taille petit, moyen ou grand.

Corrections apportées dans le même lot :

- Le menu des réglages se ferme dès qu'on fait un choix.
- La barre n'apparaît plus par-dessus l'écran de chargement.
- Trois causes de petites saccades supprimées : animation d'éclosion qui tournait en
  arrière-plan, couveuse vide redessinée en boucle, à-coup à l'ouverture d'une fenêtre
  très illustrée.

### Animations de combat au choix

Nouveau bouton `▶` en haut à droite, à côté de l'étoile et de « Prêt automatique ».
Un clic ouvre un menu à trois choix :

- **Normales** : rien ne change.
- **Sans animation** : gestes des sorts, projectiles, effets visuels, coups encaissés,
  éclats critiques et morts sont sautés. Dégâts, soins, états et invocations s'affichent
  aussitôt.
- **Accélérées** : ces mêmes animations sont jouées 50 % plus vite.

Les **déplacements** ne changent dans aucun mode. Le choix est mémorisé et ne s'applique
qu'au joueur qui l'a fait.

### Les équipements Rayonnants

Chaque équipement du jeu (coiffes, capes, amulettes, anneaux, ceintures, bottes, boucliers,
armes) existe désormais en version **Rayonnante**, reconnaissable à son nom doré et à son
halo doré dans l'inventaire, l'infobulle, l'hôtel de vente et les échanges.

- Caractéristiques offensives et utilitaires **33 % plus élevées** que le modèle
  (10 à 20 devient 13 à 27).
- **Identiques au modèle** : Vitalité, PA, PM, Portée, toutes les résistances, les dommages
  de base des armes et les malus (jamais aggravés).
- **Ne se fabrique pas** : s'obtient uniquement en butin.
- Compte dans la panoplie de son modèle. Impossible de porter un anneau et son jumeau
  rayonnant en même temps.
- À l'hôtel de vente, apparaît dans la même catégorie que son modèle.

### Hôtel de vente depuis la barre

Nouvelle case **Hôtel de vente** dans le groupe Boutique. Un clic déroule les **sept hôtels**
du serveur : Équipements, Consommables, Ressources, Créatures, Âmes, Runes, Cosmétiques.
Achat et vente, où qu'on soit, hors combat.

- **Correctif** : un objet mis en vente pouvait ne pas apparaître côté achat après une
  recherche par nom. Corrigé pour les sept hôtels.
- Les cosmétiques sont maintenant rangés dans l'hôtel des Cosmétiques.

---

## Équipement et inventaire

- **Objets équipés** : ils ne peuvent plus être vendus à un PNJ, mis à l'hôtel de vente,
  déposés en banque ou au coffre de guilde, brisés, forgemagés ni consommés. Il faut les
  déséquiper d'abord. *Cela fermait une source d'objets et de kamas illimités.*
- **Chaque objet dans son emplacement** : le serveur vérifie qu'une amulette va au cou, un
  anneau aux doigts, un Dofus dans un emplacement de Dofus. Un objet mal placé est rangé
  dans l'inventaire à la connexion suivante ; rien n'est perdu.
- **Piles d'objets** : une faille de duplication par découpe de piles est fermée.
- **Objets vivants et mimibiotes** : un objet vivant ne se nourrit plus que d'objets du type
  qu'il habille, et jamais au-delà de son maximum.
- **Consommables** : un consommable resté équipé ne peut plus être utilisé à l'infini.

---

## Économie et échanges

### Hôtel de vente

- Une faille permettait de multiplier les objets d'un lot en changeant son prix. Désormais
  **modifier un lot ne change que son prix** ; pour vendre une autre quantité, il faut
  retirer le lot et le remettre en vente.
- Deux actions simultanées sur le même lot (deux achats, ou un achat pendant que le vendeur
  le retire) sont traitées l'une après l'autre. La seconde reçoit « objet déjà vendu ».

### Échanges entre joueurs

- Seule la personne invitée peut accepter une demande d'échange ou de défi.
- Quand les deux partenaires valident au même instant, l'échange ne peut plus être exécuté
  deux fois. L'objet ou la somme est toujours retiré **avant** que la contrepartie arrive.
- **Anti-arnaque** : si l'offre change, une validation envoyée dans la seconde et demie qui
  suit est ignorée. Il faut relire l'offre et recliquer sur « Valider ».
  *Ferme l'arnaque du retrait de dernière seconde.*
- Impossible de s'inviter soi-même en échange, ou de demander un échange depuis ou vers un
  combat.
- Pendant qu'une fenêtre d'échange, de banque ou d'atelier est ouverte, il n'est plus
  possible de dissocier un apparat ou un objet vivant, de nourrir un familier, de changer
  l'apparence d'un objet vivant ni d'utiliser un mimibiote. *Faille de duplication.*

### Prix et paiements

- **Troc avec les PNJ** : ce que le PNJ propose correspond exactement à ce qui a été déposé
  au moment de valider. Un calcul d'arrondi donnait parfois plus que prévu.
- **Boutiques à Osatons** (Jeannot, Sta Nota, cosmétiques) : calcul de prix erroné sur les
  grosses quantités corrigé. Prix et catalogues inchangés.
- **Paiements en Osatons et en certificats** (méditation des IV, éveil, enclos, Ascension,
  reliques, thèmes du havre-sac, compagnons) : tout ou rien. Si un achat échoue en cours de
  route, ce qui a déjà été retiré est rendu automatiquement.
- **Boutique en jeu** : achats traités un par un par compte, quantités plafonnées, et si une
  livraison échoue les ogrines sont remboursées.
- **Bateaux vers les îles** : la traversée est de nouveau payante.
- **Événements kamas ×2** : le bonus ne s'applique plus aux échanges entre joueurs ni aux
  retraits de banque.
- **Vrombilette** : elle s'achète à l'unité, comme prévu.

### Récompenses et objets liés

- **Récompenses uniques** (Songes, couveuse, Tour du Monde, succès et paliers de la frise,
  reliques, Ascension, saisons) : enregistrées **avant** d'être versées. Un double-clic ou
  une coupure au mauvais moment ne crée plus de doublon ; si l'enregistrement échoue, rien
  n'est perdu.
- **Brisage et caisses** : l'objet est retiré de l'inventaire avant que le résultat arrive.
- **Badges de relique et familier compagnon** : liés au personnage. Ils ne s'échangent plus,
  ne se vendent plus, ne se déposent plus, ne se brisent plus en runes — mais restent
  récupérables s'ils disparaissent.
- **Équipe d'altérés** : seuls les altérés réellement possédés peuvent y entrer.

### Percepteurs, coffres et ateliers

- **Percepteurs** : ils obéissent maintenant aux rangs de la guilde. **Récolter** demande le
  droit de prendre dans le coffre de guilde (le poseur et le meneur le peuvent toujours) ;
  **poser** demande le droit d'y déposer. Une récolte ne se verse qu'une fois.
- **Coffre de guilde et ateliers** : plus d'ouverture en combat.
- **Forgemagie** : l'atelier n'accepte que ce qu'il est censé modifier — amulettes, anneaux,
  ceintures, bottes, coiffes, capes, sacs à dos, boucliers et armes.
- Déposer un objet à l'atelier est limité à la quantité réellement possédée.
- **Havre-sac** : en sortant, on revient là où on était — plus de retour vers une salle de
  donjon quittée depuis longtemps. Il ne s'ouvre plus en combat.

---

## Combat

- **Fin de tour** : une fois le tour terminé, plus aucune action ne passe jusqu'au suivant.
  Une faille permettait d'agir pendant la transition.
- **Déplacements** : vérifiés case par case par le serveur. Impossible de traverser un
  obstacle ou un combattant ; chaque case coûte ses PM et déclenche les pièges posés dessus.
- **Placement** : uniquement sur les cases de son équipe. L'échange de place ne fonctionne
  qu'entre coéquipiers, et le joueur sollicité doit accepter. On ne peut plus déplacer un
  adversaire ou un monstre.
- **Chef d'équipe** : plus d'exclusion une fois le combat commencé ; les options d'équipe
  sont réservées au chef pendant le placement ; le choix des défis ne peut plus prolonger le
  placement indéfiniment.
- **Défis** : un défi ne se valide plus après le début du combat.
- **Invisibilité** : un personnage invisible ne peut plus parcourir plus de cases que ses PM.
  Un sort ne peut plus être « verrouillé » sur un adversaire invisible : il faut viser une
  case.
- **Spectateurs** : l'option « bloquer les spectateurs » est enfin respectée, et les
  observateurs déjà présents sont renvoyés dès qu'elle est activée.
- **Rythme** : un joueur ne peut plus ralentir volontairement les tours des autres.
- **Agression** : un groupe de monstres ne peut plus lancer deux combats en même temps, et
  on ne peut plus agresser en étant déjà en combat.
- **Fin de combat** : les récompenses ne sont distribuées qu'une fois, et un combat ne peut
  plus démarrer deux fois.
- **Fenêtres interdites en combat** : banque, hôtel de vente, boutiques, ateliers, zaaps et
  dialogues de PNJ. Le client ne le proposait pas ; c'est maintenant aussi refusé côté
  serveur.
- **Stabilité** : les actions simultanées d'un même combat sont traitées dans l'ordre. Plus
  de combats figés ni de tours sautés, et un joueur ne reste plus bloqué « en combat » après
  la fin d'un affrontement.
- **Un combat ne gèle plus sur une erreur** : quand un monstre rencontrait une erreur pendant
  son tour, le combat restait figé jusqu'à 30 secondes, parfois définitivement. Le tour passe
  désormais tout de suite.
- **Monstres plus rapides à décider** : conditions des sorts, déclencheurs des effets et
  trajets sont calculés une fois au lieu d'être recalculés sans cesse.

---

## Carte

- **Déplacements hors combat** vérifiés par le serveur : trajet continu, cases praticables,
  vitesse réaliste. Plus de « saut » d'un point à l'autre d'une carte.
  → *Si un personnage revient brièvement à sa position de départ, le signaler au staff avec
  le nom de la carte.*
- **Changement de carte** : uniquement depuis le bord, dans la bonne direction. Les
  raccourcis qui contournaient portes, gardiens et zones fermées sont fermés.
  → *Si un passage habituel ne fonctionne plus, donner les coordonnées des deux cartes.*
- **Éléments interactifs** (zaaps, portes, ateliers, ressources) : ils s'utilisent de près,
  à 3 cases au plus.
- **Zaap portatif** : il ne permet plus d'enregistrer son point de retour n'importe où. Il
  faut se trouver sur une carte qui possède un zaap. Depuis le havre-sac, rien ne change.
- **« Rejoindre » à Incarnam** : réservé aux amis mutuels. Un joueur qui vous ignore ne peut
  pas être rejoint.
- **Ressources** : une ressource ne reste plus bloquée « en cours d'utilisation » après un
  incident, et le personnage n'est plus coincé « occupé ».
- **Monstres** : certaines cartes faisaient réapparaître des groupes plus souvent que prévu.
  Corrigé.
- **Cartes peuplées plus légères** : arriver sur une carte très fréquentée, changer
  d'équipement ou voir apparaître un groupe coûte moins cher au serveur.

---

## Chat

- **512 caractères** au plus par message ; mise en forme cachée, faux liens et caractères
  invisibles retirés. Les liens normaux (position, objet, succès, quête, monstre, titre,
  guilde, alliance) fonctionnent toujours.
- **Anti-flood** : trop de messages d'affilée impose quelques secondes de pause ; répéter
  exactement le même message sur un canal public est bloqué un court instant ; le canal
  Débutants impose quelques secondes entre deux messages.
- **Objets liés** : un objet affiché dans le chat est toujours la copie exacte de celui qu'on
  possède. Fini les faux jets. *Vérifier quand même l'objet dans la fenêtre d'échange avant
  de valider.*

---

## Groupes, guildes et alliances

- **Groupe** : seul le meneur peut céder sa place ; quand il part, un autre membre devient
  meneur. Le meneur qui se retire lui-même quitte proprement le groupe. Impossible d'inonder
  quelqu'un d'invitations ou d'inviter un joueur qui vous ignore. Le détail d'un groupe n'est
  visible que par ses membres et ses invités.
- **Guilde** : les rangs respectent la hiérarchie. Un membre qui n'est pas meneur ne gère que
  les rangs inférieurs au sien, ne peut pas changer son propre rang ni donner un droit qu'il
  n'a pas. On ne peut exclure qu'un membre de rang **inférieur** au sien.
- **Alliance** : la fondation exige l'autel du Temple et l'Alliogemme ; seul le chef de la
  guilde fondatrice éjecte une guilde ; seul l'invité répond à une invitation (l'inviteur
  peut seulement annuler) ; si la guilde fondatrice part, la plus ancienne guilde restante
  prend le relais.
- **Invitations** : une invitation de guilde ou d'alliance attend la réponse à la précédente.
  Fini les rafales qui bloquaient des joueurs.
- **Noms** : les noms de personnage, de guilde et d'alliance qui imitent l'équipe (Admin,
  Modérateur, Staff, Altérya…) sont refusés ; deux personnages ne peuvent plus obtenir le
  même nom en le demandant au même instant ; noms de rangs, messages et bulletins sont
  bornés. Les noms existants ne changent pas.
- **Amis** : les informations d'un ami connecté (personnage, niveau, guilde, en combat) ne
  sont visibles que si l'ajout est **mutuel**. Ignorer un joueur ne dit plus s'il est
  connecté. **Les membres du staff connectés ne sont plus signalés aux joueurs** : pour les
  contacter, passer par Discord.
- **Divers** : réinitialisation des caractéristiques hors combat, quelques secondes entre
  deux ; émotes et raccourcis limités à ce qui a été appris ; message d'aide des commandes
  simplifié (`.renommer <name>`).

---

## Connexion et compte de jeu

- **Serveur de connexion** : faille corrigée qui pouvait donner accès à un compte sans son
  mot de passe. Les identifiants habituels continuent de fonctionner.
- **Une seule session par compte** : en cas de reconnexion après une coupure, l'ancienne
  connexion est fermée automatiquement. *Ferme une porte à la duplication.*
- **Ticket de passage** vers le serveur de jeu : impossible à deviner, lié à la connexion,
  valable **2 minutes**. Rester trop longtemps sur la sélection du serveur oblige à se
  reconnecter.
- **Anti-brute-force** : quelqu'un qui tape de mauvais mots de passe sur un compte ne peut
  plus en empêcher le propriétaire de se connecter — la protection vise l'adresse de
  l'attaquant, pas le compte.
- **File de connexion** : une seule personne ne peut plus bloquer la connexion de tous.
- **Inactivité** : déconnexion après **4 heures sans aucune action**, comme sur les serveurs
  officiels.
- **Sanctions** : un bannissement ou un retrait de droits s'applique en moins d'une minute,
  même en cours de partie, et ferme toutes les sessions du compte.
- **Personnages** : quota par compte respecté, plus de noms en double, et un personnage
  encore engagé dans un combat ne peut pas être supprimé. Un client modifié ne peut plus
  supprimer un personnage déjà sélectionné, ni en sélectionner deux à la fois.
- **Connexions instables** (Wi-Fi, 4G) : les messages découpés en plusieurs morceaux ne font
  plus tomber la connexion.
- **Outils de bêta et commandes du staff** : réservés à l'équipe, plus activables par erreur
  sur un serveur ouvert.
- Le **statut VIP** est de nouveau renvoyé après une reconnexion.

---

## Serveur : stabilité et performances

- **Combats et changements de carte plus réactifs** : le serveur envoyait ses petits messages
  par paquets retardés, ce qui pouvait créer des micro-saccades même sans aucune charge. Ils
  partent maintenant immédiatement.
- **Sauvegarde à l'arrêt** : le serveur enregistre toute la progression au moment où il
  s'arrête (maintenance, mise à jour). Fini les minutes de jeu perdues à un redémarrage.
- **Sauvegarde automatique** : plus rapide, par lots, regroupe ses écritures et bloque moins
  le jeu. Une modification faite pile pendant une sauvegarde n'est plus oubliée. Si une
  écriture échoue, elle est réessayée à la suivante.
- **Moins de latence quand il y a du monde** : un message envoyé à plusieurs joueurs (carte
  peuplée, combat, groupe, guilde) est préparé une seule fois ; le serveur échange moins avec
  la base pendant les actions courantes ; les PNJ et leurs « ! » de quête s'affichent plus
  vite à l'arrivée sur une carte.
- **Plus de gel** : une erreur de lecture de la base ne fige plus le serveur ; en cas de
  problème au démarrage, il redémarre seul.
- **Plus de personnages fantômes** : un joueur qui se déconnecte disparaît toujours de la
  carte, ses invitations de groupe sont annulées, et il est bien signalé hors ligne à son
  alliance.
- **Mémoire** : le serveur libère la mémoire gaspillée pendant son chargement et consomme
  moins au repos.
- **Base de données** : inventaires et personnages sur un moteur résistant aux arrêts
  brutaux ; garde-fous refusant les montants impossibles ; noms de personnage et emails
  uniques ; données orphelines archivées puis retirées.
- **Données mieux protégées** : une coupure passagère de la base ne peut plus faire
  « disparaître » un compagnon, des reliques ou un trousseau jusqu'au redémarrage. En cas de
  plantage, le serveur tente une dernière sauvegarde avant de s'arrêter.

> Anubis précise : « Aucun de ces points ne change le gameplay. »

---

## Launcher

- 🔑 **Le launcher enregistrait le mot de passe dans ses fichiers de logs.** C'est corrigé.
  **Quiconque a déjà envoyé ses logs au support doit changer son mot de passe depuis le
  site.**
- Échanges avec les serveurs **obligatoirement chiffrés** ; un réglage modifié sur le PC ne
  peut plus rediriger la connexion.
- Il refuse d'installer une version plus ancienne, vérifie chaque mise à jour avant de la
  lancer et ne peut rien écrire hors du dossier du jeu. En cas de « Mise à jour refusée
  (sécurité) » : supprimer le raccourci de dossier concerné ou réinstaller, et contacter le
  support en cas de doute.
- La **clé de signature** des mises à jour est renouvelée : il faut ouvrir le launcher dans
  les prochaines semaines pour la recevoir.
- Si un autre programme gêne la connexion automatique, le launcher prévient au lieu de lancer
  le jeu.
- Sur certaines installations, le launcher relisait tout le jeu (environ 5 Go) à chaque
  nouvelle version. Il retient maintenant ce qu'il a déjà vérifié : seule la différence est
  contrôlée. Effectif à partir de la prochaine version du launcher.

---

## Site et compte

- **Changement d'email** : un lien est envoyé à la **nouvelle** adresse et l'email ne change
  qu'après ce clic (24 h) ; l'**ancienne** adresse est prévenue. *Corrige une faille de prise
  de contrôle de compte.* Si quelqu'un demande à changer l'adresse email d'un compte et que
  le propriétaire change son mot de passe comme le recommande l'email d'alerte, **la demande
  est maintenant annulée automatiquement**. De même, confirmer une nouvelle adresse invalide
  les liens « mot de passe oublié » envoyés à l'ancienne.
- **Liaison compte du site / compte de jeu** : elle exige une preuve que le compte appartient
  bien au demandeur. Si un ancien compte de jeu n'apparaît plus dans l'espace personnel,
  contacter le staff pour rattachement après vérification.
- **Mots de passe** : plus jamais enregistrés ni affichés en clair, protection renforcée
  appliquée à la prochaine connexion. Le changement de mot de passe est protégé contre les
  essais répétés.
- **Activation de compte** : liens et codes valables **48 h**. Au-delà, « Renvoyer un code ».
  Le code reçu par email reste limité à quelques essais, même face à un robot.
- **Récompense quotidienne, votes et paliers** : crédités une seule fois ; l'adresse IP n'est
  plus conservée en clair lors d'un vote. Un même vote ne peut plus être réclamé par
  plusieurs comptes.
- **Boutique d'ogrines** : seuls les paiements réellement aboutis sont crédités, et un
  paiement ne peut plus être crédité deux fois par erreur.
- **Profil public** : la fortune en kamas n'est plus visible. Personnages, niveaux, votes et
  badges le restent. La page supporte mieux les consultations répétées.
- **Réponse secrète** des comptes de jeu créés depuis le site : conservée sous forme
  d'empreinte irréversible.
- **Données personnelles** : anciennes adresses IP, liens de réinitialisation périmés et
  inscriptions jamais confirmées depuis 30 jours sont effacés automatiquement.
- Le site ne laisse plus deviner, par son temps de réponse, si un identifiant de jeu existe.
- **Panneau d'administration** : protégé contre les requêtes d'autres sites, sessions courtes
  et révocables, mot de passe redemandé pour les actions sensibles (boutique, réglages de
  récompenses, suppression de sauvegardes, actions sur les comptes), actions tracées
  nominativement, accès à la base cloisonné, sauvegardes chiffrées.
- **Site plus rapide** : statut, classements, fil de la communauté et fiches d'altérés en
  cache (quelques secondes de retard au plus, une minute pour les classements), et il ne peut
  plus rester bloqué derrière la base ou le service d'emails.

---

## Serveurs, bot Discord et outils

- Anciens **comptes de test** avec droits d'administration désactivés ; les derniers mots de
  passe stockés en clair protégés.
- **Sauvegardes** chiffrées et signées, accès restreint, conservées 7 jours et 4 semaines ;
  la restauration vérifie l'intégrité et le contenu avant d'agir.
- Les services ne tournent plus avec les droits maximum, chacun est isolé des autres, et la
  communication interne entre serveurs est protégée par un secret.
- **Bot Discord** : rôles du staff reconnus de façon fiable, hiérarchie respectée par la
  gestion des rôles, anti-spam sur les commandes.
- **Commandes du jeu** : toute nouvelle commande est relue et vérifiée automatiquement avant
  sa mise en ligne.

---

## Ce qu'il annonce pour la suite

Message du 17 septembre à 23 h 41 :

> « je vais dormir ! demain j'upload le client ici, ainsi que le serveur sur un vps
> a la foulé je ferais un github propre pour Nyka et Gueks, je vous laisserais debug, les bug
> que vous avez encore de noté et si possible les donjons thl, ca commence à etre vraiment
> très propre la »

Donc : dépôt du client dans le salon staff, serveur sur un VPS, et un dépôt GitHub propre.
Le débogage des bugs restants et des donjons très haut niveau nous revient.

**Au 18 septembre au matin, rien n'était encore déposé.** Nyx le lui a fait remarquer à
5 h 34 : « T'aurais pu l'upload avant de dormir enfoiré 😤 ».

---

## Ce qui nous concerne directement

Les points de ce changelog qui changent quelque chose pour nous, à retenir :

| Point | Pourquoi ça compte |
|---|---|
| **Percepteurs par rangs de guilde** | On avait décidé ce fonctionnement avec Gueks le 2 septembre et le moteur serveur était déjà conforme. Il faut vérifier si son implémentation recouvre la nôtre ou la remplace. |
| **Clé de signature renouvelée** | On était autonomes sur les patchs client depuis la clé obtenue en août. Si la clé change, nos outils de patch et de redéploiement signé sont à mettre à jour. |
| **Barre Altérya, animations, Rayonnants** | Ce sont des modifications du SWF client. À croiser avec nos propres patchs (vitesse de course, équipements rapides) pour éviter qu'ils s'écrasent. |
| **Staff connecté masqué** | Change la façon dont les joueurs nous contactent en jeu : plus que par Discord. |
| **Mot de passe dans les logs du launcher** | Faille réelle et déjà exploitée potentiellement. Toute personne ayant envoyé des logs au support doit changer son mot de passe. À relayer. |
| **Déplacements et transitions vérifiés serveur** | Nos fiches de bug sur les bords de carte et les connecteurs risquent de ne plus correspondre : le comportement change. À revérifier une fois les sources reçues. |
| **Bateaux redevenus payants, 4 h d'inactivité** | Changements visibles pour les joueurs, à annoncer si ce lot part en production. |

### Ce qui reste à faire de notre côté

1. **Attendre le dépôt** du client et des sources. Rien n'est vérifiable avant.
2. **Comparer** ce code avec le nôtre : plusieurs zones se recouvrent (percepteurs, combat,
   connecteurs) et le code de la VM divergeait déjà de notre copie locale.
3. **Prouver en jeu** les points qui nous concernent, un par un. « Annoncé » n'est pas
   « corrigé ».
4. **Ne rien annoncer aux joueurs** tant que ce n'est ni reçu, ni testé, ni déployé.
