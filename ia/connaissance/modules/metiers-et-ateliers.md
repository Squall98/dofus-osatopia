<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:49 a partir du squelette de Servers/Giny.World/Managers/Jobs (6 fichiers) ; relue par Claude avant usage -->

# Module : metiers-et-ateliers

## Role en une phrase

Gère les recettes d'artisanat (Bestiologue, Megalteration), les compétences de métiers, et l'ouverture des ateliers en ville et à Temporis.

## Fichiers cles

| Fichier | Rôle |
|---|---|
| `Managers/Jobs/OneAirBestiologueCommands.cs` | Expose les commandes de chat d'accès aux métiers (bestiologue, megaltere, bestiomat, atelier admin). |
| `Managers/Jobs/OneAirBestiologueRecipes.cs` | Charge et met en cache les recettes Bestiologue au démarrage (priority SixthPath). |
| `Managers/Jobs/OneAirCityWorkshops.cs` | Détecte l'arrivée d'un joueur dans une case d'atelier de ville et force l'ouverture de l'interface. |
| `Managers/Jobs/OneAirJobSkills.cs` | Fournit les `SkillActionDescription[]` d'un métier selon son niveau. |
| `Managers/Jobs/OneAirMegalterationRecipes.cs` | Charge les recettes de Megalteration et expose la commande `/mega`. |
| `Managers/Jobs/OneAirTemporisWorkshops.cs` | Gère les ateliers spécifiques à Temporis (classe interne `Workshop`). |

## Points d'entree

- **Commandes de chat** : `OneAirBestiologueCommands` (InfoCommand, OpenMegaltereCommand, OpenMaterialCommand, OpenAnyWorkshopCommand) et `OneAirMegalterationRecipes.MegaCommand`.
- **Déplacement joueur** : `OneAirCityWorkshops.OnCellReached` déclenché à chaque case atteinte.
- **Initialisation serveur** : les singletons `OneAirBestiologueRecipes`, `OneAirJobSkills`, `OneAirMegalterationRecipes` et `OneAirTemporisWorkshops` via `[StartupInvoke]`.
- **Lecture des compétences** : `OneAirJobSkills.GetJobSkills` appelé par le client ou d'autres modules.

## Tables et donnees touchees

- **recipes** (4566 lignes) : stocke les recettes Bestiologue et Megalteration chargées par les singletons.
- **skills** : référence les compétences de métier servant à la résolution des `SkillActionDescription`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

Tous les fichiers ci-dessus appartiennent à la couche OneAir. Ils surchargent ou complètent le comportement de Giny vanilla :
- Les recettes sont injectées par des singletons dédiés, découplant la logique métier de l'émulateur de base.
- Les ateliers de ville et de Temporis sont gérés de manière autonome (statique et singleton respectivement), sans passer par le système vanilla de workshops.

## Ce qu'il faut savoir pour deboguer ici

- **Priorité de chargement** : tous les singletons utilisent `StartupInvokePriority.SixthPath`. Si un singleton échoue silencieusement, les recettes seront vides en jeu — vérifier les logs de démarrage.
- **OnCellReached** : `OneAirCityWorkshops.Ensure()` est le point critique ; si la case n'est pas reconnue, l'atelier ne s'ouvre pas. Vérifier la correspondance avec les coordonnées en base.
- **Niveau de métier** : `GetJobSkills(jobId, jobLevel)` renvoie un tableau vide si le niveau n'est pas trouvé dans `skills` — piège fréquent après import de données.
- **Admin vs Player** : `/atelier` prend un `skillId` en paramètre et est restreint à `Administrator` ; utile en prod pour tester sans compter.
- **Classe interne Workshop** : dans `OneAirTemporisWorkshops`, la classe `Workshop` est `private sealed` ; son état n'est visible qu'intérieurement, ce qui complique le debug.

## Commandes de chat exposees

| Commande | Rôle requis | Action |
|---|---|---|
| `/bestiologue` | Player | Affiche les infos Bestiologue. |
| `/megaltere` | Player | Ouvre l'interface de Megalteration. |
| `/bestiomat` | Player | Ouvre l'interface des matériaux. |
| `/mega` | Player | Ouvre l'interface Megalteration (commande raccourcie). |
| `/atelier <skillId>` | Administrator | Force l'ouverture de n'importe quel atelier (debug). |
