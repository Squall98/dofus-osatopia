---
name: recette-06-crash-et-exceptions
description: >-
  Recette de debogage du serveur Alteria (Dofus 2.69) a utiliser quand un ticket presente ces symptomes :  Contient la mecanique, les causes habituelles, les etapes, la preuve a faire et les pieges.
---

# Recette 06 — Le World plante, une exception apparaît, un joueur reste bloqué

> Source : `D:\Dofus Osatopia\ia\connaissance\recettes\06-crash-et-exceptions.md` (base de connaissances de l'IA locale, D:\Ia Local Osatopia). Outils utiles : MCP `ia-osatopia` (`chercher_connaissance`, `lire_document`).

*Famille : exploitation. Fréquence : moyenne, urgente quand ça arrive en prod. Difficulté pour l'IA locale : moyenne.*

## Où regarder, dans l'ordre
1. **Les conteneurs** : `docker compose ps` (depuis `serveur-alteria/oneair`). `giny-world` doit être « Up » ; `giny-auth`, `giny-mysql`, `giny-web` aussi.
2. **Le journal du World** :
   ```bash
   docker logs giny-world --tail 800 2>&1 | grep -n -i -B3 -A15 "exception"
   docker logs giny-world 2>&1 | grep -ci exception      # 0 attendu après un rechargement sain
   ```
   La première ligne de pile dans l'espace de noms `Giny.World` (ou un fichier `OneAir*`) dit **où**. La ligne du dessus dit **quel message ou quel geste** l'a déclenchée.
3. **Le journal des non-gérés**, catégorie `net_error` : `SELECT AtUtc, CharacterName, Detail, PayloadJson FROM unhandled_log WHERE Category = 'net_error' ORDER BY AtUtc DESC LIMIT 20;` Le `PayloadJson` porte l'exception et le message concerné.
4. **Qui était connecté** : `SELECT * FROM online_clients;` et le nom du personnage dans l'entrée `net_error` de la même minute.
5. Le **journal des dégâts** si le problème est en combat : `ONEAIR_JOURNAL_DEGATS=1` dans `.env`, puis `docker logs giny-world 2>&1 | grep "OneAir/Degats"`.

## Les familles d'exceptions déjà rencontrées
| Signature | Cause connue | Ce qu'on a fait |
|---|---|---|
| `NullReferenceException` pendant `AddSummons` / `ApplyBonusCharacteristics` | `MonsterGrade.BonusCharacteristics` null | garde-fou : sans bonus, l'invocation garde les stats de son grade |
| `NullReferenceException` dans `AddState.Apply` | état absent de `spell_states` (Osatopia 2 va au-delà de 4493) | `OneAirO2Import.ImportStates` ; `AddState` ignore un état inconnu au lieu de tuer le sort |
| `KeyNotFoundException` à la sélection du personnage | expérience négative → niveau 0 (`.jobxp` négatif, `.level` hors table) | refus des montants négatifs ; DOF-032 |
| `IndexOutOfRangeException` **au démarrage**, chargement d'une table entière | un record de l'ORM a une propriété publique en trop (même calculée) | exposer un **helper en méthode**, jamais en propriété ; le serveur ne démarre pas tant que ce n'est pas corrigé |
| « too much primary properties » | deux `[Primary]` sur un record | un seul `[Primary]`, index UNIQUE à côté |
| plantage du serveur entier sur un paquet client | paquet malformé sans garde (DOF-013), quantités négatives (« détruire -1000 » faisait grandir la pile) | vérifier les bornes dans le gestionnaire |
| `unhandled_log` vide et rien dans les logs, mais le joueur bloqué | refus **purement client** (sort grisé, monstre absent des d2o) | recette 08 |

## Étapes
1. Lire la pile **avant** de proposer quoi que ce soit ; noter fichier, méthode, message, et le geste qui précède.
2. Relire le **code actuel** de la méthode (pas la mémoire d'une session passée).
3. Reproduire en local avec un compte de test (`scripts/create-account.sh`, ou un personnage copié) : même carte, même geste.
4. Correctif **minimal** : un garde-fou qui rend proprement (retour anticipé + ligne de log, ou entrée `unhandled_log` via `OneAirUnhandledLogger.Log`) plutôt qu'un `try/catch` qui avale.
5. `docker compose build auth`, puis `scripts/retest.sh` en local ; en prod, greffe + build sans rechargement, rechargement sur ordre de Nykaro avec annonce (`scripts/reload-now.sh` sauvegarde la base, recrée le World, attend l'API d'audit, compte les exceptions).
6. **Preuve** : refaire le geste, `grep -ci exception` rend 0, le joueur rejoue.

## Un joueur bloqué (chargement à 48 %, personnage qui ne bouge plus, compte qui ne se connecte plus)
- Vérifier sa carte : `SELECT Id, Name, MapId, CellId, Experience FROM characters WHERE Name = '…';` puis `SELECT Id FROM maps WHERE Id = <MapId>;` Une carte absente ou une cellule hors carte bloque le chargement. Déplacer avec `UPDATE characters SET MapId = …, CellId = … WHERE Id = …` (personnage **déconnecté**, sinon le serveur réécrit la base depuis sa mémoire).
- Un objet ou un Altéré corrompu se voit dans `character_items` / `characters_alteres` du personnage (effets illisibles, template absent).
- Le serveur écrase la base depuis sa mémoire : **jamais de modification sur un personnage connecté**.
- Cas du 23 août (compte rngesus) : le personnage ne se reconnectait plus après un plantage ; passer le joueur sur un compte de test a permis d'isoler le personnage corrompu.

## Pièges connus
- Un rechargement du World prend 4 à 5 minutes et déconnecte tout le monde : sauvegarde (`scripts/save-world.sh`) et annonce avant, en prod.
- `docker compose build world` ne construit rien ; c'est `auth` qui porte l'image partagée.
- Le site Go est embarqué (`go:embed`) : un gabarit modifié ne « prend » qu'après `docker compose build web && docker compose up -d web`.
- Le launcher de la VM a déjà cassé la connexion locale (même hôte et ports dans `config.xml`) : les deux clients cohabitent seulement avec des ids AIR distincts et sans `META-INF`.
- `docker compose down -v` efface la base : interdit.

## Références
- `alterya-doc/CLAUDE.md` : « Piloter le serveur », « Règle de déploiement », « Garde-fous ».
- `oneair/CLAUDE.md` : « Pièges rencontrés », « Debug ».
- Fiches : ALT-001 (plantage havre-sac), ALT-002, ALT-038 (auth locale qui renvoyait vers la prod), DOF-013, DOF-014, DOF-018, DOF-032, DOF-052.
- Scripts : `scripts/reload-now.sh`, `save-world.sh`, `retest.sh`, `restore-backup.sh`, `create-account.sh`.
