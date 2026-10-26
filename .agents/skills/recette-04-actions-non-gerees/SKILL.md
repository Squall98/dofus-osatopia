---
name: recette-04-actions-non-gerees
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes :  Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 04 — Le journal des actions non gérées (`unhandled_log`)

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\04-actions-non-gerees.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : actions non gérées. Fréquence : une campagne toutes les une à deux semaines. Difficulté pour l'IA locale : faible pour le triage, moyenne pour les correctifs.*

## Ce que c'est
`Managers/Web/OneAirUnhandledLogger.cs` écrit dans la table **`unhandled_log`** chaque geste de joueur que le serveur ne sait pas exécuter. Non bloquant (file vidée toutes les 2 s), dédoublonné 30 s, purgé après 30 jours, au plus 500 lignes par catégorie. Les appels sont injectés dans le code Giny : `grep -rn "OneAirUnhandledLogger" server/giny`.

Colonnes : `AtUtc`, `CharacterId`, `CharacterName`, `Category`, `Detail`, `PayloadJson`.

Deux façons de lire :
- le panel `/admin#unhandled`, bouton **« Copier pour Claude »** (Markdown autosuffisant), ou l'export CSV que Nykaro colle ;
- la requête de tête :
  ```sql
  SELECT Category, Detail, COUNT(*) n, MAX(AtUtc) dernier
  FROM unhandled_log GROUP BY Category, Detail ORDER BY n DESC;
  ```

## Les catégories, et quoi en faire
| Catégorie | Ce que ça veut dire | Où corriger |
|---|---|---|
| `net_message` | un message du client sans méthode `[MessageHandler]` | décider d'abord ce que le client **attend** (voir ci-dessous) : `Handlers/OneAir/OneAirMissingHandlers.cs` si le geste avait un effet attendu, `OneAirNoopHandlers.cs` si rien n'est attendu, réponse vide ou écho si une interface attend un retour |
| `net_error` | un gestionnaire a levé une exception | lire `PayloadJson` (message d'exception), recette 06 |
| `item_use`, `item_use_error` | objet utilisé sans gestionnaire | `Managers/Items/OneAirItemUses.cs` : dispatch par id d'objet, puis type d'objet, puis premier effet (`[ItemUsageHandler]`). Un gestionnaire qui **refuse** de consommer rend `false` (Potion de Troud'ver, parchemin au plafond) |
| `item_effect` | effet d'équipement sans lecteur (`[ItemEffect]`) | `Managers/Items/OneAirItemEffectGaps.cs` pour un malus symétrique d'un bonus existant ; si c'est une vraie mécanique (modificateurs de sorts 281-293, suiveur 148) : ne pas inventer, dire que c'est une mécanique à construire |
| `spell_effect` | effet de sort sans `[SpellEffectHandler]` | vérifier d'abord qu'un sort **porte** l'effet : `http://127.0.0.1:19000/OneAirAudit/porteurs?effet=N` (clé de réponse `sorts`) et les fichiers `server/init-sql/osatopia-data/o2/*.json`. Sans porteur : contenu mort, fermer sans coder (ALT-042). Avec porteur : recette 08 |
| `npc_action` | clic sur un PNJ sans action de ce type | recette 03 |
| `interactive`, `interactive_err` | élément cliqué sans skill, ou skill en erreur | recette 02 |
| `generic_action` | action générique de dialogue non implémentée | `Managers/Dialogs`, `Managers/Generic` |
| `exchange_request` | type d'échange non géré | `Managers/Exchanges` |
| `paddock`, `mount`, `taxcollector`, `house`, `friend`, `guild`, `pet`, `job` | fonctionnalité entière absente ou partielle | le dire tel quel, pas de stub silencieux |
| `critere_etat` | condition d'état d'un sort évaluée en mode ombre (ALT-039) | information, pas un bug |

## La règle pour `net_message` (tranchée par Gueks, 5 août 2026)
Un message non géré n'appelle pas forcément un stub vide. Avant d'écrire un no-op, regarder dans le client décompilé si une interface **attend le retour** : `FinishMoveListRequest` sans réponse laisse l'onglet « Coups de grâce » vide pour toujours ; `PlayerStatusUpdateRequest` a besoin d'un écho ; `FollowQuestObjectiveRequest` peut rester sec. Les méthodes `[MessageHandler]` statiques sont trouvées par réflexion : pas d'enregistrement à faire ailleurs. Attention aux messages qui **dérivent** d'un autre mais portent leur propre id (`ObjectUseMultipleMessage`, 990) : le dispatcher ne retombe pas sur le parent.

## Étapes d'une campagne
1. Exporter et **grouper** par (catégorie, détail), trier par fréquence, noter le dernier horodatage.
2. Pour chaque ligne : **relire le code actuel** avant de conclure. Le journal raconte l'histoire, pas le présent : une entrée ancienne peut viser un bug déjà corrigé (ALT-002).
3. Classer : corrigeable seul (gestionnaire manquant avec un modèle dans le code), à construire (vraie mécanique), à fermer (contenu mort, geste sans effet attendu).
4. Corriger en local, un fichier à la fois, en gardant le style des fichiers `OneAir*`.
5. Compiler : `docker compose build auth` (c'est `auth` qui porte l'image, `build world` ne construit rien). Recharger le World **seulement sur ordre de Nykaro** ; en local, `scripts/retest.sh`.
6. **Preuve** : refaire le geste en jeu (Nykaro), puis vérifier que la ligne ne réapparaît plus :
   ```sql
   SELECT COUNT(*) FROM unhandled_log WHERE Category = '<cat>' AND Detail = '<détail>' AND AtUtc > '<heure du rechargement>';
   ```
7. Rapport : par ligne, corrigé / à construire / fermé, avec le fichier touché. Une ligne d'annonce pour les joueurs ne liste que ce qui est livré.

## Exemple de référence
ALT-047, 31 août 2026 : 90 lignes du 29 au 31 août, toutes venues de vraies parties → 9 fichiers corrigés, 221 gestionnaires contre 217, 0 exception au redémarrage. Ce qui n'a pas été inventé : les coffres (contenu absent des données), les pierres d'âme pleines, Comtoise et Cuivrasse (mécaniques entières).

## Références
- `oneair/CLAUDE.md`, section « Capture des actions non gérées ».
- Fiches : ALT-001, ALT-002, ALT-003, ALT-005, ALT-010, ALT-023, ALT-047.
- Code : `OneAirUnhandledLogger` (signatures `LogItemUse`, `LogItemEffect`, `LogSpellEffect`, `LogNpcAction`, `LogInteractive`, `LogNetMessage`, `LogNetError`, `Log`), `OneAirMissingHandlers`, `OneAirNoopHandlers`, `OneAirItemUses`, `OneAirItemEffectGaps`.
