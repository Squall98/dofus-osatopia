---
name: fais-la-complete
description: >-
  Livraison complète des correctifs Alterya validés quand Nykaro demande « fais la complète »,
  « la complète » ou « prod + reboot + annonce + clôture ». Enchaîne déploiement, sauvegarde,
  rechargement, contrôles, messages Discord et clôture sans redemander chaque autorisation.
---

# Fais la complète — Alterya

Consigne demandée par Nykaro le 5 septembre 2026. Dans le contexte d'une livraison
Alterya, « fais la complète » vaut ordre explicite de déployer les correctifs validés
du chantier courant, recharger le World, publier les annonces et réponses, puis
clôturer les posts liés. Ne pas redemander « recharge ? » ni valider les textes
une seconde fois. La simple lecture de ce skill n'autorise aucune livraison.

## Exécution

Lire le [cadre du projet](<D:/Dofus Osatopia/AGENTS.md>) et la
[procédure de livraison](<D:/Dofus Osatopia/.agents/skills/procedure-ticket-de-bout-en-bout/SKILL.md>).
Cette invocation remplace leurs confirmations séparées de reboot et de texte Discord ;
elle conserve leurs étapes techniques et leurs exigences de preuve.

1. Reprendre les correctifs validés en local, les lots et les posts exacts du chantier.
   « Tout » vise ce périmètre, pas les travaux non validés d'autres sessions.
   Un sujet encore ouvert reste explicitement ouvert et hors de l'annonce de livraison.
2. Préparer les greffes par ancrage et leur retour arrière dans
   `alterya-doc/transfert/<lot>/deployer.sh`. Exécuter `--controle`, puis `--appliquer`.
   « Pousser en prod » ne signifie pas git push : ni commit ni push dans ce projet.
3. Vérifier l'état réel de la VM et les joueurs connectés. Si une autre session a déjà
   redémarré, vérifier le correctif dans l'image active avant d'éviter un second reboot.
   Sinon annoncer le redémarrage et un délai dans le salon `1541701872740606004`.
   Respecter le délai annoncé ; lancer la sauvegarde prévue puis `--recharger`.
4. Contrôler l'image réellement chargée, World ONLINE, IPC et les exceptions du boot
   courant. Une compilation réussie seule n'autorise ni l'annonce « livré » ni la clôture.
   En cas d'échec, diagnostiquer et utiliser le retour du lot si nécessaire, sans boucle
   de reboot. Arrêter les annonces de succès/clôtures tant que le service n'est pas rétabli.
5. Publier le retour en ligne et les corrections effectivement livrées. Pour chaque post
   concerné, lire son état et le véritable ID de l'auteur ; répondre avec `<@id>`.
   Parler au nom de l'équipe (« on »), sans remerciement ni mention d'IA.
   Retirer `À tester`, ajouter `Corrigé`, conserver les tags pertinents et archiver.
   Ne pas traiter un post `gueks`, ni fermer un post contenant encore un bug non résolu.
   Ne jamais prétendre avoir testé visuellement en production si seule la preuve locale existe.
6. Vérifier les résultats des outils puis écrire le bilan dans `alterya-doc/REPRENDRE.md`
   et le lot : preuve, image, sauvegarde, annonces, posts fermés et reste éventuel.

Si l'identité d'un ticket reste introuvable, terminer le déploiement autorisé et
l'annonce, puis signaler précisément cette clôture manquante. Ne pas inventer de post.
Une restriction explicite comme « sans reboot » prime sur le raccourci verbal.
Les interdits sur les secrets, SQL et copies complètes vers la VM restent applicables.

Réponse finale courte : résultat production/reboot, annonce, clôture et éventuel reste.
