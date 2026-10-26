---
name: board-beta-alterya
description: >-
  A utiliser pour lire, trier, traiter ou cloturer les tickets des beta-testeurs d'Alterya (forums Discord
  retours-beta ET suggestions-beta) : explique le Board beta (C:\MCP\board-beta, http://127.0.0.1:7817) et ses
  DEUX espaces (bugs, suggestions), ses fichiers de donnees lisibles (fiches.json, notes.json, reponses.json et
  leurs jumeaux -idees), les tags (nykaro, gueks, a tester, corrige, pas un bug / a etudier, retenue, faite,
  pas retenue), et comment un agent lit un post par discord-search puis propose la cloture par discord-admin.
---

# Le Board bêta Altérya

Interface locale (Node, `C:\MCP\board-beta\serveur.mjs`, page `http://127.0.0.1:7817`, démarre avec Windows,
raccourci « Board bêta Altérya » sur le bureau) qui présente les forums Discord de la bêta en mieux : gravité en
pastille, filtres cumulables, tags, notes internes, réponses types en un clic, doublons, stats.
**C'est l'outil de Nykaro** pour trier ; toi tu lis et tu proposes.

## Deux espaces — ne jamais les confondre
Deux onglets en haut de la page, deux forums, deux jeux de fichiers. Un **bug se corrige**, une **suggestion se
décide** : ce ne sont pas les mêmes tags, ni les mêmes réponses, ni le même sens de « fait ».

| | Bugs | Suggestions |
|---|---|---|
| Forum Discord | `🐞｜retours-bêta` `1541701876787970100` | `💡｜suggestions-bêta` `1550902021610020894` |
| URL du board | `http://127.0.0.1:7817/` | `http://127.0.0.1:7817/?espace=idees` |
| Paramètre d'API | `?espace=bugs` (défaut) | `?espace=idees` |
| Fichiers | `cache.json`, `fiches.json`, `notes.json`, `reponses.json` | les mêmes en `-idees` |
| Tags | à tester · corrigé · pas un bug · nykaro · gueks | à étudier · retenue · faite · pas retenue |
| Gravité | oui | **non** — aucune n'est demandée, n'en invente pas |
| Stats | oui | non (le tableau parle le vocabulaire des bugs) |

Le serveur **refuse** d'écrire sur un post qui n'est pas dans l'espace demandé (« Ce post appartient à l'espace
« Bugs », pas à « Suggestions ». Rien n'a été écrit. »). Discord, lui, accepterait : l'identifiant est valide des
deux côtés. Si tu vois ce message, c'est toi qui t'es trompé d'espace, pas le board.

**Le demandeur n'est pas l'auteur.** Beaucoup de suggestions ont été repostées par le staff depuis l'ancien salon
texte : l'auteur Discord du post est `Nykaro Admin`, et le vrai demandeur est cité dans le corps
(« Suggestion de @Untel »). Le champ `demandeur` de `fiches-idees.json` le porte. **Cite toujours le demandeur**,
jamais l'auteur du repost — sinon on s'attribue l'idée de quelqu'un.

## Ce que tu peux lire directement (sans Discord)
- `C:\MCP\board-beta\fiches.json` : pour chaque post, auteur, `Sévérité :`, `Groupe :` (ramené à huit familles :
  combat, donjon, metier, map, pnj, objet, interface, autre), date. Écrit une fois, ne change pas.
- `C:\MCP\board-beta\notes.json` : notes internes et commit associé par post (jamais envoyés à Discord).
- `C:\MCP\board-beta\reponses.json` : les réponses types (`nom`, `texte`, `tags`, `fermer`, `ping`).
- `C:\MCP\board-beta\cache.json` : le dernier état lu du forum.
Pour le contenu complet d'un post et ses messages : MCP `discord-search` (`list_threads` sur le forum,
`read_channel` avec l'id du post, `get_message` avec un lien). **Le premier message d'un post porte le même
identifiant que le post.**

## Les tags des bugs, et ce qu'ils veulent dire
| Tag | Sens |
|---|---|
| `nykaro` | pour Nykaro et ses IA : **c'est nous** |
| `gueks` | pour Gueks : **on n'y touche pas** |
| `à tester` | corrigé, le testeur doit revérifier en jeu |
| `corrigé` | prouvé, à fermer |
| `pas un bug` | comportement voulu ou non reproductible, à fermer avec explication |
| sans tag | l'arriéré réel : à trier |

## Les tags des suggestions
| Tag | Sens |
|---|---|
| `à étudier` | reçue, pas encore tranchée |
| `retenue` | on la fera, sans date promise |
| `faite` | en jeu — même exigence que pour un bug : **preuve en jeu**, pas « compilé » |
| `pas retenue` | on ne la prend pas — **toujours avec la raison**, jamais un refus sec |
| sans tag | pas encore lue : à trier |

Une suggestion n'a **pas** de gravité et n'est **pas** un bug : ne lui applique pas les recettes de débogage, et
ne la ferme pas « corrigée ». Si un sujet de suggestion décrit en réalité un dysfonctionnement, dis-le à Nykaro —
c'est à lui de le rebasculer côté bugs.

## Traiter un ticket, dans l'ordre
1. Lire le post (titre **exact**, groupe, sévérité, reproduction, captures). Ignorer un post tagué `gueks`.
2. Chercher un doublon (titre proche, même carte ou même objet) et l'exemple résolu le plus proche
   (`chercher_connaissance`, `alterya-doc\suivi\BUGS.md`).
3. Appliquer la recette de la famille du bug ; corriger en local ; donner à Nykaro la commande de vérification.
4. Proposer le texte de clôture : court, « on », pas de remerciements, mention de l'auteur pour qu'il soit notifié,
   et le tag à poser (`à tester` si Nykaro n'a pas encore vu la preuve en jeu, `corrigé` sinon).
5. **Envoyer et fermer** = `discord-admin` (`send_message`, `forum_tags`, fermeture) **seulement après validation
   de Nykaro**. Sinon, lui laisser le clic sur le board (réponse type).
6. Après un déploiement en prod, une ligne dans `📢｜annonces-bêta` (`1541701872740606004`) ne liste que ce qui
   est livré, jamais les manques.

## Pièges
- Un ticket peut contenir deux bugs ; les séparer.
- « Sévérité majeure » vient du testeur, pas d'une mesure : re-qualifier après lecture.
- Le board ne remplace pas la preuve en jeu : un post fermé sans preuve revient.
- Une suggestion « retenue » n'est pas une promesse de date : ne l'annonce jamais comme livrée.
- Ne propose pas une suggestion comme neuve sans regarder les 26 sujets déjà ouverts : beaucoup viennent de
  l'ancien salon texte et sont déjà là.
