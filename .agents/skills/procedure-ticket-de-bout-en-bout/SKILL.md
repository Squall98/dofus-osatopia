---
name: procedure-ticket-de-bout-en-bout
description: >-
  LA procedure standard d'Alterya, a suivre a l'identique pour chaque ticket de bug : du post Discord au
  diagnostic, au correctif local, a la preuve, au lot de deploiement sur la VM, a l'annonce, a la cloture du
  post et a l'ecriture de l'etat. A activer des qu'un ticket ou un bug est confie, quel que soit le domaine.
---

# Un ticket, de bout en bout — toujours dans cet ordre

Aucune étape ne se saute. Une étape non faite se **dit** dans le rapport (« non testé », « non déployé »).

## 1. Lire et qualifier (5 min)
- Titre **exact** du post, auteur, groupe, sévérité annoncée, reproduction, captures (`discord-search` ou board bêta).
- Un post tagué `gueks` : on s'arrête là. Deux bugs dans un post : on les sépare.
- Doublon ? Exemple déjà résolu ? → `chercher_connaissance`, `alterya-doc\suivi\BUGS.md`.
- Annoncer l'ampleur à Nykaro : « dix minutes » ou « une mécanique à construire ».

## 2. Diagnostiquer (recette de la famille)
- Compétence `recette-0N-…` du symptôme, puis trace réelle : logs, `unhandled_log`, requête de lecture, `.doors` / `.npclist` / `.cell` demandés à Nykaro.
- Localiser le code par le mot du **code** ; une hypothèse appuyée sur une ligne de code ou une ligne de base.
- Rendre le **Diagnostic** avant de corriger. Nykaro re-vérifie en jeu ; s'il dit « c'est bon », on continue.

## 3. Corriger en local
- Un fichier, correctif minimal, dans le style des fichiers `OneAir*` (jamais le code Giny d'origine si un `OneAir*` peut le porter, jamais un `.bak-*`).
- `cd serveur-alteria\oneair` → `docker compose build auth` → `./scripts/retest.sh` → `docker logs giny-world 2>&1 | grep -ci exception` doit rendre 0.
- Données : un `UPDATE` ciblé avec `WHERE`, montré à Nykaro avant. Jamais `DELETE` / `DROP` / `TRUNCATE`.

## 4. Prouver
- Donner à Nykaro **la commande** et le geste : `.gotomap …`, cliquer, vérifier carte et cellule, `.doors`, `.npclist`, `.nuke` pour traverser un donjon.
- Pour une série de points : une checklist HTML à cocher (`alterya-doc\pages\`), c'est son format.
- Sans « ça marche » de Nykaro en jeu, le statut reste **« corrigé en local, pas prouvé »**.

## 5. Préparer le lot de déploiement (jamais de `scp` de fichiers entiers)
- Créer `alterya-doc\transfert\<nom-du-lot>\` avec un `deployer.sh` **sur le modèle de `transfert\sortie-donjons\deployer.sh`** :
  `--controle` (vérifie les ancrages, n'écrit rien), `--appliquer` (greffe + `docker compose build auth`, le World **n'est pas** rechargé), `--recharger` (`save-world.sh` puis recréation du World), `--retour` (remet le code d'avant).
- La greffe se fait **par ancrage** (`greffe-vm.py`, modèle dans `transfert\trousseau\`) : un texte qui existe exactement une fois, remplacé par lui-même plus nos lignes ; tout-ou-rien, idempotent, sauvegarde `.bak-avant-<lot>-<horodatage>`. D'autres sessions modifient la VM en direct : copier un fichier entier écraserait leur travail.
- Un `LISEZ-MOI.md` dans le lot : ce que ça corrige (fiche ALT), les fichiers touchés, comment revenir en arrière.
- Lancer `--controle`. S'il passe, **`--appliquer`** (compile sur la VM, rien d'appliqué en jeu). Plusieurs lots peuvent s'empiler avant un seul rechargement.

## 6. Recharger la prod : uniquement quand Nykaro dit « recharge »
- Avant : joueurs connectés (`SELECT COUNT(*) FROM online_clients`), **annonce dans `📢｜annonces-bêta`** (`1541701872740606004`) avec le pourquoi et un délai, sauvegarde de la base (`save-world.sh`, inclus dans `--recharger`).
- `bash deployer.sh --recharger` → attendre le World (4 à 5 min) → `grep -ci exception` = 0 → message « serveur de retour ».
- Si ça casse : `--retour`, recompile, recharge, et on le dit.

## 7. Clôturer
- Nykaro (ou le testeur) revérifie en prod. Puis, **après validation du texte par Nykaro**, message court sur le post (« on », pas de remerciements, mention de l'auteur), tag `corrigé` ou `à tester`, fermeture (`discord-admin` ou réponse type du board).
- Une ligne d'annonce ne liste que ce qui est livré, jamais les manques.

## 8. Écrire l'état (obligatoire avant de rendre la main)
- Fiche `ALT-xxx` dans `alterya-doc\suivi\BUGS.md` : symptôme, cause, correctif, preuve, statut, lot.
- Si le chantier est ouvert : `alterya-doc\REPRENDRE.md` (où on en est, ce qui reste) et un commentaire sur la carte kanban.
- Rapport à Nykaro au format : Diagnostic / Correctif / Preuve / Déploiement / Reste.
