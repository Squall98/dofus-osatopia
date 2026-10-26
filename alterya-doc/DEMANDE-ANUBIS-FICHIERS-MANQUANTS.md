# Demande à Anubis — fichiers manquants dans hystoriadev/alterya

**Envoyée le 18 septembre 2026. En attente de réponse.**
Contexte complet : session Claude Code `2a4f468a-7347-4d8d-94fb-2f6b29920da2`
(18/09/2026, 19h18–19h43, projet `D:\Dofus Osatopia`).

---

## Ce qui a été demandé

1. **`server/SWF/`** — `AuthPatch.swf` et `DofusInvoker.swf`.
   Dans le `.gitignore` ; le `COPY SWF/` du Dockerfile échoue sans eux.
2. **`server/init-sql/`** — les 9 fichiers `00_` à `08_`, dont
   `02a_giny_world.sql` (84 Mo) et `02b_giny_world.sql` (46 Mo).
   Pas gitignorés, **jamais commités** (02a dépasse la limite GitHub de 100 Mo).
   Le dépôt ne contient que les sous-dossiers `osatopia-data/` et `securite/`,
   et l'entrypoint MySQL n'exécute **que** les fichiers à la racine de
   `/docker-entrypoint-initdb.d` — il n'entre pas dans les sous-dossiers.
   → un clone neuf démarre sur une **base vide**.
3. Si possible un **dump à jour de la prod** plutôt que le seed du 1er août,
   **sans la table `accounts`** (compte recréé avec `scripts/create-account.sh`).

## Ce qui n'a PAS été demandé, et pourquoi

- Les **17 variables `.env`** : se génèrent en local (`openssl rand -hex 32`).
- La **clé de signature** : voir plus bas — on l'a déjà, et elle ne sert pas au dev local.
- Le **client** : complet dans le dépôt (SWF patché, `cytrus.py` pour les ~10 Go
  d'assets Ankama, `build.sh`, launcher, zaap-server).

---

## S'il demande « pourquoi t'en as besoin »

> Pour bosser en local. Là je clone le dépôt, je build, et ça plante sur le
> `COPY SWF/` (les 2 swf sont dans le .gitignore) ; et même en passant outre,
> MySQL démarre sur une base vide — les `00_` à `08_` sont pas dans le dépôt,
> y'a que les sous-dossiers `osatopia-data/` et `securite/` et l'entrypoint
> MySQL rentre pas dedans.
>
> Du coup j'ai pas de cartes, pas de monstres, pas d'objets. Je peux rien
> tester, et donc rien push de propre. Je veux pas te faire perdre du temps à
> debug à ma place ou tester mes trucs sur la prod.

L'angle à tenir : ce sont des **fichiers de build**, pas des données sensibles.
Rien à voir avec un accès à sa VM.

### « Pourquoi le dump de la prod et pas le seed ? »

> Parce que si je dev sur le seed du 1er août et que la prod a bougé depuis, je
> vais te pondre des correctifs qui marchent chez moi et qui pètent chez toi. Je
> préfère que mon local colle à ce qui tourne vraiment. Et je veux pas les
> comptes joueurs — tu vires la table `accounts`, je me recrée un compte avec
> `create-account.sh`.

### « C'est gros / j'ai pas envie de versionner ça »

> Pas besoin de commit, `02a` fait 84 Mo de toute façon, GitHub le prendra pas.
> Un WeTransfer, un Drive, ou un dépôt privé à part, ce que tu préfères. C'est
> du one-shot, après je me débrouille.

### « Tu peux pas régénérer ? »

> Les `.env` oui, je les ai déjà faits. Mais les données du monde non, ça se
> régénère pas, et les swf non plus.

---

## La clé de signature (`manifest-sign-key.pem`) — ne pas la demander

**On l'a déjà.** Fournie par Gueks le 21 août 2026, installée dans
`C:\Users\Nykaro\.oneair\manifest-sign-key.pem` (hors dépôt), copie dans
`D:\Dofus Osatopia\Key client\`. Empreinte SPKI `b2f77f00…`, vérifiée conforme
à celle gravée dans le launcher.

**Et de toute façon elle ne sert pas au dev client local** (vérifié dans le code
le 20 septembre 2026) :

- Modifier le client en local = éditer + `client/build.sh` + lancer. Le `.pem`
  n'intervient qu'à la fabrication du **manifeste de mise à jour**, c'est-à-dire
  l'étape « je pousse ce build aux joueurs ».
- Pour tester le canal de mise à jour en local, **n'importe quelle clé fait
  l'affaire** : la clé *publique* est gravée en dur au build du launcher
  (`client/launcher/windows/BuildConfig.cs:49`). Comme le launcher est rebuildé
  localement, on y met sa propre clé publique et la validation passe. Un
  `openssl genrsa` suffit.
- `make-manifest.py` a un `--allow-unsigned`, mais le launcher est
  **fail-closed** : pas de `signature2` → mise à jour refusée
  (`client/launcher/windows/ManifestSecurity.cs:65`). L'option produit le
  fichier, elle ne permet pas de s'en servir.
- La clé privée d'Anubis est la seule que les launchers **déjà installés chez
  les joueurs** acceptent. C'est tout son intérêt — et la raison pour laquelle
  il aurait raison de ne pas la donner.

### /!\ Rotation en cours — encore une raison de ne PAS la demander

Découvert le 20 septembre 2026 dans le dépôt : `alterya/docs/rotation-cle-manifeste.md`
et `alterya/patchlogs/launcher-03-rotation-cle-signature.md`.

Un **audit du 16/09/2026** a classé en risque « élevé » le fait que l'ancienne clé
(`b2f77f00…`) soit détenue par **deux parties** — c'est-à-dire par toi, via le
paquet de passation de Gueks. Une rotation est donc en place :

| | Ancienne | Nouvelle |
|---|---|---|
| keyId | `b2f77f00b5d9c291` | `ff7f029c9efe7ad1` |
| Fichier | `~/.oneair/manifest-sign-key.pem` | `/root/.oneair/manifest-sign-key-2026-09.pem` (chez Anubis) |
| Constante launcher | `ManifestPublicKeyLegacyB64` | `ManifestPublicKey202609B64` |

- **Phase 1** (déjà dans le dépôt) : double signature. Le manifeste porte
  `signature`/`signature2` à l'ancienne clé + `signaturesV3` (tableau
  `[{keyId, sig}]`, algo `rsa2048-sha256-pkcs1-canon-v3`, qui signe aussi
  `builtAt` pour l'anti-rejeu). Les launchers neufs n'acceptent **que la v3**,
  sans repli, et connaissent les deux clés (`BuildConfig.ManifestPublicKeys`).
- **Phase 2** (à venir, quand plus aucun `OneAirLauncher/1.0` ne se manifeste
  pendant 30 jours) : `ManifestPublicKeyLegacyB64` est retiré du launcher et
  l'ancienne clé sort de la machine de build.

**Conséquences concrètes :**

1. **Ne demande pas la clé.** La rotation existe littéralement parce que tu
   détiens l'ancienne. Demander la nouvelle, c'est demander d'annuler l'audit.
2. La clé que tu as (`C:\Users\Nykaro\.oneair\`, `Key client\`) **sera révoquée**
   en phase 2. L'ancienne note « on est autonomes sur les patchs client » n'est
   donc plus vraie à terme : la publication de patchs client repasse côté Anubis.
3. Ça ne change **rien** pour le dev local : tu rebuild le launcher avec ta
   propre clé, et tu testes. C'est justement l'argument.

S'il en parle quand même :

> Nan la clé j'en ai pas besoin, c'est pour signer les màj côté joueurs. En
> local je rebuild le launcher avec ma propre clé, ça suffit pour tester.

---

## Rappels

- L'ancien PC (`D:\Dofus Osatopia\serveur-alteria\oneair\`) détient déjà toutes
  ces pièces — **à sauvegarder avant de basculer** sur le PC dédié.
- Règle du dépôt : personne ne pousse sur `main`, branche + pull request + une
  relecture.
- Squall a déjà dit « c'est pas pressé » dans le même fil : garder ce ton.
