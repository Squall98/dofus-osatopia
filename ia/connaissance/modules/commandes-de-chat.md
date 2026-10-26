<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:51 a partir du squelette de Servers/Giny.World/Managers/Chat (6 fichiers) ; relue par Claude avant usage -->

# Module : commandes-de-chat

## Role en une phrase
Route les messages de chat entrants vers le canal approprié et résout les commandes préfixées en vérifiant le rôle requis avant invocation.

## Fichiers cles
- `ChatCommandsManager.cs` — Singleton qui enregistre (C# + scripts .csx), résout et invoque les commandes.
- `ChatCommands.cs` — ~40 commandes statiques (teleport, spawn, guild, items, etc.).
- `OneAirChatCommands.cs` — Commandes métier Alteria (queststate, itemid, hbset, nuke…).
- `ChatChannelsManager.cs` — Singleton qui achemine chaque message vers le handler du canal.
- `ChatChannels.cs` — Handlers par canal (global, guilde, party, admin, sales, noob, seek).
- `ChatChannelHandlerAttribute.cs` — Attribut de routage canal → méthode.

## Points d'entree
- `ChatCommandsManager.Handle(input, source, target)` — point d'entrée principal appelé par le pipeline réseau.
- `ChatCommandsManager.HandleAs(input, …, role)` — variante avec surcharge de rôle (utilisée par les scripts).
- `ChatChannelsManager.Handle(client, chatMessage)` — routage des messages non-commande.
- `Initialize()` sur les deux singletons — câblage au boot via `[StartupInvoke]`.

## Tables et donnees touchees
- `command_catalog` (220 lignes) — catalogue lu par le panel admin ; alimenté par `GetCommandCatalog()`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role
- `OneAirChatCommands.cs` — étend le catalogue avec des commandes Alteria (gestion de quêtes, haven bag, recherche d'IDs, nuke). Les commandes `itemid` et `altereid` portent `RawText = true` : la chaîne brute est passée sans parsing des arguments.

## Ce qu'il faut savoir pour deboguer ici
- **Logger** : loguer dans `ChatCommandsManager.Handle` le rôle résolu et le nom de la commande avant invocation ; une exception silencieuse ici masque la commande sans retour au joueur.
- **Rôle forcé** : `HandleAs` accepte un rôle arbitraire — vérifier que les scripts .csx passent bien le rôle attendu, sinon une commande Admin devient accessible en Player.
- **Scripts** : `.reloadcmds` recharge les .csx à chaud ; `ClearScripted()` vide la liste. Si une commande scripted disparaît après reload, le fichier a probablement une erreur de chargement (consulter le log de boot).
- **command_catalog** : le panel admin lit cette table. Si une commande n'apparaît pas, comparer la sortie de `GetCommandCatalog()` avec les 220 lignes attendues.
- **Attribut canal** : `ChatChannelHandlerAttribute` exige un `ChatActivableChannelsEnum` valide ; un canal absent de l'enum ne reçoit jamais de message, sans erreur visible.
- **Bugs liés** : ALT-013 et ALT-019 (registre `alterya-doc/suivi/BUGS.md`).

## Commandes de chat exposees
- **Player** (11) : help, coffre, tresorerie, don, boost, spawn, start, who, online_data, dj, party.
- **GamemasterPadawan** (2) : title, ornament.
- **Administrator** (~45) : infos, items, npcs, look, unlook, sun, craft, jobxp, rmin, smith, monsters, elements, repop, rdmap, gotomap, tp, tpcell, amener, tpmode, map, addnpcshop, addnpc, mvnpc, mvnpccell, trousseau, unpinnpc, rmnpc, itemlist, guild, gocell, queststate, questreset, doors, npclist, nuke, invlist, iteminfo, iteffadd, iteffset, iteffdel, itemdump, djgo, cell, elems, hbset, guildcreate, alliancecreate, itemid, altereid, plus les commandes scripted .csx.

Total : 194 commandes dans le code (C# + scripted) ; le catalogue en base en compte 220 (y compris entrées inactives).
