<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:23 a partir du squelette de Servers/Giny.World/Managers/Dungeons (10 fichiers) ; relue par Claude avant usage -->

# Module : donjons

## Role en une phrase
Gestion des donjons Alteria : complétion, reprise de progression, clés (keyring), téléportation, gardiens et corrections de données de sortie.

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)

| Fichier | Rôle |
|---|---|
| `Managers/Dungeons/OneAirDungeons.cs` | Orchestrateur : spawn des NPC d'entrée, résolution du gardien, envoi du payload panneau, TP dans le donjon. |
| `Managers/Dungeons/OneAirDungeonResume.cs` | Sauvegarde/effacement de la salle courante, NPC d'entrée, répliques supplémentaires de dialogue. |
| `Managers/Dungeons/OneAirKeyring.cs` | Système de clés : possession, recharge, filtrage de répliques NPC, tooltip, usabilité. |
| `Managers/Dungeons/OneAirDungeonFixes.cs` | Corrections au démarrage (troisième passe) : carte post-boss, appartenance d'une carte au donjon. |
| `Managers/Dungeons/OneAirDungeonCompletion.cs` | Détection de complétion à l'entrée sur une carte du donjon. |
| `Managers/Dungeons/OneAirDungeonRespawn.cs` | Résurrection sur la carte d'entrée du donjon au lieu du hub par défaut. |
| `Managers/Dungeons/OneAirDungeonExitData.cs` | Données statiques des sorties de donjon (entrées). |
| `Managers/Dungeons/OneAirDungeonResumeData.cs` | Données statiques des entrées de reprise (map → NPC → répliques). |
| `Managers/Dungeons/OneAirDungeonKeys.cs` | Récupère le nombre de clés associées à un `dungeonId`. |

## Points d'entree (classes/methodes par lesquelles on arrive : handlers, managers, commandes)

- `OneAirDungeonFixes.Initialize()` — appelé via `[StartupInvoke]` en `ThirdPass` au boot.
- `OneAirDungeonCompletion.OnEnterMap` — hooké sur l'événement d'entrée de carte.
- `OneAirDungeonResume.OnEnterMap` — idem, pour la reprise.
- `OneAirKeyring.OnCharacterConnected` — hooké à la connexion du personnage.
- `OneAirKeyring.TryHandleReply` / `FilterReplies` — interceptent le dialogue NPC.
- `OneAirDungeons.TryHandleNpcAction` — interception des actions NPC (panneau, TP).
- `OneAirDungeonRespawn.TryRespawnAtDungeonEntrance` — appelé par le système de mort.

## Tables et donnees touchees

A vérifier — aucune annotation `[Table(...)]` visible dans le squelette. `OneAirDungeonResume.EnsureSchema()` et `OneAirKeyring.EnsureSchema()` suggèrent la création de tables (probablement `oneair_dungeon_resume` et `oneair_keyring`), mais les noms exacts ne sont pas confirmés ici.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

L'ensemble des dix fichiers appartient à la couche OneAir (préfixe `OneAir*`). Ils ne modifient pas le cœur Giny vanilla : ils s'insèrent via les hooks existants (`OnEnterMap`, `StartupInvoke`, interception NPC) pour superposer la logique Alteria des donjons (keyring, reprise, gardiens, complétion, respawn).

## Ce qu'il faut savoir pour deboguer ici

- **Keyring rechargement** : `IsRecharging` retourne un `TimeSpan restant` ; vérifier en base la colonne de timestamp de recharge pour un `characterId` donné.
- **Reprise de salle** : `GetSavedRoom` + `SaveProgress` opèrent par `(characterId, dungeonId)` ; un bogue de reprise vient souvent d'un `ClearProgress` déclenché trop tôt (complétion mal détectée).
- **Gardiens** : `ResolveGuardianTemplateId` résout par nom de donjon — un nom mal orthographié dans la donnée renvoie un template invalide.
- **Répliques NPC** : `FilterReplies` et `TryHandleReply` du keyring peuvent masquer des réponses vanilla ; tester avec `FixVanillaReplies` (Resume) pour confirmer.
- **Post-boss** : `GetPostBossMapId` est la source unique de la carte après le boss ; si le TP échoue, c'est ici qu'il faut regarder.
- **Ordre de boot** : les fixes tournent en `ThirdPass` ; si les données de sortie (`OneAirDungeonExits.Ensure`) ne sont pas prêtes, les corrections échouent silencieusement.

## Commandes de chat exposees

Aucune annotation `[ChatCommand]` n'est visible dans le squelette fourni.
