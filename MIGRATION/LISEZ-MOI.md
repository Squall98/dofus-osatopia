# Migration vers le PC dédié — mode d'emploi

Préparé le 19 septembre 2026, avant la bascule sur le dépôt d'équipe `hystoriadev/alterya`.
Rien n'est appliqué sur l'ancien PC : ce dossier ne fait que **préparer le voyage**.

---

## L'idée

Le **code** se retélécharge tout seul depuis le dépôt. Ce qui ne se retélécharge pas, c'est
**ton travail maison** : la documentation, la base de connaissances des IA, l'atelier de
création d'objets, Nyx, les clés, la mémoire de Claude. C'est ça que le kit emporte.

---

## Les trois commandes

### 1. Sur CE PC — rassembler le kit

Branche un disque externe, puis :

```powershell
pwsh -File "D:\Dofus Osatopia\MIGRATION\preparer-le-kit.ps1" -Vers "E:\KitAlterya"
```

Environ **2 Go**, quelques minutes. Ajoute `-AvecClient` pour emporter aussi le client de test
(6 Go de plus) : plus lourd, mais ça évite de retélécharger les décors du jeu et de reposer le
sprite de Nyx à la main.

Le script ne supprime rien et ne modifie rien. Il écrit `LISEZ-MOI-DU-KIT.md` à la racine du
kit, qui liste ce qui a voyagé et pourquoi.

### 2. Sur le NOUVEAU PC — préparer le terrain

Installer **Docker Desktop** (avec WSL2), **Git**, **Python 3**, **Node**. Puis :

```powershell
mkdir D:\Alterya ; cd D:\Alterya
git clone https://github.com/hystoriadev/alterya.git alterya
```

### 3. Sur le NOUVEAU PC — remonter le kit

```powershell
pwsh -File "E:\KitAlterya\projet\MIGRATION\installer-sur-le-nouveau-pc.ps1" -Kit "E:\KitAlterya" -Vers "D:\Alterya" -Controle
```

`-Controle` montre ce qui serait fait sans rien écrire. Si ça te va, relance sans `-Controle`.

Puis, dans l'ordre :

```powershell
pwsh -File "D:\Alterya\alterya-doc\outils\installer-depot-alterya.ps1"   # configuration locale, secrets neufs
cd D:\Alterya\alterya ; docker compose up -d --build                      # première construction (longue)
./scripts/create-account.sh monlogin monmotdepasse 5                      # compte administrateur
```

Enfin, remettre le travail maison :

```powershell
cd D:\Alterya\alterya-doc\transfert\module-nyx
py -3 module.py --installer --controle     # ce qui serait fait
py -3 module.py --installer                # le faire
```

---

## Ce que le kit emporte

| Bloc | Poids | Pourquoi il ne se retélécharge pas |
|---|---:|---|
| `alterya-doc\` | ~1,9 Go | l'état du projet, les fiches de bugs, le journal, les lots, l'atelier de création d'objets, le module Nyx, le mode d'emploi pour créer un Altéré |
| `ia\` | 11 Mo | les recettes de débogage, les fiches de module, l'index de recherche |
| `.agents\` et `.claude\` | 1 Mo | les compétences et les agents spécialisés |
| `Key client\` et `~\.oneair` | 1 Mo | **la clé de signature du client — elle ne se régénère pas.** Sans elle, impossible de publier une mise à jour aux joueurs |
| `server\SWF\` | 16 Mo | deux fichiers absents du dépôt ; sans eux l'image du serveur ne se construit pas |
| `server\init-sql\*.sql` | 149 Mo | les huit fichiers de base d'origine, absents du dépôt ; **sans eux la base démarre vide** |
| mémoire de Claude | 1 Mo | ce que je sais du projet entre deux sessions |
| `C:\MCP\local-ia-mcp` | 58 Mo | le moteur de recherche dans la base de connaissances |
| deux derniers dumps | ~25 Mo | pour repartir de données réelles ; comptes en clair, **ne jamais partager** |
| client de test | 6 Go | seulement avec `-AvecClient` ; contient le sprite de Nyx et les objets maison |

## Ce qui ne voyage pas, exprès

- **`alterya\`** (le code) : il se reclone depuis le dépôt, à jour.
- **`archive-NE-PAS-USE\`** : l'ancien serveur 2.68 et les vieux essais. À laisser sur un disque
  de stockage, ou à jeter.
- **`sauvegardes\vps-export-2026-08-20`** (5,5 Go) : la copie complète de l'ancienne machine de
  Gueks. Périmée depuis le partenariat, mais à garder au chaud quelque part avant d'effacer
  l'ancien PC.
- **`serveur-alteria\oneair\`** : l'ancienne installation. Le kit lui a déjà pris les deux seules
  pièces irremplaçables (les fichiers d'exécution et ceux de la base).

---

## Les pièges connus

1. **Le client de test doit pointer sur le bon serveur.** Après remontage, vérifier
   `config.xml` dans `D:\OneAir-Local` : `127.0.0.1:15555`. Et `OneAir.exe` doit rester
   désactivé, sinon le lanceur va chercher les mises à jour en ligne et repointe le client
   ailleurs.
2. **Le fichier de configuration ne se recopie pas.** Il contient des mots de passe liés à
   l'ancienne base. On en génère un neuf sur place ; c'est ce que fait
   `installer-depot-alterya.ps1`.
3. **Les MCP sont à réenregistrer** sur la nouvelle machine (`claude mcp add`, et pour
   l'application Claude la config du paquet Microsoft Store — voir tes instructions globales).
4. **L'index de recherche est à reconstruire** : `python ia\outils\connaissance.py indexer`,
   avec Ollama qui tourne.
5. **Le dossier peut changer de nom.** Tous les raccourcis de `lancer\` et le script
   d'installation se repèrent tout seuls à partir de leur propre emplacement : rien à corriger.
