<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:39 a partir du squelette de Servers/Giny.World/Managers/Fights (305 fichiers) ; relue par Claude avant usage -->

# Module : combat-moteur

## Role en une phrase
Gère le cycle de vie complet d'un combat (création, timeline des tours, fin, résultats et butin) en mémoire, sans persistance en base.

## Fichiers cles

| Chemin (sous `Managers/Fights/`) | Rôle |
|---|---|
| `FightManager.cs` | Singleton global : crée, détruit, retrouve les fights ; point d'entrée principal |
| `Fight.cs` | Objet combat : phase, équipes, timeline, séquences, événements |
| `FightTimeline.cs` | Ordre des tours, advancement, gestion des PA/PM, fin de tour |
| `Fighter.cs` | Classe de base d'un combattant (stats, buffs, vie, PA/PM) |
| `CharacterFighter.cs` | Fighter spécifique joueur (lien vers le compte, kamas volés, etc.) |
| `FightTeam.cs` | Équipe : liste des fighters, score, challenges, butin cumulé |
| `SequenceManager.cs` | Synchronisation des séquences client/serveur (placement, tours) |
| `Synchronizer.cs` | File de séquences attendues, résolution des conflits d'ordre |
| `Results/FightResult.cs` | Fabrique les résultats finaux (XP, butin, kamas) |
| `Results/Loot.cs` | Conteneur du butin brut d'un combat |
| `Results/FightPlayerResult.cs` | Données par joueur (XP, niveau, kamas) |
| `OneAirFightEnd.cs` | Hook Alteria à la fin du combat (récompenses spécifiques, events) |

## Points d'entree

- **`FightManager`** : `CreateFight`, `DestroyFight`, `FindFight` — appelé par les handlers de carte, les portails, les duels.
- **`Fight`** : `Start()`, `End()`, `GetActiveFighter()` — pilote la timeline.
- **`FightTimeline`** : `Advance()`, `OnTurnEnd()`, `OnFighterDied()` — le cœur du tour.
- **`SequenceManager`** : envoie les séquences de placement et de tour au client.
- **`OneAirFightEnd`** : intercepte la fin pour appliquer les logiques Alteria (XP bonus, drops custom).

## Tables et donnees touchees

Aucune table dédiée. Les combats vivent entièrement en mémoire. Seules les tables `challenges` (défis) et les tables de persistance du joueur (XP, kamas, inventaire) sont écrites **à la fin** du combat via `FightResult`.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

| Fichier | Rôle |
|---|---|
| `OneAirFightEnd.cs` | Logique de fin de combat spécifique Alteria : récompenses, events, notifications |
| `OneAirDramak.cs` | Gestion du Dramak (monstre spécifique Alteria) dans le contexte combat |
| `AI/OneAirNpcAi.cs` | Profils d'IA personnalisés pour les monstres Alteria (voir fiche AI) |

## Ce qu'il faut savoir pour deboguer ici

- **En mémoire uniquement** : un crash serveur perd l'état du combat ; aucun log en base du timeline. Logger dans `FightTimeline.Advance()` et `Fight.End()` pour tracer les tours.
- **Séquences** : les bugs de tour (ALT-002, ALT-027) passent souvent par `SequenceManager` — vérifier que les séquences sont bien consommées dans l'ordre et que le `Synchronizer` ne bloque pas.
- **Résultats** : si le butin ou l'XP est incorrect, isoler entre `FightResult` (calcul) et `OneAirFightEnd` (override Alteria). DOF-013 est lié ici.
- **Fighter vs CharacterFighter** : certains effets (vol de kamas, XP) ne s'appliquent que sur `CharacterFighter` ; un `MonsterFighter` ou `SummonedFighter` ne les reçoit pas.
- **ALT-044** : concerne la phase de placement — vérifier `SequenceManager` et `FightTeam` à ce stade.
- **Zones** : la validation de zone (`Zones/ZoneManager.cs`) peut rejeter un placement illégitime sans message client clair.

## Commandes de chat exposees

Aucune commande `[ChatCommand]` visible dans ce squelette.
