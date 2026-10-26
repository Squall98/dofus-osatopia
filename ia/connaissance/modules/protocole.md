<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:55 a partir du squelette de Giny.Protocol/Custom,Giny.Protocol/IPC (43 fichiers) ; relue par Claude avant usage -->

# Module : protocole

## Rôle en une phrase

Couche de sérialisation client-serveur et inter-serveurs (IPC) du noyau Giny, fournissant les enums métier custom, les messages IPC entre instances et les types partagés.

## Fichiers clés

| Chemin | Rôle |
|--------|------|
| `Giny.Protocol/Custom/Enums/` (≈ 30 fichiers) | Enums métier non générés (guilde, items, effets, monstres, stats, etc.) |
| `Giny.Protocol/IPC/Messages/HandshakeMessage.cs` | Poignée de main initiale entre serveurs IPC, porte `serverId` |
| `Giny.Protocol/IPC/Messages/AccountMessage.cs` | Transporte l'objet `Account` (id, username, nickname, slots, role) entre instances |
| `Giny.Protocol/IPC/Messages/IPCCharacterCreationRequestMessage.cs` | Demande de création de personnage via IPC (accountId + characterId) |
| `Giny.Protocol/IPC/Messages/ResetWorldRequestMessage.cs` | Demande de reset du monde (admin / maintenance) |
| `Giny.Protocol/IPC/Types/Account.cs` | POCO de compte sérialisé, utilisé par AccountMessage |
| `Giny.Protocol/Messages/` (1182 fichiers) | Messages client-serveur **générés** depuis les .proto — ne pas éditer à la main |
| `Giny.Protocol/Types/` (354 fichiers) | Types générés de même manière |

## Points d'entrée

- **Handlers IPC** : chaque classe dérivant de `IPCMessage` est routée par le bus IPC (à vérifier dans le manager réseau).
- **Enums custom** : consommés par les handlers métier (guilde, combat, quêtes) et par les generateurs de messages.
- **`GuildChestActivityRecord`** (mal classé dans `Custom/Enums/`, namespace réel `Giny.World.Records.Guilds`) : DTO de sérialisation Proto pour l'historique du coffre de guilde.

## Tables et données touchées

- `Account` (champs : id, username, nickname, characterSlots, role) → table comptes, **à vérifier** le nom exact dans le schéma DB.
- `GuildChestActivityRecord` → table d'activité du coffre de guilde, **à vérifier**.
- Aucun attribut `[Table(...)]` visible dans le squelette.

## Fichiers OneAir (couche Osatopia/Alteria) et leur rôle

Aucun fichier OneAir explicitement visible dans ce squelette. La couche OneAir consomme ces enums et messages ; **à vérifier** quels fichiers de OneAir référencent `Giny.Protocol.Custom` ou `Giny.Protocol.IPC`.

## Ce qu'il faut savoir pour déboguer ici

- **ALT-003 / ALT-008** : consulter `registre alterya-doc/suivi/BUGS.md` pour le contexte exact avant toute modification.
- Les dossiers `Messages/` et `Types/` sont **générés** : toute modification manuelle sera écrasée au prochain build. Uniquement `Custom/` est éditable.
- `GuildChestActivityRecord` porte l'attribut `[ProtoContract]` mais réside dans un dossier `Enums` : risque de confusion lors d'une recherche par chemin.
- `AccountMessage` sérialise un `Account` POCO : si un champ manque côté DB, la désérialisation IPC échouera silencieusement (valeur par défaut).
- `IsIpConnectedRequestMessage` / `IsIpConnectedMessage` : vérifier que l'IP est bien normalisée (IPv4 vs IPv6) avant le compare, source classique de faux négatifs.
- Logger au niveau du routeur IPC (dispatch par type de message) pour tracer les échanges inter-serveurs.

## Commandes de chat exposées

Aucune annotation `[ChatCommand]` visible dans ce squelette. **À vérifier** dans la couche OneAir ou les handlers applicatifs.
