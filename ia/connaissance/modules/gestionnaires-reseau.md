<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:54 a partir du squelette de Servers/Giny.World/Handlers,Servers/Giny.World/Network (44 fichiers) ; relue par Claude avant usage -->

# Module : gestionnaires-reseau

## Role en une phrase
Couche de dispatch qui reçoit les messages binaires des clients Dofus 2.69 via `WorldClient.OnMessageReceived`, les route vers les méthodes annotées `[MessageHandler]`, et gère la communication IPC avec le serveur Auth.

## Fichiers cles

| Chemin | Rôle |
|--------|------|
| `Giny.World/Network/WorldServer.cs` | Singleton : registre des clients en ligne, statut serveur, broadcast |
| `Giny.World/Network/WorldClient.cs` | Entité par connexion ; `OnMessageReceived` déclenche le dispatch |
| `Giny.World/Network/IPCManager.cs` | Singleton IPC vers Auth ; `Send`, `OnLostConnection` |
| `Giny.World/Network/IPCClient.cs` | Socket IPC ; `OnMessageUnhandled` pour les messages inter-serveurs non gérés |
| `Giny.World/Handlers/OneAir/OneAirNoopHandlers.cs` | Stubs vides (~30 messages) pour éviter le fallback unhandled |
| `Giny.World/Handlers/OneAir/OneAirMissingHandlers.cs` | Handlers partiels (ObjectDrop, CautiousMove, Mount) |
| `Giny.World/Handlers/Approach/CharacterHandler.cs` | Cycle de vie perso : liste, création, sélection, replay |
| `Giny.World/Handlers/Fights/FightsHandler.cs` | Combats tour par tour : placement, tours, sorts |
| `Giny.World/Handlers/Roleplay/Maps/MapsHandler.cs` | Déplacement, changement de carte, attaques RP |
| `Giny.World/Network/INetworkEntity.cs` | Interface de base pour toute entité réseau |

## Points d'entree
- **WorldClient.OnMessageReceived** → dispatch automatique via l'attribut `[MessageHandler]` sur chaque méthode statique.
- **IPCManager.Send** → appel sortant vers Auth (reconnexion, statut serveur).
- **AdminHandler.HandleAdminCommandMessage** → point d'entrée des commandes de chat admin.
- **ApproachHandler.HandleAuthenticationTicketMessage** → premier message post-auth (todo : world queue non implémentée).

## Tables et donnees touchees
- `unhandled_log` (catégorie `net_message`) : chaque message non dispatché y est tracé.
- Les tables métier (characters, guilds, fights, etc.) sont touchées indirectement par les handlers ; à vérifier selon chaque sous-module.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role
- **OneAirNoopHandlers** : silencie des messages OneAir sans implémentation (guild applications, haapi, sequence, etc.). Si un bug se manifeste par un silence inexpliqué, vérifier ici en premier.
- **OneAirMissingHandlers** : implémentation partielle de messages OneAir (drop d'objet, stop exchange replay).
- **OneAirFightListHandler** : spectation des combats en cours sur une carte.
- **OneAirGuildChestHandler** : coffre de guilde (contributions, onglets) — fonctionnalité propre à Alteria.
- **OneAirPresetHandler** : presets d'icônes.
- **OneAirTaxCollectorHandler** : tax collector (fonctionnalité Alteria).

## Ce qu'il faut savoir pour deboguer ici
- **Message inconnu** : observer `WorldClient.OnMessageUnhandled` ; le message atterrit dans `unhandled_log`. Ajouter un handler dédié ou un noop selon l'impact.
- **Silence suspect** : vérifier `OneAirNoopHandlers` — le message y figure peut-être comme stub vide (bugs ALT-003, ALT-008, DOF-013, DOF-015).
- **World queue** : `ApproachHandler` porte un todo explicite ; les reconnexions massives ne sont pas filetées, risque de dédoublement.
- **Déplacement** : `PathReader.ReadCell` / `GetDirection` opèrent sur des `short` codés ; un décalage d'une case vient souvent d'ici.
- **IPC coupé** : `IPCManager.OnLostConnection` ne déconnecte pas les clients par défaut ; vérifier l'état de la liaison Auth avant de chercher ailleurs.
- **Fights** : la séparation entre `FightsHandler` (tour par tour) et `ChallengesHandler` (dungeons/challenges) est stricte ; un appel croisé cause des désynchronisations.

## Commandes de chat exposees
- **AdminHandler.HandleAdminCommandMessage** — commande admin générale (rôle : admin, implicite via le message).
- **AdminHandler.HandleAdminQuietCommandMessage** — variante silencieuse, sans log visible côté client (rôle : admin, implicite).
