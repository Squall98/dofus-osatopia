# Cahier des Charges - Bot d'Automatisation Web & Notifications

## Description du Projet
Création d'un script d'automatisation autonome s'exécutant sur un serveur Linux. Le bot sera capable de naviguer de manière "headless" (invisible, sans interface graphique) sur un site web protégé par le système anti-bots Cloudflare (serveur-prive.net). 
Son rôle principal est de vérifier l'état de connexion de l'utilisateur (à l'aide de cookies pré-enregistrés) et de cliquer sur un bouton d'action (ex: "Voter") à intervalles réguliers. 

**Sécurité et Alertes :** Si le bot détecte que la session a expiré ou qu'une vérification bloque l'accès, il ne tente pas de se reconnecter manuellement (pour éviter un blocage définitif). À la place, il se met en sécurité et envoie immédiatement une alerte en temps réel sur le téléphone de l'utilisateur via une notification Discord, pour que l'utilisateur mette à jour sa session manuellement.

## Technologies Utilisées
- **Langage de programmation** : Python 3 (Robuste et parfait pour l'automatisation).
- **Moteur d'automatisation** : Playwright (Plus moderne et plus rapide que Selenium. Il permet de simuler un vrai navigateur Chromium complet, ce qui est indispensable pour contourner basiquement Cloudflare et gérer les cookies de session persistants).
- **Système de Notification** : Webhook Discord (Natif, gratuit, et envoie directement des notifications "Push" sur l'application mobile Discord via la librairie standard `requests` de Python).
- **Environnement cible** : Serveur Linux (Machine Virtuelle Debian confirmée) fonctionnant en 24/7.
- **Gestion des Logs** : Un système de journalisation complet (`logging`) enregistrera chaque action, succès, ou erreur détaillée dans un fichier local `historique.log` avec la date et l'heure exactes.
1. **Initialisation** : Le script se lance et charge un fichier `cookies.json` qui contient ta session active (récupérée préalablement sur ton ordinateur).
2. **Navigation** : Le navigateur invisible se rend sur la page cible du site.
3. **Vérification d'état (Conditionnement)** :
   - **Cas A (Connecté)** : Si un élément "témoin" défini (ex: ton pseudo ou le bouton déconnexion) est visible sur la page, cela confirme que la session est valide. Le bot clique sur le bouton "Voter". Ensuite, il cherche le texte du compte à rebours (ex: "01 heures 19 minutes et 27 secondes"). Il extrait ces chiffres, calcule le temps d'attente exact en secondes, y ajoute une **marge de sécurité** (ex: 10 secondes), et se met en veille exacte pour cette durée.
   - **Cas B (Déconnecté/Bloqué)** : Si l'élément témoin est absent. Le bot n'effectue aucune action sur le site. Il envoie immédiatement une requête HTTP au Webhook Discord avec un message du type *"🚨 Session expirée ou blocage détecté !"*. Le bot se met ensuite en pause complète pour éviter le spam, en attendant une action humaine.

## User Review Required
> [!IMPORTANT]
> C'est la partie "Travail de l'utilisateur". Pour que je puisse finaliser l'écriture du code, tu devras me fournir ces informations (quand tu seras prêt à commencer la phase de développement) :
> 
> 1. **Sélecteur CSS de l'élément "Témoin"** : (Trouvé avec F12 > Inspecter). L'ID ou la classe d'un élément qui n'apparaît QUE quand tu es bien connecté.
> 2. **Sélecteur CSS du bouton "Voter"**.
> 3. **Sélecteur CSS du texte du compte à rebours** : (Le bloc qui contient "XX heures XX minutes...").
> 4. **L'URL de ton Webhook Discord** : (À créer dans les paramètres d'un salon privé sur ton serveur Discord).
> 5. **Fichier Cookies** : Tu devras installer une extension comme *Cookie-Editor* ou *EditThisCookie* sur ton navigateur PC pour exporter tes cookies au format JSON et les mettre sur ton serveur Linux.

## Open Questions
> [!NOTE]
> ✅ **Toutes les questions sont résolues !** 
> - Serveur : Debian
> - Nombre de comptes : 1
> - Logs : Détaillés avec horodatage
> - Pause : Mise en veille totale (infinie) en cas de déconnexion pour préserver la sécurité du bot.

## Proposed Changes
Lorsque tu auras validé ce plan, je créerai les fichiers suivants :

### Script Principal
#### [NEW] `bot_vote.py`
Le script Python final, commenté et prêt à l'emploi.

#### [NEW] `requirements.txt`
Le fichier listant les modules à installer (`playwright`, `requests`).

#### [NEW] `instructions_installation.md`
Un petit guide contenant les commandes bash exactes à taper sur ton serveur Linux pour tout installer et lancer le bot pour qu'il tourne même quand tu fermes ta console (en utilisant `screen` ou `tmux`).

## Verification Plan
### Tests Manuels à réaliser ensemble
- **Étape 1** : Lancer le script avec des cookies volontairement erronés ou absents pour tester le système d'alerte. Vérifier que ton téléphone reçoit bien la notification Discord.
- **Étape 2** : Lancer le script avec les bons cookies. Vérifier dans les logs de la console que le bot a bien trouvé le bouton "Voter" et cliqué dessus avec succès.
