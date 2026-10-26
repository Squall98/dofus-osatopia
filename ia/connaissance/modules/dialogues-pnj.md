<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:48 a partir du squelette de Servers/Giny.World/Managers/Dialogs (13 fichiers) ; relue par Claude avant usage -->

# Module : dialogues-pnj

## Role en une phrase

Gère l'ensemble des boîtes de dialogue joueur : échanges avec les PNJ, invitations inter-joueurs (guilde, alliance, échange) et téléportation (zaap, zaapi).

## Fichiers clés

| Chemin | Rôle |
|---|---|
| `Managers/Dialogs/Dialog.cs` | Classe abstraite de base : cycle Open/Close, message de sortie. |
| `Managers/Dialogs/NpcTalkDialog.cs` | Dialogue PNJ : pose la question, résout la réponse choisie. |
| `Managers/Dialogs/DialogBox/RequestBox.cs` | Base abstraite des requêtes joueur→joueur (Accept/Deny/Cancel). |
| `Managers/Dialogs/DialogBox/PlayerTradeRequestBox.cs` | Boîte de demande d'échange entre joueurs. |
| `Managers/Dialogs/DialogBox/GuildInvitationRequest.cs` | Boîte d'invitation à une guilde. |
| `Managers/Dialogs/DialogBox/AllianceInvitationRequest.cs` | Boîte d'invitation à une alliance. |
| `Managers/Dialogs/TeleporterDialog.cs` | Abstraite zaap/zaapi : calcul du coût et exécution du déplacement. |
| `Managers/Dialogs/ZaapDialog.cs` | Implémentation zaap : coût proportionnel à la distance. |
| `Managers/Dialogs/ZaapiDialog.cs` | Implémentation zaapi : coût fixe, téléportation directe. |

## Points d'entrée

- **`NpcTalkDialog.Open()`** — déclenché par le manager d'interaction PNJ (clic joueur).
- **`NpcTalkDialog.Reply(int replyId)`** — appelé par le handler réseau quand le joueur choisit une option.
- **`RequestBox.Open() / .Accept() / .Deny() / .Cancel()`** — pilotés par les handlers réseau des invitations.
- **`ZaapDialog.Open()` / `Teleport()`** — déclenchés par le manager de map elements (interaction avec un zaap).

## Tables et données touchées

- **`npc_replies`** — contenu des réponses PNJ (texte + action associée), lu par `NpcTalkDialog`.
- **`npc_actions`** — actions exécutées après une réponse (donner objet, ouvrir boutique, etc.).

## Fichiers OneAir (couche Osatopia/Alteria) et leur rôle

A vérifier — aucun fichier OneAir n'apparaît dans ce squelette ; la couche Osatopia intercepte probablement via les mêmes handlers réseau ou des overrides de `NpcTalkDialog`.

## Ce qu'il faut savoir pour déboguer ici

- **Logger** : tracer dans `NpcTalkDialog.Reply()` le `replyId` reçu et l'action résolue depuis `npc_actions` ; c'est le point où un bug de contenu se manifeste.
- **Base** : vérifier que les lignes `npc_replies` ont un `npc_id` correct et que leur `action_id` pointe vers une ligne valide de `npc_actions` ; une valeur nulle fait planter silencieusement le dialogue.
- **Piège RequestBox** : si `OnAccept` ou `OnDeny` lève une exception non capturée, la boîte reste ouverte côté client sans possibilité de réouverture — inspecter les logs autour de `Close()`.
- **Zaap/zaapi (ALT-004)** : `GetCost` compare deux `MapRecord` ; si la map d'origine n'est pas dans le cache, le coût renvoie 0 et le joueur se téléporte gratuitement.
- **Cycle de vie (DOF-039)** : `Dialog.Close()` appelle `LeaveDialogMessage()` ; si un sous-dialogue ferme avant le parent, le joueur reste bloqué dans l'état dialogue.

## Commandes de chat exposées

A vérifier — aucun attribut `[ChatCommand]` n'est visible dans ce squelette de 13 fichiers.
