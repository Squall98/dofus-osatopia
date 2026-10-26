# Bot Vote Dofus — installation et exploitation

Le bot est **déjà installé** sur la VM Debian `FreeLLMAPI`, dans `/home/ebonhold/bot_vote`.
Ce document sert de référence pour l'exploiter au quotidien et pour réinstaller from scratch si besoin.

---

## 1. Accès au serveur

La VM est joignable via Tailscale (le LAN `192.168.1.x` n'est plus routé depuis le PC) :

```bash
ssh freellmapi
```

L'alias est déjà dans `~/.ssh/config` côté Windows. Équivalent complet : `ssh ebonhold@IP-TAILSCALE`.

---

## 2. Ce qui est déjà fait

| Élément | État |
|---|---|
| Paquets système (`python3-venv`, `chromium`, `fonts-liberation`) | installés |
| Environnement Python `venv` + `playwright` 1.62 + `requests` 2.34 | installé |
| Chromium 151 (ARM64, `/usr/bin/chromium`) | installé et piloté par Playwright |
| Franchissement de Cloudflare en headless | testé, HTTP 200 |
| Service systemd `bot-vote` | installé et activé au boot |
| Parsing du compte à rebours | testé (9/9 cas) |

> **Note ARM64** : Playwright ne fournit **pas** de build Chromium pour Linux ARM64.
> C'est pour ça qu'on utilise le Chromium de Debian via `executable_path`, et que
> `playwright install chromium` est inutile ici (il échouerait).

---

## 3. Les 2 choses qu'il reste à fournir

### 3.1 Le webhook Discord

1. Sur Discord : **Paramètres du salon** → *Intégrations* → *Créer un webhook* → **Copier l'URL**.
2. Sur le serveur :

```bash
ssh freellmapi
nano ~/bot_vote/config.json
```

Renseigne :

```json
"webhook_discord": "https://discord.com/api/webhooks/....",
"discord_user_id": "TON_ID_DISCORD"
```

`discord_user_id` est optionnel mais recommandé : il déclenche une **mention**, ce qui force
la notification push sur le téléphone même si le salon est en sourdine.
Pour l'obtenir : Discord → Paramètres → Avancés → *Mode développeur*, puis clic droit sur ton
pseudo → *Copier l'identifiant*.

Test immédiat :

```bash
cd ~/bot_vote && ./venv/bin/python bot_vote.py --test-discord
```

Tu dois recevoir la notification sur ton téléphone.

### 3.2 Les cookies de session

1. Sur ton PC, connecte-toi à `serveur-prive.net`.
2. Installe l'extension **Cookie-Editor**.
3. Sur le site, ouvre l'extension → **Export** → *Export as JSON* (copie dans le presse-papier).
4. Sur le serveur :

```bash
ssh freellmapi
nano ~/bot_vote/cookies.json    # coller, puis Ctrl+O, Entrée, Ctrl+X
chmod 600 ~/bot_vote/cookies.json
```

Le script accepte **les deux formats** sans conversion manuelle :
l'export d'extension (liste de cookies) et le `storage_state` de Playwright.

Vérification :

```bash
cd ~/bot_vote && ./venv/bin/python bot_vote.py --check
```

---

## 4. Lancement

```bash
sudo systemctl start bot-vote      # démarrer
sudo systemctl status bot-vote     # état
sudo systemctl restart bot-vote    # après mise à jour des cookies
sudo systemctl stop bot-vote       # arrêter
```

Le service est **activé au boot** : la VM redémarre, le bot repart tout seul.

---

## 5. Suivre ce que fait le bot

```bash
tail -f ~/bot_vote/historique.log        # journal du bot (horodaté, rotation 5 x 2 Mo)
journalctl -u bot-vote -f                # flux systemd en direct
journalctl -u bot-vote --since "1 hour ago"
```

---

## 5 bis. Le tableau de bord web

Interface pour diagnostiquer et débloquer le bot **sans SSH**, depuis le téléphone.

**URL** (le jeton est dans `~/bot_vote/jeton.txt`) :

```
http://192.168.X.X:8787/?jeton=<TON_JETON>
```

Depuis l'extérieur, via Tailscale : remplace l'IP par `IP-TAILSCALE`.
Le jeton est mémorisé dans un cookie au premier accès — ensuite, l'URL nue suffit.
**Mets-la en favori sur l'écran d'accueil de ton téléphone.**

Ce qu'elle donne :

- **un verdict en clair** en haut de page, avec la marche à suivre : le journal est
  traduit en « voilà ce qui se passe, voilà ce que tu dois faire » ;
- l'état du service, la validité de la session, les compteurs de votes ;
- **un champ pour coller un export Cookie-Editor** : le contenu est validé
  (JSON correct, cookies exploitables, présence du `remember_web_*`) *avant*
  d'écraser l'existant, l'ancien fichier est sauvegardé en `.precedent`, et le
  service redémarre tout seul ;
- des boutons : redémarrer / arrêter / démarrer, tester Discord, diagnostiquer,
  forcer le récap ;
- le journal, rafraîchi toutes les 10 s, erreurs en rouge.

**Réglages modifiables depuis l'interface** : voter automatiquement (on/off),
flux détaillé Discord, récap quotidien et son heure, marge de sécurité, délais de
reprise après blocage, seuil d'alerte. Chaque valeur est validée (bornes, format
horaire, cohérence entre délais) avant écriture, l'ancien `config.json` est
sauvegardé en `.json.precedent`, et le bot redémarre seul.

Les **webhooks ne sont pas éditables** depuis l'interface, délibérément : une
faute de frappe couperait les alertes précisément quand tu en as besoin. Ils se
changent en SSH dans `config.json`.

Gestion du service :

```bash
sudo systemctl status bot-vote-web
sudo systemctl restart bot-vote-web
```

**Portée de l'accès** : le serveur écoute sur le LAN et le tailnet, jamais sur
Internet — aucun port n'est ouvert sur la box. La seule protection est le jeton :
qui l'a peut redémarrer le bot et remplacer les cookies. Il est en `chmod 600`.
Pour le révoquer : supprime `jeton.txt` et redémarre `bot-vote-web`, un nouveau
est généré.

## 6. Modes de diagnostic

```bash
cd ~/bot_vote

./venv/bin/python bot_vote.py --check          # config + cookies, sans toucher au site
./venv/bin/python bot_vote.py --test-discord   # teste les deux canaux Discord
./venv/bin/python bot_vote.py --recap          # envoie le récap maintenant
./venv/bin/python bot_vote.py --once           # un seul passage, puis quitte
./venv/bin/python bot_vote.py --inspect        # dump des sélecteurs, session réelle
./venv/bin/python bot_vote.py --verbeux        # logs de debug
```

`--inspect` est l'outil à dégainer si le site change : il affiche ce que le bot voit
réellement (connecté ou non, présence du formulaire, du captcha, du compte à rebours).

---

## 7. Comportement du bot

| Situation | Réaction |
|---|---|
| Connecté, cooldown en cours | Lit le compte à rebours, dort exactement le temps restant + 20 s de marge |
| Connecté, vote ouvert | **Clique sur « Je vote maintenant »**, attend la confirmation du site, notifie Discord, puis se rendort jusqu'au créneau suivant |
| Le clic échoue | Alerte Discord avec mention (le bot n'insiste pas), nouvelle tentative au cycle suivant |
| Site injoignable (5xx / 52x Cloudflare) | **Réessaie indéfiniment**, comme pour Cloudflare. Aucune conclusion sur la session |
| Session expirée | Alerte + **pause complète** — mais uniquement si le lien « Se connecter » apparaît sur une **vraie page du site** |
| Défi Cloudflare | **Réessaie indéfiniment** : 5, 10, 20, 40 min puis toutes les heures. Alerte à la 1ʳᵉ occurrence, puis une seconde à la 6ᵉ tentative — et une notification de **retour à la normale** quand ça repart. Le bot n'abandonne jamais |
| Le site répond « vous avez déjà voté » | Traité comme un cooldown, pas comme un échec : la durée annoncée par le site est utilisée pour la veille. Aucune alerte |
| Erreur réseau | Réessai après 5 min ; alerte Discord au bout de 3 échecs consécutifs |
| `systemctl stop` | Arrêt propre (le sommeil est interruptible, pas d'attente de 1h30) |

### Ce qui remonte sur Discord

Le bot écrit sur **deux canaux logiques** :

**Canal ALERTES** — ce qui demande une action de ta part (avec ping) :
vote enregistré, vote échoué, session expirée, blocage Cloudflare,
cookies illisibles, erreurs réseau répétées.

**Canal JOURNAL** — le flux détaillé :

- **un embed par cycle** (~16/jour) : session, code HTTP, durée du cycle,
  compte à rebours lu, heure de reprise prévue ;
- **un récap quotidien** à 09h00 : votes réussis/ratés, cycles effectués,
  incidents réseau, sessions perdues, redémarrages, dernier vote,
  prochain vote, période couverte, dernière erreur.

Par défaut les deux canaux pointent sur le même webhook. Pour les séparer,
crée un webhook dans un second salon et renseigne :

```json
"webhook_discord_logs": "https://discord.com/api/webhooks/..."
```

Puis `sudo systemctl restart bot-vote`. Tes alertes restent alors lisibles,
le flux part ailleurs.

Les compteurs du récap vivent dans `etat.json` : ils survivent aux redémarrages
et sont remis à zéro après chaque envoi du récap.

### Les blocages Cloudflare (retour d'expérience)

Constaté en production les 21 et 22/08/2026 : Cloudflare challenge périodiquement
l'IP de la VM (`HTTP 403`, `cf-mitigated: challenge`, titre « Un instant… »).

Ce qu'on a appris :

- **c'est transitoire** — le blocage du 21/08 s'est levé seul, suivi de 7 votes
  d'affilée dans la nuit, sans aucune intervention ;
- **abandonner coûte cher** — le 22/08 le bot a renoncé à 11h45 alors que le site
  était de nouveau accessible bien avant : ~6 votes perdus pour rien. D'où la
  règle actuelle : **on n'abandonne jamais**, on espace les essais à une heure ;
- **rien à faire dans la plupart des cas** : attendre suffit. Si ça s'éternise,
  redémarrer la box change l'IP publique et débloque presque toujours.

Le bot ne cherche pas à franchir le défi — c'est un contrôle anti-bot. Il se
contente de repasser plus tard, ce qui est le comportement correct d'un client.

### Piège connu : le compteur de reset des classements

La page de vote affiche **deux compteurs différents** :

1. le cooldown de vote, dans le bloc de vote :
   « Vous avez déjà voté pour ce serveur, revenez dans **00 heures 51 minutes et 02 secondes** pour voter à nouveau. »
2. le reset mensuel du classement, ailleurs dans la page :
   « Prochain reset des classements & votes dans **13 jours 14 heures 16 minutes et 29 secondes** »

Une lecture élargie à toute la page attrape le second et endort le bot pendant
des heures alors que le vote est ouvert — c'est arrivé le 18/08/2026, un vote raté.

Trois protections sont en place :

- la lecture du compteur est **confinée au bloc de vote** et exige la formulation
  exacte (« revenez dans … pour voter ») ;
- `extraire_secondes` **compte les jours**, sinon « 13 jours 14 heures » se lit 14 h ;
- toute durée supérieure à **2 h** est rejetée avec un warning : le cooldown du
  site est de 1h30, une valeur au-dessus ne peut pas en être un.

Surtout, l'état du vote est déterminé par le drapeau `data-vote-cooldown-locked`
posé par le site sur `#voteForm`, **pas** par le texte affiché. Le texte ne sert
qu'à calculer la durée de veille. Si tu touches à cette logique, garde cet ordre.

### Le point captcha

Déconnecté, le formulaire de vote embarque un **MTCaptcha**. Connecté avec
**EasyVote actif**, le site le retire lui-même (« Pas de captcha à compléter pour voter »)
et le vote se réduit à un clic sur `#voteBtn` — vérifié sur ta session :
`mtcaptcha: 0`, `champ_token: XXX, `EasyVote: ON`.

Le bot ne contourne donc aucun captcha, il n'y en a pas dans ce parcours. Si le site
en réintroduisait un, le clic échouerait et tu recevrais une alerte Discord au lieu
que le bot s'acharne. Dans ce cas, passe `"vote_automatique": false` : il repassera en
mode rappel (notification push quand le vote s'ouvre, tu votes en un tap).

En pause complète, le bot sort avec le code 2 et systemd **ne le redémarre pas**
(`RestartPreventExitStatus=2`) : c'est volontaire, ça évite de marteler le site avec une
session morte. Il repart avec `sudo systemctl restart bot-vote` une fois les cookies à jour.

---

## 8. Réglages (`config.json`)

| Clé | Défaut | Rôle |
|---|---|---|
| `url_cible` | page de vote Altéria | Page surveillée |
| `vote_automatique` | true | `false` = le bot ne clique pas, il envoie seulement un rappel Discord |
| `webhook_discord_logs` | `""` | Webhook d'un **second salon** pour le flux détaillé et le récap. Vide = tout arrive dans le salon d'alertes |
| `discord_verbeux` | true | Un embed structuré à chaque cycle (~16/jour) |
| `recap_quotidien_actif` | true | Active le bilan quotidien |
| `recap_quotidien_heure` | `"09:00"` | Heure d'envoi du récap, **en heure française** |
| `marge_securite_secondes` | 20 | Marge ajoutée au compte à rebours |
| `intervalle_verification_secondes` | 300 | Fréquence de revérification quand le vote est ouvert |
| `intervalle_rappel_secondes` | 3600 | Délai minimum entre deux rappels Discord (anti-spam) |
| `pause_erreur_secondes` | 300 | Attente après une erreur réseau |
| `max_erreurs_avant_alerte` | 3 | Échecs consécutifs avant d'alerter |
| `headless` | true | Mettre `false` uniquement pour du debug avec écran |

Après modification : `sudo systemctl restart bot-vote`.

---

## 9. Réinstallation complète (si la VM est réinitialisée)

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip chromium fonts-liberation

mkdir -p ~/bot_vote && cd ~/bot_vote
# (copier bot_vote.py, config.example.json, requirements.txt, bot-vote.service)

python3 -m venv venv
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 ./venv/bin/pip install -r requirements.txt

cp config.example.json config.json && nano config.json   # webhook + user id
nano cookies.json && chmod 600 cookies.json              # cookies exportés

sudo cp bot-vote.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now bot-vote
```

`PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1` est **obligatoire** en ARM64 : sans lui, pip tente de
télécharger un Chromium qui n'existe pas pour cette architecture.

---

## 10. Incident réseau rencontré au déploiement

Le DNS de la VM était cassé : Tailscale avait laissé un `/etc/resolv.conf` figé pointant vers
MagicDNS (`100.100.100.100`), qui renvoyait `SERVFAIL` sur tous les noms publics — `apt` ne
pouvait plus rien télécharger.

Correctif appliqué : `/etc/resolv.conf` a été remis en lien symbolique vers
`/run/systemd/resolve/resolv.conf` (l'état d'origine, avant Tailscale), et `systemd-resolved`
a été redémarré. L'ancien fichier est sauvegardé dans `/etc/resolv.conf.tailscale-stale.bak`.

Si la résolution DNS retombe en panne :

```bash
resolvectl status | grep -E "Current DNS|DNS Servers"
sudo ln -sf /run/systemd/resolve/resolv.conf /etc/resolv.conf
sudo systemctl restart systemd-resolved
getent hosts deb.debian.org && echo "DNS OK"
```
