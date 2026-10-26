<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:49 a partir du squelette de Servers/Giny.World/Managers/Web,Servers/Giny.World/Web,Servers/Giny.World/Api (14 fichiers) ; relue par Claude avant usage -->

# Module : pont-web-et-audit

## Role en une phrase
Pont bidirectionnel entre le panel web Go (couche OneAir/Osatopia) et le serveur World : exécution d'actions live, journal des actions non gérées, droits staff et API d'audit en lecture seule.

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)

| Chemin | Rôle |
|--------|------|
| `Managers/Web/OneAirActionPoller.cs` | Boucle de polling des actions envoyées par le panel Go vers la table `actions` |
| `Managers/Web/OneAirCommandBridge.cs` | Interprète et exécute le payload reçu ; `DumpCatalog` génère la liste des commandes disponibles |
| `Managers/Web/OneAirUnhandledLogger.cs` | Journalise toute action que le serveur ne traite pas (items, sorts, interactifs, échanges, NPC) dans `unhandled_log` |
| `Managers/Web/OneAirStaffPanel.cs` | Envoie l'état du staff à un joueur et expose la commande `/oneairstaff` |
| `Managers/Web/OneAirStaffRights.cs` | Gère la résolution des droits par rôle (`staff_rights`) et invalide le cache |
| `Managers/Web/OneAirActivityFeed.cs` | Alimente la table `activity` (XP gagnée, fins de combat) |
| `Web/Controllers/OneAirAuditController.cs` | Endpoints de lecture : résumé, effets, objets, porteurs, sorts, mondes, donjons, placement, classes |
| `Web/Controllers/ReloadController.cs` | Permet de recharger les tables NPC et items à chaud |
| `Web/WebApi.cs` | Point de démarrage de l'API HTTP (StartupInvoke) |
| `Api/FightEventApi.cs` | Crochets de combat (début, fin, placement, mort de monstre, validation de sort) |
| `Api/InventoryEventApi.cs` | Crochets d'équipement/déséquipement d'objets |

## Points d'entree (classes/methodes par lesquelles on arrive : handlers, managers, commandes)

- `OneAirActionPoller.Start()` — lancé au démarrage, démarre la boucle
- `OneAirCommandBridge.Run(payload)` — appelé par le poller pour chaque action
- `OneAirSettings.Initialize()` — StartupInvoke Last, charge `oneair_settings`
- `OneAirStaffPanel.StaffCommand` — commande chat `/oneairstaff`
- `OneAirStaffRights.EnsureSchema()` / `OnCharacterConnected`
- `OneAirUnhandledLogger.Start()` — s'abonne aux hooks
- `WebApi.Start()` — expose les routes HTTP
- `FightEventApi` / `InventoryEventApi` / `CharacterEventApi` — hooks internes Giny

## Tables et donnees touchees (uniquement les tables connues listees ou visibles via [Table(...)] ; sinon 'a verifier')

`actions`, `unhandled_log`, `staff_rights`, `oneair_settings`, `activity`, `admin_log`

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

Tous les fichiers sous `Managers/Web/` constituent la couche OneAir : poller d'actions, bridge de commandes, journalisation des non-gérés, droits staff, feed d'activité et configuration. Les contrôleurs sous `Web/Controllers/` exposent la surface HTTP consommée par le panel Go.

## Ce qu'il faut savoir pour deboguer ici (3 a 6 puces concretes : ou logger, quoi verifier en base, pieges visibles dans le code)

- **Poller bloqué** : si `OneAirActionPoller` ne tourne plus, vérifier la colonne `status` dans `actions` pour détecter un blocage en état intermédiaire.
- **Droits staff non appliqués** : `OneAirStaffRights.Invalider()` doit être appelé après toute modification de `staff_rights` ; sinon le cache est périmé jusqu'au reconnexion.
- **Journal vide** : `OneAirUnhandledLogger` ne loggue que si la boucle `Start()` a bien été lancée ; vérifier que le hook s'est abonné au démarrage (ordre des StartupInvoke).
- **Commande inconnue** : `OneAirCommandBridge.Run` renvoie une chaîne d'erreur si le payload ne matche pas le catalogue ; utiliser `DumpCatalog` pour lister les actions reconnues.
- **Fiches bug** : ALT-025, ALT-037, ALT-047 documentent des cas de non-gestion liés à ce module — consulter `registre alterya-doc/suivi/BUGS.md` avant de modifier.
- **API audit** : les routes de `OneAirAuditController` sont en lecture seule mais touchent des vues potentiellement lourdes ; surveiller les temps de réponse si la base grossit.

## Commandes de chat exposees ([ChatCommand] visibles, avec le role requis)

- `/oneairstaff` — rôle `Moderator` — ouvre le panneau staff in-game (envoi d'état, navigation)
