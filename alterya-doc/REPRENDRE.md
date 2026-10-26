# Où on en est — Altérya (état au 19 septembre 2026)

## ⭐ Nouveau dispositif : le dépôt d'équipe (18-19 septembre 2026)

Partenariat avec **Anubis** (ex-Hystoria). Le jeu tourne sur **sa** machine ; on n'y a pas accès
et on n'en veut pas. Tout passe par le dépôt **`hystoriadev/alterya`** : branche, demande de
fusion, relecture, et c'est le propriétaire du dépôt qui met en ligne. **Personne ne pousse sur
`main`.** La machine de Gueks, `/opt/oneair` et les lots de greffe (`deployer.sh`) sont périmés.

**Fait le 19 septembre** : le dépôt est copié dans `D:\Dofus Osatopia\alterya\` (4 413 fichiers),
complété avec les pièces qu'il ne contient pas et qui étaient sur l'ancienne installation (les
deux fichiers d'exécution du serveur, les huit fichiers de base d'origine, 149 Mo). Le module de
sauvegarde du travail maison a été complété (deux commandes de chat) et copié dans
`sauvegardes\module-nyx-20260919\`.

**La bascule se fera sur un PC dédié**, que Nykaro prépare (19 septembre). Cette machine-ci reste
en l'état en attendant. Le **kit de migration** est prêt dans `MIGRATION\` : un script rassemble
sur un disque externe tout ce qui ne se retélécharge pas (doc, base de connaissances des IA,
atelier de création d'objets, module Nyx, clé de signature, pièces hors dépôt, mémoire de
Claude, MCP), un autre le remonte là-bas. Mode d'emploi : `MIGRATION\LISEZ-MOI.md`.
Tous les raccourcis et scripts se repèrent désormais **à partir de leur propre emplacement** :
le dossier peut changer de nom ou de disque sans rien casser.

📖 **Tout le détail, et surtout la liste de ce qui risque d'être perdu :
[`pages/BASCULE-VERS-LE-DEPOT.html`](pages/BASCULE-VERS-LE-DEPOT.html).**

**Nouveautés d'Anubis déjà dans le dépôt** (18 fichiers serveur qui n'existent pas chez nous) :
console d'administration sécurisée, garde du chat, garde des connexions, verrou de combat,
échanges de placement, hôtel des ventes à distance, butin rayonnant, règles de déplacement,
visibilité du staff, noms de personnages et de guildes, secret d'API interne. Plus trois
chantiers sur des branches : animations à 40 images par seconde, butin rayonnant, Kolizéum
d'Altérés en un contre un.

**À voir au point avec lui dimanche soir** : un dump à jour de la production sans la table des
comptes ; lui signaler que les huit fichiers de base d'origine manquent au dépôt (sans eux la
base démarre vide) ; la répartition du travail ; et le sort du travail maison des trois derniers
jours (Nyx, l'effet 2886, l'atelier de création d'objets).

---

## État précédent (15 septembre 2026)

> Ce fichier est **l'état**, pas l'histoire : un bloc par chantier, qui remplace le précédent, 150 lignes maximum.
> L'histoire est dans [`journal/`](journal/) (un fichier par mois, ajout en fin) ; l'ancien contenu de ce fichier (12 août → 12 septembre) est conservé dans [`journal/2026-08-12_2026-09-12-historique-REPRENDRE.md`](journal/2026-08-12_2026-09-12-historique-REPRENDRE.md).

## Production (VM) — sortie de bêta le 12 septembre 2026

- Fait et vérifié : onglet « Ouverture » du panel admin, launcher téléchargeable (`https://alterya.online/telecharger`), connexions **fermées** (staff seulement), outils de bêta coupés, pseudos réservés, remise à zéro faite après sauvegarde `manual-20260911-231912.sql.gz`. Détail : `transfert/ouverture-20260912/`.
- **Le jour J** : panel admin → Ouverture → cocher « Connexions ouvertes à tous » (effet en 5 s) ; régler plafond et connexions simultanées si besoin (0 = sans limite).
- **Non prouvé en jeu** (demande deux comptes) : « position dans la file », « serveur complet », refus d'un pseudo réservé à la création. Recette reprise par Gueks.
- **En attente de Nykaro** : ménage des comptes de jeu inatteignables (`test` 532 et 534, `testnyka` 535), renommage du compte administrateur id 1 nommé `test`, contrainte d'unicité sur `accounts.Username`.

## Bot Discord « Altérya Bot » (17 septembre 2026)

- Conteneur `alteria-bot`, `/opt/alteria-bot` sur la VM. Audit complet : `pages/bot-discord-alterya.html`.
- **En prod, fait** : `/clear` sans membre réparé, et le bouton du règlement répond tout de suite (lot `transfert/bot-correctifs`, bot redémarré le 17/09 à 14:22). Non revu en jeu depuis.
- **En prod** : panel web `https://alterya.online/admin/bot/` (lot `transfert/bot-panel`, vu par Nykaro le 17/09), niveau modifiable directement, rôles de palier synchronisés.
- **En prod (17/09 au soir)** : lots 2 et 3 livrés — historique des niveaux et restauration, alertes d'erreur expliquées en français, rôles de palier (un seul à la fois, rendus au retour d'un membre), textes de bienvenue et de règlement modifiables, tickets depuis le panel, `/setup wipe` protégé, lien « Bot Discord » dans le menu admin, journal de toutes les commandes, recopie du journal d'audit Discord, fiche membre, sanctions depuis le panel, paliers d'avertissement réglables avec expiration, statistiques.
- Côté Discord : rôles ⚜️ Admin et 🔰 Chef Modérateur créés, 8 rôles de palier en double supprimés, hiérarchie remise en ordre, 20 paliers créés, panneau des rôles réparé (3 boutons).
- **Non vérifié en conditions réelles** : sanctions depuis le panel, paliers automatiques, fiche membre, statistiques — à essayer sur un compte de test.
- Le lien « 🤖 Bot Discord » du menu admin est aussi ajouté en local (`server/web/templates/app.html`) : il ne sera pas perdu au prochain déploiement du site depuis le local.
- ⚠️ Les sources du site sur la VM (`/opt/oneair/server/web`, réécrites le 17/09 à 10:25) sont **en retard** sur le binaire qui tourne. Ne pas reconstruire `web` à partir de ces sources. Les sources exactes de la prod sont dans `/opt/oneair-site-build/web-lienbot-20260917`, avec en plus le lien vers le panel du bot.

## Chantiers en pause (ordre de Nykaro du 10 septembre)

Dragon Cochon et vagues, Skeunk/Nagate, capture Kwakwa, autres monstres du fil Kwaks. Sources et essais locaux conservés dans `transfert/donjons-local-20260910/`.

## Compilé sur la VM mais pas prouvé actif

- Capture normale / Kroma séparée : le World utilisait encore l'ancienne image (`transfert/capture-panel-20260907`).
- Potions de classe : activation en attente (`transfert/potions-classe`).
- Guildes dons/bonus et percepteurs : VM compilée sans rechargement ; ne pas reprendre les anciens travaux de guilde (`transfert/guildes-dons-percepteurs`, `guildes-complet`).

## Travail local non livré, à garder

- Variante Forgerons et guilde expérimentale : `transfert/synchronisation-20260907/sauvegarde-local/Sources/`.
- Relecture des équipements rapides : neuf défauts, rien déployé — `suivi/presets-relecture-2026-09-03.md`.
- Correctifs en attente relevés par l'audit local/prod : `transfert/audit-local-prod/CORRECTIFS-EN-ATTENTE.md`.
- **Outil de création d'objets (16-18 septembre)** : `outils/creer-objet/` (page `http://127.0.0.1:7820`, mode d'emploi `LISEZ-MOI.md`) — équipements, consommables, bonbons à durée en combats, panoplies (objets du jeu inclus, panoplies du jeu modifiables), familiers et montiliers (apparence d'un monstre ou squelette `.swl` fourni), PNJ (dialogue, boutique), monstres (clones). **Altérés : section `alteres` de `creer-objet.py` écrite le 18 septembre** (sort d'invocation dans `Spells.d2o`/`SpellLevels.d2o` avec l'effet 181 repointé sur notre monstre, `Modsters.d2o` indexée par le sort, illustration `content/gfx/modsters/<monstre>.swf`, tables `alteres_templates` et `alteres_zones`). Testée sur une copie du client et en transaction annulée sur la base ; **pas encore d'onglet dans la page** et pas encore prouvée en jeu. Fiche prête pour compléter le côté client de Nyx : `transfert/nocturnyx/nyx-client.json`. Plage d'objets 32672-32767 laissée à Nyx (l'outil s'arrête à 32671). Kroma non géré. Tout est **local** (client `D:\OneAir-Local` + base locale). Code serveur local modifié pour les bonbons maison : `OneAirShigekax.IsCandyWithTaste` + appel en tête de `OneAirItemUses.DispatchEffects` (sauvegardes `.bak-avant-bonbons-maison-20260918`), compilé et chargé en local, **jamais greffé sur la VM**. Commande locale `commands/videinv.csx` (`.videinv`). Prouvé en jeu : anneau custom, icône, texte libre, PNJ 8673 (dialogue, boutique) et monstre 20173 (Nykaro, 18 septembre). Pas encore prouvé en jeu : bonbon 32432, panoplie, consommable à titre/émote, familier 32609. Passer un objet en prod = lot de greffe à écrire (client signé + SQL + ce code serveur pour les bonbons).

## Nyx — premier altéré entièrement maison (18 septembre 2026)

> 💾 **PC NEUF : tout est dans `transfert/module-nyx/` (30 Mo).** Copie le
> dossier entier sur la nouvelle machine, puis `py -3 module.py --installer`.
> Il porte ce que git ne porte pas (sprite 14 Mo, modèle Meshy, illustration),
> **greffe** nos 5 fichiers C# en vérifiant la version du dépôt avant d'écrire,
> pose les 2 outils client et les 2 commandes `.csx` absentes du dépôt, et
> rejoue la donnée par scripts. Mode d'emploi :
> `transfert/module-nyx/LISEZ-MOI.md`.

> 📖 **Le mode d'emploi complet, pour refaire un altéré de zéro :
> [`CREER-UN-ALTERE-DE-A-A-Z.md`](CREER-UN-ALTERE-DE-A-A-Z.md).** Écrit pour
> être donné tel quel à une IA de relève : les six pièces d'un altéré, la
> chaîne du sprite, la base, le client, les sorts, les effets visuels, et le
> catalogue des pièges silencieux.

**Prouvé en jeu, tout est LOCAL** (base locale + client `D:\OneAir-Local`),
rien sur la VM. Dossier et mode d'emploi : `transfert/nocturnyx/LISEZ-MOI.md`.

- Template et monstre **7714**, rareté unique, ni Kroma ni zone de spawn — il
  se donne par `.alteregive 7714`. Certificat **32700**, sort d'invocation
  **28600** (niveaux 21200001-3), sorts de combat hérités du Gouledogue.
- Sprite maison **bones 16200** dans `content/gfx/sprites/bones0_27.d2p`
  (14,4 Mo, 65 classes, 8 directions, 18 images de marche). Modèle 3D dans
  `serveur-alteria/oneair/client/art-pets/models/nyx/nyx.glb` — fait sur Meshy
  (abonnement Pro, ~9,50 €, licence privée ; 30 crédits par créature, donc
  ~33 par mois avec le forfait).
- Chaîne complète : Meshy → `art-pets/render-model.py` (Blender) →
  `art-pets/build-pet-3d.py` → `art-pets/patch-pet-sprites.py`. Deux pages de
  contrôle HTML l'accompagnent : `faire-planche-attribution.py` (c'est l'humain
  qui attribue les directions — la mesure ne sait pas distinguer la face du dos)
  et `faire-planche-controle.py` (les 8 directions animées à 25 i/s). **On ne
  pousse qu'après validation sur la planche.**

- **Ses 3 sorts maison, faits le 18 septembre** : Croissant de Nyx **28601**,
  Traque Astrale **28602**, Éclipse Totale **28604**, plus deux sous-sorts
  cachés (Bond **28603**, Détonation **28605**). Rangs 21200010-15. L'état
  **Éclipse est celui d'Ankama (563)**, déjà nommé et iconisé (`stateNadir`)
  côté client — aucun état à créer, `SpellStates.d2o` ne sait pas grandir.
  Spécification unique : `transfert/nocturnyx/sorts-de-nyx.py`, d'où découlent
  la base (`creer-sorts-en-base.py`) et le client (`patcher-sorts-client.py`).
  **Premier essai en jeu raté (Nykaro), deux bugs trouvés et corrigés ; à
  reprouver.** (a) une zone d'effet VIDE fait rendre `null` à
  `ZoneManager.BuildZone`, que `GetAffectedCells()` déréférence : tout le
  lancer explose en `NullReferenceException`, sans animation ni dégât, et
  sans rien à l'écran — **tout effet doit porter une zone, `P1` par défaut** ;
  (b) l'onglet « Altérés » lit `Modsters.d2o.modsterActiveSpells` du CLIENT,
  pas `monsters.Spells` du serveur : **les deux listes se changent ensemble**.
- **Un effet maison a été ajouté au moteur** : `Effect_OneAirTargetExecuteSpellIfState`
  (**2886**), `Managers/Fights/Effects/Cast/OneAirTargetExecuteSpellIfState.cs`.
  Il exécute un sous-sort **seulement si la cible porte un état**. Il a fallu
  l'écrire parce que les 13 gestionnaires `*ExecuteSpell*` posent
  `cast.Force = true`, et que `Fighter.CanCastSpell` rend OK immédiatement
  dans ce cas : un `statesCriterion` posé sur un sous-sort n'est **jamais
  lu**. Local seulement, jamais greffé sur la VM.
- **Effets visuels choisis le 18 septembre** : Croissant **905**, Traque
  **3206**, Éclipse **4600** (détonation 20506). Ils héritaient tous du
  `targetGfxId` de Macula (20919, une explosion de lave orange) — d'où « les
  trois font la même chose ». Ça se change dans
  `transfert/nocturnyx/effets-visuels.json` puis `patcher-sorts-client.py` ;
  c'est de la donnée CLIENT, aucun rechargement du World.
- **`creer-objet` sait faire les sorts de combat (18 septembre)** : onglet
  « Sort de combat » + section `sorts` dans les fiches ; base, client, icône
  128×128 dans le d2p et `targetGfxId`. Trois garde-fous : zone obligatoire sur
  chaque effet, pas de `cible_obligatoire` sur un sort de zone, id ≤ 32767.
  L'encodeur se contrôle sur Macula, et la fiche d'exemple reproduit les six
  rangs de Nyx **à l'octet près**. Plage d'ids **28650-28999** — elle doit
  rester dans 26000-28999, la plage que balaie `OneAirSpellCategorizer`.
  La section `alteres` pose en plus `ForgettableSpells.d2o`, qui manquait.
  Reste à la main : attacher le sort à un altéré (`monsters.Spells` **et**
  `modsterActiveSpells`, les deux ensemble).
- **Sort de test à retirer** : `29178` « Essai de la page », créé pour prouver
  la chaîne de bout en bout. Inoffensif (rien ne le référence), mais à
  supprimer proprement quand Nykaro le dira.
- **Nouvel outil** : `client/faire-planche-effets.py` monte une planche HTML
  des **1 916 effets d'impact du client, animés** (`pages/EFFETS-DE-SORT.html`
  + son dossier de 74 Mo, qui doit rester à côté d'elle).
- **Nouvel outil** : `serveur-alteria/oneair/client/d2p_ecrire.py` grave un
  conteneur d2p (il n'en existait aucun). Il se contrôle en reproduisant les
  archives d'Ankama à l'octet près. Piège trouvé : une propriété est écrite
  **valeur puis clé** sur le disque, le dictionnaire de `d2p.py` est inversé.
  Il a servi à poser les 3 icônes de Nyx (12300-12302) dans `spells0_3.d2p`.

**Reste à faire sur Nyx** : le prouver en jeu (`.alteregive 7714`, invoquer,
regarder l'Éclipse se poser puis la Traque rapprocher Nyx). Les animations de
coup, mort et attaque sont aujourd'hui dérivées du cycle de marche (Meshy ne
livre qu'une marche pour un rig quadrupède) : elles existent, rien ne gèle,
mais ce ne sont pas de vraies animations.

**Mis de côté à la demande de Nykaro**, à reprendre plus tard :
1. **Ancres de cavalier** (`carried_<dir>` + `MntSelle`) — indispensables pour
   une monture maison, ~une demi-journée.
2. **Pipeline vectoriel** (masques par partie → VTracer → DragonBones) — mesuré
   inutile pour un altéré ou un familier, justifié seulement pour une monture.

Un **familier** maison, lui, se fait dès maintenant sans rien ajouter.

## Fiches encore ouvertes (`suivi/BUGS.md`)

Conditions d'état de lancer non activées (ALT-039, « mode ombre » en place), instrument de mesure M5 à refonder (ALT-037), 35 effets sans lecteur (ALT-034), Tempotons (ALT-029), Féca/Roublard (ALT-022), équilibrage des monstres face aux Altérés (ALT-044, à confirmer par Nykaro). ALT-036 (Kroma en forme normale) est à clore : chantier terminé le 22 août. Le numéro ALT-052 sert deux fois (défis Misanthrope/Collant et autopilotage) : à renuméroter.

## Questions sans réponse connue

Illusions du Roublard (question posée à Gueks le 16 août) ; couleurs Kroma du Mobédex du site ; les points JP-02 à JP-05 du rapport de production du 16 août (passif Forgelance, ordre d'exécution, familiers, objets accusés à tort) ont-ils été repris en fiches ?

## Tri du dossier (14-15 septembre 2026)

- Fait : 42 Go de doublons supprimés ; doc d'août archivée dans `archives/` ; pages de session dans `pages/sessions/` ; kit du 17 août et `INDEX.md` dans `transfert/` ; images et sauvegarde VPS sorties de l'archive ; 7 agents de `.claude/agents` réécrits pour le 2.69 ; `suivi/BUGS.md` réordonné (17 ouvertes, 38 fermées, ex-ALT-052 doublon → ALT-056) ; export VM du 15 septembre (sources, client `D:\OneAir-Local`, dump dans `sauvegardes/vm/`) ; index du MCP reconstruit.
- Dernière étape : `outils/tri-etape-3.ps1` (bascule du registre réordonné, essais Kroma de `archive/scratch`, médias Bro'Fus, corpus personnel hors projet).
- Reste : compléter la colonne « statut » de `transfert/INDEX.md` au fil des livraisons.
