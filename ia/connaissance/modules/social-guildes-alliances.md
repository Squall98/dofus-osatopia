<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:50 a partir du squelette de Servers/Giny.World/Managers/Guilds,Servers/Giny.World/Managers/Alliances,Servers/Giny.World/Managers/Social,Servers/Giny.World/Managers/Parties,Servers/Giny.World/Records/Social (14 fichiers) ; relue par Claude avant usage -->

# Module : social-guildes-alliances

## Role en une phrase

Gère le cycle de vie des guildes, des alliances, des listes d'amis/ignorés, des parties, ainsi que les mécaniques OneAir spécifiques (boosts, coffre, temples, percepteurs d'impôt).

## Fichiers cles

| Fichier | Rôle |
|---|---|
| `Managers/Guilds/GuildsManager.cs` | Singleton de démarrage : création, suppression, résolution d'une guilde. |
| `Managers/Guilds/Guild.cs` | Entité guilde : membres, rangs, droits, bulletin, motd, logbook, recrutement. |
| `Managers/Guilds/OneAirGuildBoosts.cs` | Boosts passifs de guilde (paliers, achat, historique, application au combat). |
| `Managers/Guilds/OneAirGuildChest.cs` | Coffre de guilde : onglets, activité, droits, diffusion aux viewers. |
| `Managers/Alliances/OneAirAllianceManager.cs` | Singleton alliances : création, suppression, événements de vie de guilde. |
| `Managers/Alliances/Alliance.cs` | Entité alliance : membres (guildes), rang, motd, broadcast, infos. |
| `Managers/Alliances/OneAirTaxCollectors.cs` | Percepteurs d'impôt (percos) : entité, combat, recrutement, commandes chat. |
| `Managers/Social/OneAirFriendsManager.cs` | Amis/ignorés : ajout, retrait, broadcast, résolution par nom. |
| `Records/Social/OneAirFriendsBookRecord.cs` | Enregistrement DB de la table `friends_book` (listes sérialisées). |
| `Managers/Parties/Party.cs` | Classe abstraite des parties : invitations, membres, invités, kick, combat. |

## Points d'entree

- `GuildsManager.CreateGuild` / `RemoveGuild` / `GetGuild`
- `OneAirAllianceManager.CreateAlliance` / `RemoveAlliance` / `GetAllianceByGuildId`
- `OneAirFriendsManager.AddFriend` / `RemoveFriend` / `AddIgnored`
- `PartyManager.CreateParty` / `GetParty`
- `OneAirTaxCollectors` : toutes les commandes `[ChatCommand]` perco*
- `OneAirGuildBoosts.ApplyBoosts` (appelé par le système de combat)
- `OneAirGuildChest.Get(guild)` (appelé par les handlers d'interface)

## Tables et donnees touchees

- `guilds` — données principales des guildes.
- `guild_chest_items` — contenu du coffre.
- `oneair_guild_boosts` — paliers et achats de boosts.
- `oneair_guild_donations` — dons vers les boosts.
- `oneair_percos` — percepteurs d'impôt (position, état, guildes).
- `alliances` — alliances et leurs guildes membres.
- `friends_book` — listes d'amis/ignorés par compte.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

| Fichier | Rôle |
|---|---|
| `OneAirGuildBoosts.cs` | Système de boosts de guilde : paliers, achat, application stats. |
| `OneAirGuildChest.cs` | Extension du coffre : activité loguée, droits, viewers. |
| `OneAirSocialTemples.cs` | Temples sociaux : vérification/consommation de gemmes. |
| `OneAirAllianceManager.cs` | Couche alliance au-dessus de l'entité `Alliance` (schéma, lifecycle). |
| `OneAirTaxCollectors.cs` | Percepteurs d'impôt : entité, combat contextuel, commandes. |
| `OneAirFriendsManager.cs` | Gestion des amis/ignorés avec broadcast temps réel. |
| `OneAirFriendsBookRecord.cs` | Record ORM pour `friends_book`. |

## Ce qu'il faut savoir pour deboguer ici

- **Boosts** : `OneAirGuildBoosts.Historique` lit la table `oneair_guild_boosts` ; vérifier que le palier calculé par `PalierDe` correspond bien au montant cumulé.
- **Percores** : l'entité `TaxCollectorEntity` est liée à un `MapRecord` via `WireId = MapId` ; si un perco disparaît du monde, vérifier que `Remove` n'a pas été appelé avec un mauvais `reason`.
- **Alliances** : `OnGuildDestroyed` est appelé par `GuildsManager.RemoveGuild` ; si une alliance orpheline subsiste, le lien n'a pas été nettoyé.
- **Coffre** : `OneAirGuildChest.LogActivity` écrit dans `guild_chest_items` ; en cas d'incohérence de stock, comparer avec le logbook (`GetGuildChestLogBookEntry`).
- **Amis** : `OneAirFriendsBookRecord` stocke les listes en Blob ; une corruption du Blob rend `IsFriend` / `IsIgnored` inopérants sans erreur visible.
- **Combat perco** : `OneAirFightTaxCollector.GenerateResults` est le point critique ; logger les résultats avant `OnFightEnded` pour traquer les kamas/objets perdus.

## Commandes de chat exposees

| Commande | Rôle requis | Action |
|---|---|---|
| `percopick` | Player | Réclame un percepteur existant. |
| `percohire` | Player | Recrute un percepteur (gemmes). |
| `percoinfo` | Player | Affiche les infos d'un perco. |
| `percocollect` | Player | Récolte les impôts. |
| `percoattack` | Player | Attaque un perco adverse. |
| `percolaunch` | Player | Lance un perco vers une cible. |
| `percoleave` | Player | Quitte / renvoie un perco. |
| `percoremove` | Administrator | Supprime un perco (admin). |
| `percolist` | Administrator | Liste tous les percos (admin). |
