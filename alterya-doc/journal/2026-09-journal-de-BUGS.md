# Journal collé en fin de BUGS.md (déplacé le 15 septembre 2026)

## Correctif (13 août 2026) — en deux temps, et le second compte autant

**1. Le cast dur devient `as`.** `GetDialog<T>` rendait `(T)Dialog` : demander un type qui n'est
pas celui ouvert levait. Il rend désormais `Dialog as T`, et la protection de l'appelant s'exécute
enfin. Aucun risque nouveau : `(T)Dialog` rendait déjà `null` quand aucun dialogue n'était ouvert,
donc tous les appelants devaient déjà tolérer le null. On remplace une exception par le null que
le code attendait — vérifié sur les 31 appelants.

**2. Mais « ça ne plante plus » ne suffisait pas.** Après ce seul correctif, le serveur répondait
proprement… en REFUSANT. Le joueur ne pouvait toujours pas fixer son point de réapparition : on
avait troqué un plantage contre une fonctionnalité morte, ce qui n'est pas une guérison.

La cause tenait au type demandé. Le sélecteur du havre-sac déclare
`TeleporterType => TELEPORTER_ZAAP` — **exactement comme le zaap ordinaire**. L'intention du
garde-fou (« on ne fixe son point de réapparition que depuis un zaap ») était donc déjà
satisfaite : c'est le test de CLASSE qui était trop étroit, pas la règle. En demandant la classe
parente `TeleporterDialog`, la vérification de type distingue enfin ce qu'elle a toujours voulu
distinguer — un zaap d'un autre téléporteur, et non un zaap d'un autre zaap.

**Preuve en jeu (robot, phase `havresac`)** :

| | Réponse du serveur | Exceptions |
|---|---|---|
| avant | *rien* | 1 `InvalidCastException` |
| après le 1ᵉʳ correctif | refus (message 243) | 0 |
| après le 2ᵈ | **« point de réapparition enregistré »** | 0 |

> **La leçon.** Un correctif de plantage n'est fini que quand la fonctionnalité MARCHE. « Plus
> d'exception » est un progrès qu'on peut confondre avec une réussite — et le contrôle serait
> passé au vert au bout du premier temps si je m'étais contenté de « le serveur répond ».

Le piège était déjà signalé par la documentation amont, sur un autre chemin :
*« `HandleTeleportAction` doit utiliser `parameter as MapElement` et pas
`(MapElement)parameter` »*. Le même défaut, au même endroit du raisonnement.

---

## Livraison terminée — 7 septembre 2026
Validation en jeu Nykaro : « tout est good ». Complète effectuée : image bc9b8905a0942a5bbbde53be91d9585a9ded59f3d25aedd1618bc692dee13fc6 chargée, World ONLINE + IPC, zéro exception au boot. Client signé 8aa7f470eb73 servi ; quatre empreintes vérifiées et audits 3860 Dénouement / 3881 Ensecret conformes. Sauvegarde /opt/oneair/server/backups/manual-20260907-075107.sql.gz (12M), action937. Annonces1546411777812602940 (préavis2min respecté) et1546413303742468127 (retour). BUG AUTOPILOTAGE PANDALA1545793841230250004 : réponse1546413321731973140 avec <@488768877812252702>, tags Corrigé/Nykaro, archivé (outils confirmés).
Guilde expérimentale et variante Forgerons non livrées, conservées dans sauvegarde-local. Ticket Ben1545894011070451812 toujours hors périmètre. Aucun commit/push. Local/prod : contenu fusionné livré ; compression SWF différente mais corps décompressé identique validé par empreinte. Réglages locaux préservés, bases non comparées/copiées. Pas de preuve visuelle supplémentaire en production revendiquée.

### 2026-09-07 — Autopilotage Wabbit : index D2O périmé identifié et corrigé localement
Nykaro signale Aucun itinéraire trouvé immédiatement, local, zaap99615238 [25,-4] -> Terrier [28,-12], extérieur prioritaire99617026. Les460fiches SubAreas ont bien mountAutoTripAllowed=true et le graphe30730arêtes n’a aucun critère restant. MAIS AStar.initForbiddenSubareaList utilise GameDataQuery.queryEquals(SubArea,"mountAutoTripAllowed",false), donc la table de recherche du D2O : encore23IDs interdits, dont25,161–164,537–538. L’ancien patch ne changeait que les booléens des fiches, pas cet index. Ce défaut subsiste en prod après la complète précédente ; ne pas considérer la validation précédente comme une preuve de tous les itinéraires.
Correctif source : client/patch-d2o.py, helper _sync_subarea_autotrip_index et appel même si les fiches étaient déjà ouvertes. Les groupes false(vide)/true(460IDs) sont reconstruits à taille constante ; tous les autres index/objets/octets hors bloc sont préservés. Aucune modification de SWF/serveur/base. Installé dans D:/OneAir-Local/data/common/SubAreas.d2o ; SHA a87ddff03e8525ef57c3c357f8009d66ca6ecea35a84f52f2292fecbae5d32e7.
Preuves automatiques dans transfert/autopilotage-suite-20260907/verifier-index.py : ancien indexfalse23->0, true437->460 ; autres fiches et index intacts, idempotence, correction depuis vanilla également ; recherche avec restriction de sous-zones du client : impossible avant,49étapes après jusqu’à99617026. Audit serveur ne signale aucun passage manquant sur ce trajet. Vérification EN JEU À FAIRE par Nykaro ; client à relancer pour recharger D2O/index. Aucun déploiement prod autorisé/réalisé pour ce nouveau correctif.
Audit global indicatif :29338/30730arêtes honorées,1360portes signalées,23bords,9arêtes avec carte absente. L’auditeur a des limites (portes à choix/actions spéciales) ; ce n’est pas1392bugs prouvés. Ne pas annoncer que tous les trajets sont validés ; seules les restrictions des23sous-zones sont corrigées. Sauvegarde du fichier exact avant patch et exports AStar conservés dans le lot.


## 7 septembre 2026 — complément autopilotage Wabbit livré

Nykaro a validé le trajet local puis demandé la complète. Index client corrigé pour les 23 sous-zones encore interdites : manifeste signé **32c16600c7ba**, SubAreas SHA256 a87ddff03e8525ef57c3c357f8009d66ca6ecea35a84f52f2292fecbae5d32e7. Publication et empreinte servie vérifiées après redémarrage. Greffe permanente client/patch-d2o.py appliquée. Pas de compilation serveur dans ce lot.

Sauvegarde action 938 : /opt/oneair/server/backups/manual-20260907-083658.sql.gz (12M), puis redémarrage autorisé après préavis. World ONLINE + IPC, zéro exception au boot ; Dramak et portes Pandala chargés. Attention concurrence : image World avant bc9b8905, image finale observée 3e3de97242b770bf36b0d2b1470d811832f82388208d981d7a6fbe01ea1a9449, démarrée 07:38:55 UTC. Une autre opération a changé le conteneur pendant la livraison ; ce lot client ne l'a pas compilé. Aucun retour arrière sur cette image.

Annonce préavis 1546422977200136192 ; réouverture 1546425186998558800. Ticket lié Pandala 1545793841230250004 : auteur mentionné 488768877812252702, complément 1546425257483706461, tags Corrigé/Nykaro conservés, post refermé. Aucun autre ticket clôturé.

Pour tester : fermer complètement le jeu, relancer le launcher ; zaap Wabbit [25,-4] vers [28,-12]. Preuve en jeu locale fournie par Nykaro ; contrôles techniques production seulement. Tous les trajets mondiaux ne sont pas garantis. Lot et retours arrière : transfert/autopilotage-suite-20260907/livraison. La mention antérieure « pas déployé » est désormais historique.

### Complément local — post Discord 1545819561897758751 — 7 septembre 2026

Concerne ALT-052 « Challenges de donjon », pas l'autre fiche ALT-052 d'autopilotage. Suite au rapport Claude : Collant reste non suivi au départ solo, corrigé par OneAirDungeonGlued (sans héritage de l'attribut Challenge). Succès Première vague confirmés dans les d2o du client de test : cat.104, 2313/Mob et 2321/Tournesol ; critères de victoire en donjon câblés en mémoire pour leurs deux objectifs BI=1. Aucun masquage Duo/Versatile conservé. Logs de suivi/résultat des défis ajoutés. 16 tests isolés réussis, compilation et dernier boot local ONLINE sans exception ; preuve en jeu encore attendue. Lot transfert/succes-ensable-champs prêt et testé sur copie, non déployé en production. Checklist pages/TEST-SUCCES-ENSABLE-CHAMPS.html ; détails et incident de double inscription résolu dans REPRENDRE.md.

## Livraison production du complément — 7 septembre 2026

Autorisation Nykaro : « fais la complet mais dans le post au lieux de cloturer met a re tester ». Contrôle VM puis application/compilation réussis par deployer.sh ; aucun commit/push. Annonce préalable 1546439014121476130 à 08:36:31 UTC, délai d'une minute respecté. Un joueur connecté avant coupure. Save_now #945 traité, sauvegarde /opt/oneair/server/backups/manual-20260907-093746.sql.gz (12 Mo).

World recréé, démarré à 08:38:04.79302688 UTC ; attente du lot terminée ONLINE. Image active = image disponible sha256:2ae409c0f8caf9d487b5c30ca54814f3804e83a86f69960b826e16c94c625ce0. Marqueurs World Server started + IPCServerStatusUpdateMessage, aucune exception du boot courant. Critères Première vague chargés : 2313/6927 EM>928,0,d ; 2321/6943 EM>799,0,d.

Annonce de retour : 1546440029335724152. Réponse du post : 1546440047182610432, vraie mention <@488768877812252702>, explication Collant solo et Première vague, demande de retest. État relu : post 1545819561897758751 OUVERT, tags 🧪 À tester et 🟥 Nykaro préservés. Aucune clôture, conformément à Nykaro. Preuve visuelle production encore attendue : ne pas marquer prouvé en jeu. Les contrôles automatiques et la compilation ne remplacent pas ce retest.

## 7 septembre 2026 — Sphincter Cell : correctif local prêt à prouver

Nykaro a confirmé en jeu les 50%. Logs locaux : Hixola/perso 67 sur carte 102760963 à 08:57 UTC ; groupe contient Sphincter 943. Correction ciblée : module neuf OneAirSphincterResistances + une ligne MonsterFighter.CreateStats, seules les cinq résistances du monstre 943 utilisent une caractéristique sans plafond joueur ; elles reprennent le grade, sans 200 codé en dur. Joueurs, Altérés et autres monstres inchangés. Aucune nouvelle invulnérabilité.

Base locale lue : HEX(Grades) monstre 943, cinq grades, champs résistances 7–11 à 200. Client D:/OneAir-Local concordant. 32 tests passés sur bibliothèque compilée : base, faiblesses, cumul, expiration, clone, préservation autres acteurs et calcul réel des dégâts (100 brut → 0/100/300 pour 200/0/-200%). Premier essai du harnais manquait de configuration des PA, corrigé par configuration vide isolée sans lire les secrets ; aucun défaut serveur supplémentaire trouvé.

Compilation docker compose build auth réussie ; World local recréé et scripts/retest.sh terminé ONLINE. Lot transfert/sphincter-cell préparé, contrôle local et syntaxe Bash validés, pas encore appliqué/compilé sur VM. Aucun message Discord, aucune clôture. Reste : preuve visuelle Nykaro avec NOUVEAU combat .gotomap 102760963 (200% et aucun dégât avant tortue, 0% dans élément affaibli et dégâts après, retour 200% après expiration). IA des tortues et PV Raphaela non modifiés, encore à observer ; ne pas annoncer une preuve de ces mécaniques. Fiche détaillée dans transfert/sphincter-cell/LISEZ-MOI.md.

## 7 septembre 2026 — Sphincter Cell livré en production, à tester

Nykaro a indiqué que le test local semblait bon puis demandé « pousse tout en prod et met en eta a tester ». Lot transfert/sphincter-cell : --controle et --appliquer réussis, compilation VM réussie, puis --recharger après annonce 1546458181604081695 et respect de la minute annoncée. Save_now #958 traité ; sauvegarde /opt/oneair/server/backups/manual-20260907-105501.sql.gz (12 Mo).

World démarré à 2026-09-07T09:55:20.460641518Z ; script terminé ONLINE, aucune exception au démarrage. --etat confirme image active = disponible sha256:c2048d68ddca12ea89cdb68e96be1f98f2bb7f8b42c982885d89495f164c84b4, status running, World Server started et IPCServerStatusUpdateMessage.

Annonce de retour 1546459442156146728 ; réponse ticket 1546459461193965588 avec vraie mention <@488768877812252702>. Post 1545900544248254524 relu OUVERT, tags 🧪 À tester et 🟥 Nykaro. Pas de clôture conformément à Nykaro.

Correctif livré : préservation des résistances du grade du seul monstre 943, auparavant écrêtées à 50. Les 32 tests locaux ont réussi ; validation locale rapportée par Nykaro, sans détail des étapes. Reste la recette en production sur nouveau combat (.gotomap 102760963) : 200 % avant faiblesse, 0 % dans l’élément après Kawabunga avec dégâts possibles, retour à 200 % à expiration. Ne pas présenter l’IA des tortues ou les PV Raphaela comme corrigés ni comme prouvés en production. Les mentions précédentes « non déployé » sont historiques. Retour arrière disponible via le même lot.

## 7 septembre 2026 — potions de classe : correctif local testé, lot prêt

Nykaro a autorisé explicitement le raccordement à l'écran de sélection (« oui »). Correctif actif : OneAirClassChangePotions + trois ancres WorldClient.SendCharactersList / CharacterHandler sélection ordinaire / OneAirClassChange.HasPending. 28361 usage unique niveau <=20 ; 16147 usage unique ; 27122 illimité. Consommation après changement validé seulement ; valider sa classe actuelle annule et laisse entrer sans changement. Demande en mémoire 24 h ; reboot conserve la potion. Couleurs indexées vérifiées dans le vrai client décompilé puis corrigées et testées ; aucun fichier du client modifié.

109 contrôles réseau du parcours principal, 76 contrôles de suite sur image finale (annulation native, refus, dernier exemplaire, conflit bêta), 22 isolés. Témoin joueur local dédié 70 Potionxfxccvy, aucun personnage réel touché. Image locale active 63811a25cb95822509c0c7a0655cab0a4212c3dabd4b58c19701d39051b86c84 ; boot 2026-09-07T11:14:19.729419492Z ONLINE, zéro exception. Save_now #703 traité : classe 8, 28361 x2, 16147 absent, 27122 x1, zéro unhandled_log du témoin.

Lot transfert/potions-classe prêt, syntaxe et contrôle local validés, application/idempotence/retour exact testés sur copie préservant des changements indépendants. Aucun appel VM, aucun message Discord, aucune production. Détails et rapports dans LISEZ-MOI.md du lot. Checklist visuelle pages/TEST-POTIONS-CLASSE.html. Reste : rendu visuel à confirmer dans D:/OneAir-Local ; ne pas prétendre l'avoir vu. Pour tester : .item 16147 1, utiliser hors combat, déconnexion/reconnexion puis sélection et choix de classe. Les anciennes mentions prototype désactivé/bloqué sont historiques et remplacées par cet état.

## 7 septembre 2026 — potions : greffe production compilée, activation en attente
Demande Nykaro « pousse sa en prod ». Lot --controle puis --appliquer réussis sur VM. Image disponible sha256:eeb487f87fc9f5d6e6b7c3d921bcdce31d616f357166b42e4b33d2e697d51311. World encore sur c2048d68ddca12ea89cdb68e96be1f98f2bb7f8b42c982885d89495f164c84b4, boot 09:55:20 UTC ; zéro joueur au contrôle. Annonce 1546481598839652453, délai d'une minute respecté. --recharger REFUSÉ avant exécution par contrôle automatique : ordre explicite de recharge requis selon règles projet. Aucune sauvegarde/recharge effectuée pour ce lot. Report annoncé par message 1546481954973556766. Reste : obtenir « recharge », refaire état, annoncer/délai, --recharger (sauvegarde intégrée), confirmer image/ONLINE/IPC/exceptions et annoncer retour. Aucun ticket Discord associé aux potions. Ne pas annoncer le correctif actif.

## 7 septembre 2026 — statistiques Altérés appliquées et compilées sur VM
Demande Nykaro « pousse sa sur la vm ». Lot transfert/stats-alteres-int : --controle et --appliquer réussis ; greffe unique FighterStats.AddStatsPercentSummoner short→int, sauvegarde source automatique, build auth/World réussi. Image préparée sha256:f35b2acb63b13065068a8cd9d8153bb1115a40fba76535d51cadc1122c9f86d2, comprenant les sources des potions déjà greffées. World encore actif sur c2048d68ddca12ea89cdb68e96be1f98f2bb7f8b42c982885d89495f164c84b4 : aucun rechargement ni annonce ni SQL. Test du lot sur copie : contrôle, double application, double retour, conservation modification tierce OK. Preuve de dégâts en jeu toujours non acquise ; ne pas annoncer corrigé en jeu. Reste ordre explicite de recharge, annonce/délai/sauvegarde puis activation et recette des statistiques/potions. Cette section remplace l’état « correctif stats absent de la VM » de l’audit précédent.



## 7 septembre 2026 — ALT-054 « sortie à l'entrée » livrée en production
Demande Nykaro « fais la complète ». Lot `transfert/sortie-a-l-entree-20260907` : `--controle` (3 ancres uniques) puis `--appliquer` réussis, image `18bfc6c5c8cd` construite à 18:37:43 +0100. Contrôle préalable : 0 joueur connecté ; greffes tierces potions (12:24) et stats Altérés (13:31) déjà **actives** — DLL en cours compilée à 17:34 UTC, donc postérieure aux deux ; le rechargement n'a activé que le présent correctif. Annonce de préavis 1546575575164915722, délai de 3 minutes respecté. Sauvegarde `/opt/oneair/server/backups/manual-20260907-184254.sql.gz` (12M) puis `--recharger` : World prêt en ~100 s, `EntranceDeclineReply` présent dans le binaire chargé, ONLINE, handshake IPC établi des deux côtés, **0 exception** au boot. Seed rejoué : 289 répliques, 22 `kept` vanilla. Preuve en base de production : 94 répliques mortes conservées, **0 avec texte de sortie** (24 avant). Annonce de retour 1546577390057160858. Ticket 1545197121131511869 : réponse 1546577432180695050 avec `<@488768877812252702>`, tags ✅ Corrigé + 🟥 Nykaro conservés, post archivé. Aucun commit ni push.
Hors périmètre, laissés ouverts : ticket 1543320904061288468 (jets théoriques au Ctrl, non diagnostiqué) et ticket 1543178810273308742 (ressource de pêche, mauvaise zone, en attente d'information du testeur). Reste à ouvrir : case d'arrivée aléatoire des téléportations de donjon (98 entrées, 81 sorties).
