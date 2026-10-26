---
name: outils-du-projet-alterya
description: >-
  A consulter quand il faut observer, tester, administrer, deployer ou communiquer sur le serveur Alterya et
  qu'on se demande quel outil existe deja : sniffeur de connecteurs, cartographe, API d'audit, journal des
  degats, robot de test, panel admin web, panneau en jeu, commandes de chat et scripts .csx, checklists de
  recette, board beta (tickets Discord), kanban, scripts de deploiement et de sauvegarde, outils client (d2o.py,
  analyser-map.py), MCP. Evite de reinventer un outil qui existe.
---

# Les outils du projet Alterya

Le catalogue complet, avec chemins, usages et qui s'en sert, est dans
`D:\Dofus Osatopia\ia\connaissance\OUTILS-DU-PROJET.md` (lecture par `lire_document("OUTILS-DU-PROJET.md")`).

## Le reflexe
1. **Lire le ticket** : board beta (`http://127.0.0.1:7817`) ou MCP `discord-search` (forum `1541701876787970100`).
2. **Relever la verite** avant d'inventer : sniffeur (fiche collee par Nykaro), cartographe (audit d'une zone, contenu
   reel d'une carte), `.doors` / `.npclist` / `.cell` en jeu (par Nykaro), `d2o.py` pour verifier qu'un id existe
   dans le client, API d'audit `http://127.0.0.1:19000/OneAirAudit/` pour un sort ou un effet.
3. **Corriger en local**, puis `serveur-alteria\oneair\scripts\retest.sh`.
4. **Prouver** : commande a taper pour Nykaro, ou checklist HTML a cocher (`alterya-doc\pages\`).
5. **Cloturer** : message court sur le post (par `discord-admin`, sur autorisation), avancement en commentaire de
   la carte kanban, fiche `ALT-xxx`.

## Ce qui reste le geste de Nykaro ou de Claude
Appliquer sur la VM (cartographe « Appliquer sur la VM », lots `alterya-doc\transfert\`), recharger le World
de prod, envoyer dans Discord, supprimer en base.
