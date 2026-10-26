<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:54 a partir du squelette de Servers/Giny.Auth (22 fichiers) ; relue par Claude avant usage -->

# Module : auth

## Role en une phrase
Serveur d'authentification central : identifie les comptes, gère la file d'attente de connexion, distribue les tickets aux serveurs monde via IPC et expose une API web (authentification, enregistrement, version launcher).

## Fichiers cles

| Chemin | Rôle |
|--------|------|
| `Handlers/ConnectionHandler.cs` | Cœur du flux d'identification (login, sélection serveur, choix de nickname) |
| `Network/AuthClient.cs` | Session client : tickets, chiffrement, messages de succès/échec |
| `Network/ConnectionQueue.cs` | File d'attente de connexion avec tâche background |
| `Network/IPC/IPCClient.cs` / `IPCServer.cs` | Communication bidirectionnelle Auth ↔ World |
| `Handlers/IPCHandler.cs` | Réception des requêtes IPC (statut, création/suppression de perso, reset) |
| `Records/AccountRecord.cs` | Accès BDD table `accounts` |
| `Records/WorldCharacterRecord.cs` | Accès BDD table `world_characters` (cache compte→perso) |
| `Records/WorldServerRecord.cs` | Accès BDD table `world_servers` |
| `Web/Controllers/AccountController.cs` | Endpoints REST `/auth` et `/register` |
| `Program.cs` | Séquence de démarrage (DB, protocole, patches, commandes console) |

## Points d'entree

- **Réseau client** : `AuthServer` (singleton) écoute le port auth ; chaque socket crée un `AuthClient`.
- **Réseau IPC** : `IPCServer` (singleton) ; chaque serveur monde se connecte.
- **Web API** : `WebApi.Start()` → `AccountController`, `VersionController`.
- **Console** : `AuthCommands` (commande `clear`).
- **Démarrage** : `Program.cs` via attributs `[StartupInvoke]` ordonnés par priorité.

## Tables et donnees touchees

- `accounts` (base `giny_auth`) — identifiants, rôle, mot de passe.
- `world_characters` (base `giny_auth`) — cache personnage ↔ compte ↔ serveur.
- `world_servers` (base `giny_auth`) — liste des serveurs monde disponibles.
- `beta_whitelist` (base `giny_auth`) — liste blanche bêta (OneAir).

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

| Fichier | Rôle |
|---------|------|
| `Handlers/OneAirLoginThrottle.cs` | Anti-bruteforce : verrouille IP + compte après N échecs |
| `Handlers/OneAirPasswordHash.cs` | Hachage/vérification des mots de passe + migration transparente (`CheckAndUpgrade`) |
| `Managers/OneAirBetaWhitelist.cs` | Contrôle d'accès bêta par nom de compte ; gère le schéma `beta_whitelist` |
| `Managers/OneAirClientVersion.cs` | Extraction et vérification de la version client encodée dans le champ mot de passe |

## Ce qu'il faut savoir pour deboguer ici

- **File d'attente** : si un client reste bloqué à l'écran "connexion", vérifier `ConnectionQueue.CreateTask()` — la tâche background doit tourner ; sinon le client n'est jamais défilé.
- **IPC silencieux** : un serveur monde déconnecté laisse `IPCServer.IsWorldConnected(id)` à `false` ; le client reçoit `OnSelectedServerRefused`. Logguer dans `IPCClient.OnConnectionClosed`.
- **Mot de passe** : `OneAirPasswordHash.CheckAndUpgrade` fait un upgrade in-place ; si le hachage stocké est en clair, la première connexion le migre. Vérifier que la colonne n'est pas tronquée.
- **Version client** : `OneAirClientVersion.ExtractVersion` lit le champ password comme version ; si le client envoie un vrai mot de passe, la connexion échoue silencieusement.
- **Bugs liés** : ALT-038, DOF-012, DOF-014 (voir `suivi/BUGS.md`) concernent ce module.
- **API web** : `AccountController.Auth` retourne un objet `Account` ou `null` — pas de code d'erreur détaillé ; ajouter un log si le client launcher ne remonte pas le reason.

## Commandes de chat exposees

Aucune commande `[ChatCommand]` n'est définie dans ce module. Les commandes disponibles sont :
- **Console** : `clear` (réinitialise la console).
- **Web** : `POST /auth`, `POST /register`, `GET /launcher`.
