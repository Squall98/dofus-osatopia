# lancer — les raccourcis du quotidien

Double-clic. Les scripts choisissent tout seuls le bon dossier : le dépôt `alterya\` dès que sa
configuration locale existe, sinon l'ancienne installation `serveur-alteria\oneair\`.

| Script | Ce qu'il fait |
|---|---|
| `1-Demarrer-le-serveur.bat` | démarre la pile Docker et attend que le World soit en ligne |
| `2-Jouer.bat` | lance le client de test `D:\OneAir-Local` (pointé sur 127.0.0.1) |
| `3-Etat-et-journal.bat` | état des conteneurs et journal du World en direct |
| `4-Arreter-le-serveur.bat` | arrête la pile (les données restent) |
| `5-Recompiler-apres-modif.bat` | recompile le serveur et le site après une modification, puis relance |
| `8-Panel-admin-et-base.bat` | ouvre le panneau d'administration et le navigateur de base |
| `10-Reconstruire-le-site.bat` | compile le site React et le sert en local |

Prérequis : Docker Desktop lancé, Git, Python 3.

## Périmés depuis le 18 septembre 2026

Le jeu ne tourne plus sur la machine de Gueks : ces trois-là ne servent plus à rien et seront
supprimés une fois la bascule validée.

- `6-Mettre-a-jour-depuis-la-VM.bat`
- `7-Miroir-exact-de-la-VM.bat`
- `9-Recuperer-le-site-de-la-VM.bat`

La mise à jour se fait maintenant par le dépôt : `git pull` dans `D:\Dofus Osatopia\alterya`.
Voir `alterya-doc\pages\BASCULE-VERS-LE-DEPOT.html`.
