<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:56 a partir du squelette de Giny.Core,Giny.ORM (70 fichiers) ; relue par Claude avant usage -->

# Module : socle-core-et-orm

## Role en une phrase

Fournit les fondations infrastructurelles du serveur : réseau TCP big-endian, pool d'identifiants, timers, logging, et l'ORM maison qui gère la persistance MySQL via des attributs réfléchis.

## Fichiers cles

| Fichier | Rôle |
|---|---|
| `Giny.Core/Network/TcpServer.cs` | Écoute TCP, accepte les connexions entrantes |
| `Giny.Core/Network/Client.cs` | Base abstraite du client connecté, envoie des NetworkMessage |
| `Giny.Core/Network/Messages/ProtocolMessageManager.cs` | Routage des messages par ID, instantiation via reflection |
| `Giny.Core/IO/BigEndianReader.cs` | Lecture binaire big-endian (VarInt, UTF, etc.) |
| `Giny.ORM/DatabaseManager.cs` | Connexion MySQL, création/lecture/suppression de tables |
| `Giny.ORM/TableManager.cs` | Conteneur in-memory des records par table, sérialisation |
| `Giny.ORM/IO/DatabaseWriter.cs` | Génère les INSERT/UPDATE à partir des attributs [Primary]/[Update] |
| `Giny.ORM/IO/DatabaseReader.cs` | Charge les lignes MySQL et les hydrate en IRecord |
| `Giny.ORM/Cyclic/CyclicSaveTask.cs` | Sauvegarde cyclique différée des records modifiés |
| `Giny.Core/Pool/UniqueIdProvider.cs` | Distribution d'IDs uniques (Pop/Push) |
| `Giny.Core/DesignPattern/StartupInvoker.cs` | Orchestration du démarrage via [StartupInvoke] avec priorités |
| `Giny.Core/Logger.cs` | Logging statique multi-canaux (Flags enum Channels) |

## Points d'entree

- **`TcpServer.Start()`** — point d'entrée réseau ; déclenche l'acceptation de connexions.
- **`ProtocolMessageManager.Initialize()`** — appelé au boot pour indexer toutes les classes `NetworkMessage` et leurs handlers via `[MessageHandlerAttribute]`.
- **`StartupManager.Initialize()`** — invoque les méthodes décorées `[StartupInvoke]` dans l'ordre de priorité.
- **`DatabaseManager.Initialize()`** — ouvre la connexion MySQL et charge les tables.
- **`CyclicSaveTask.Save()`** — flush périodique des modifications vers la base.

## Tables et donnees touchees

a verifier — ce module définit les attributs (`[Table]`, `[Primary]`, `[Update]`, `[Container]`, `[Ignore]`, `[Blob]`, `[TypeOverride]`) et les moteurs de persistance, mais ne déclare aucune table métier. Les tables réelles sont définies dans les assemblages applicatifs.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

Aucun fichier OneAir n'est présent dans ce squelette. Ce module est 100 % Giny.Core + Giny.ORM, indépendamment de la couche Alteria.

## Ce qu'il faut savoir pour deboguer ici

- **Endian** : tout le protocole est big-endian ; un `ReadInt` qui retourne des valeurs aberrantes signale souvent une confusion endianness ou un décalage d'offset dans le `BigEndianReader`.
- **Pool d'IDs** : `UniqueIdProvider.Pop()` n'est pas thread-safe par conception ; un double-Pop concurrentiel produit des IDs dupliqués. Vérifier les verrous côté appelant.
- **ORM reflection** : toute propriété publique d'un record devient une colonne. Une propriété ajoutée sans migration SQL = erreur SQL silencieuse ou crash. Vérifier `TableDefinitions` via `TableManager.GetDefinition(type)`.
- **CyclicSaveTask** : si `Save()` n'est jamais appelé (crash avant le timer), les modifications sont perdues. Logger le nombre d'éléments en file à chaque cycle.
- **StartupInvoke** : un handler en priorité basse qui dépend d'un singleton initialisé plus tard peut recevoir une `NullReferenceException`. Vérifier l'ordre de `StartupInvokePriority`.
- **ProtocolMessageManager** : si `BuildMessage` retourne null, le message inconnu est silencieusement ignoré. Activer le canal `Channels.Log` pour voir les IDs non mappés.

## Commandes de chat exposees

Aucune commande `[ChatCommand]` n'est définie dans ce module — il s'agit du socle, sans exposition chat.
