# Bot Vote Dofus — contexte projet

Bot autonome qui vote toutes les 1h30 pour le serveur **Altéria - Osatopia 2 modifié**
sur serveur-prive.net, tourne 24/7 sur une VM Debian, et remonte tout sur Discord.

**Ce dossier contient les sources de référence. Le déploiement réel est sur la VM.**

---

## Accès

| Quoi | Comment |
|---|---|
| VM Debian (`FreeLLMAPI`) | `ssh freellmapi` (LAN `192.168.X.X`) ou `ssh freellmapi-ts` (Tailscale `IP-TAILSCALE`) |
| Dossier du bot | `/home/ebonhold/bot_vote` |
| Tableau de bord web | `http://192.168.X.X:8787/?jeton=<jeton.txt>` |

Le tableau de bord permet **tout sans SSH** : verdict en clair, état, journal en
direct, remplacement des cookies (validés avant écriture), redémarrage, et
**réglages** (vote auto, verbosité Discord, heure du récap, délais de reprise).
Les webhooks ne sont volontairement pas éditables : une faute de frappe couperait
les alertes au pire moment.

Le PC de Nykaro bascule entre le LAN `192.168.1.x` et Tailscale selon le réseau.
Si `ssh freellmapi` échoue, essayer `freellmapi-ts`, et vérifier l'état de Tailscale
des deux côtés. Les deux adresses ont la même clé d'hôte.

VM : Debian 12 **aarch64**, Python 3.11, sudo sans mot de passe, 2 Go RAM, systemd.

---

## Services

```bash
sudo systemctl status bot-vote        # le bot
sudo systemctl status bot-vote-web    # le tableau de bord
tail -f ~/bot_vote/historique.log     # journal (heure de Paris)
```

Les deux services ont `TZ=Europe/Paris` ; **la VM elle-même est en UTC**, donc
`date` en SSH affiche 2 h de moins que les logs du bot. C'est normal.

---

## Contraintes techniques à ne pas oublier

- **ARM64** : Playwright ne fournit pas de Chromium pour cette architecture.
  On utilise le Chromium système (`/usr/bin/chromium`) via `executable_path`.
  Toujours installer avec `PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1`.
- **Pas de captcha dans le parcours connecté** : EasyVote est actif sur le compte,
  le site retire lui-même le MTCaptcha. Déconnecté, il réapparaît. Le bot ne
  contourne aucun captcha et ne doit pas être modifié pour le faire.
- **L'état du vote se lit sur `#voteForm[data-vote-cooldown-locked]`**, pas sur le
  texte affiché. Le texte ne sert qu'à calculer la durée de veille.

## Pièges déjà rencontrés (ne pas les réintroduire)

| Piège | Conséquence | Garde-fou en place |
|---|---|---|
| La page affiche un 2ᵉ compteur « Prochain reset des classements dans 13 jours… » | Lu comme un cooldown → bot endormi 14 h | Lecture confinée au bloc de vote + rejet de toute durée > 2 h |
| `extraire_secondes` sans les jours | « 13 jours 14 h » lu comme 14 h | Les jours sont comptés |
| Absence de lien « Se connecter » = connecté | Page de défi Cloudflare prise pour une session valide | `page_est_le_site()` exigé avant toute conclusion par l'absence |
| **HTTP 522 (site down) pris pour une session expirée** | Bot arrêté 1 nuit alors que les cookies étaient bons — c'est serveur-prive.net qui était down | `raison_acces_impossible()` traite tous les 5xx/52x comme un incident transitoire ; la session n'est jugée que depuis une vraie page du site |
| Abandon après N défis Cloudflare | 6 votes perdus alors que le blocage était levé | Le bot **n'abandonne jamais**, il réessaie toutes les heures |
| « Vous avez déjà voté » traité comme un échec | Ping inutile après un redémarrage | Traité comme un cooldown, durée lue dans le message |
| **Bandeau de consentement RGPD** (`.fc-consent-root`) apparu sur le site | Il intercepte le clic → 31 votes ratés | `neutraliser_bandeau_consentement()` le retire du DOM **sans y répondre**, au chargement et avant chaque clic |

**Sur le bandeau de consentement** : le bot ne clique **jamais** « Tout accepter » —
ce serait donner un consentement publicitaire au nom de Nykaro à chaque visite, et
le dialogue ne propose aucun « Tout refuser ». Il écarte l'overlay sans répondre :
rien n'est accepté, aucun cookie de consentement n'est posé. Si Nykaro veut trancher,
il répond dans son navigateur puis réexporte ses cookies.

---

## Discord

Serveur **Squall-BBD**, catégorie *Bot Dofus*, 3 salons / 3 webhooks :

- `#vote-alertes` — ce qui demande une action (avec ping)
- `#vote-journal` — un embed par cycle (~16/jour)
- `#vote-recap` — bilan quotidien à 09h00

---

## Que faire en cas d'alerte

| Alerte | Réaction |
|---|---|
| **Cloudflare** (`HTTP 403`, `cf-mitigated: challenge`) | Attendre. Le bot réessaie tout seul et prévient au retour à la normale. Si ça dure des heures : redémarrer la box (nouvelle IP publique) puis *Redémarrer le bot* |
| **Session expirée** | **Vérifier d'abord** avec `--inspect` : si `connecte: True`, ce n'était pas la session (site down ou Cloudflare) — relancer suffit. Sinon, réexporter les cookies et les coller dans le tableau de bord |
| **Le site ne répond pas** (5xx / 52x) | Rien à faire. Le bot réessaie et prévient au retour à la normale |
| **Vote échoué** | Regarder la réponse du site dans l'alerte. Vérifier qu'EasyVote est toujours actif sur le compte |

Les cookies actuels sont valides jusqu'en **février 2027** (`remember_web_*`) :
ce n'est presque jamais eux la cause d'un problème.

Diagnostic rapide, sans rien casser :

```bash
ssh freellmapi 'cd ~/bot_vote && ./venv/bin/python bot_vote.py --check'
ssh freellmapi 'cd ~/bot_vote && ./venv/bin/python bot_vote.py --inspect'
```

---

## Fichiers

| Fichier | Rôle |
|---|---|
| `bot_vote.py` | Le bot. CLI : `--check`, `--test-discord`, `--recap`, `--once`, `--inspect` |
| `tableau_bord.py` | Interface web (Flask), port 8787 |
| `instructions_installation.md` | **Doc de référence complète** — à lire en premier |
| `config.example.json` | Modèle de config (le vrai `config.json` est sur la VM, avec les webhooks) |
| `bot-vote.service`, `bot-vote-web.service` | Unités systemd |
| `cahier_des_charges.md` | Spec d'origine |
| `exports/` | Archive de la conversation de conception |

Non versionnés / présents uniquement sur la VM : `config.json`, `cookies.json`,
`etat.json`, `jeton.txt`, `historique.log`.

---

## Convention

Répondre en français, tutoiement.
Après toute modification de `bot_vote.py` ou `tableau_bord.py` : déployer par `scp`
vers `~/bot_vote/`, puis `sudo systemctl restart bot-vote` (ou `bot-vote-web`),
et vérifier `historique.log`.
