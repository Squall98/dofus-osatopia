<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:52 a partir du squelette de Servers/Giny.World/Managers/Breeds,Servers/Giny.World/Managers/Spells (6 fichiers) ; relue par Claude avant usage -->

# Module : classes-et-sorts-de-classe

## Role en une phrase
Gère l'attribution, l'apprentissage et la représentation des sorts liés à la classe (breed) d'un personnage, y compris les passifs OneAir et la donnée de grade par personnage.

## Fichiers cles (5 a 12 max, chemin + ce qu'il fait en une ligne)

| Fichier | Rôle |
|---|---|
| `Managers/Breeds/BreedManager.cs` | Singleton ; construit l'apparence de classe, valide les couleurs, apprend les sorts de breed au personnage. |
| `Managers/Breeds/OneAirBreedPassives.cs` | Singleton ; applique les passifs de breed en début de combat via `ApplyAll(Fight)`. |
| `Managers/Breeds/OneAirBreedSpellData.cs` | Registre statique en mémoire (breed → initial + liste complète des sorts) alimenté au démarrage. |
| `Managers/Breeds/OneAirBreedSpells.cs` | Singleton ; gère l'apprentissage des sorts Osatopia et la migration pour les personnages existants. |
| `Managers/Spells/CharacterSpell.cs` | Modèle ProtoContract ; représente un sort appris (id + grade) pour un personnage. |
| `Managers/Spells/SpellManager.cs` | Singleton ; crée les `SpellCastHandler` à partir d'un `SpellCast` entrant. |

## Points d'entree (classes/methodes par lesquelles on arrive : handlers, managers, commandes)

- `BreedManager.LearnBreedSpells(Character)` — appelé lors de la création/d'entrée d'un personnage.
- `OneAirBreedPassives.ApplyAll(Fight)` — point d'injection des passifs en combat.
- `OneAirBreedSpells.LearnOsatopiaSpells(Character)` — apprentissage des sorts spécifiques Osatopia.
- `OneAirBreedSpells.Migrate(Character)` — migration rétroactive des sorts.
- `SpellManager.CreateSpellCastHandler(SpellCast)` — pipeline de lancement de sort.
- `CharacterSpell.GetSpellItem(Character)` / `Learned(Character)` / `GetGrade(Character)` — requêtes côté client.

## Tables et donnees touchees

- **breeds** (19 colonnes) — données statiques des classes (apparence, couleurs valides).
- **spells** — définition des sorts ; jointure avec `CharacterSpell` pour le grade.

## Fichiers OneAir (couche Osatopia/Alteria) et leur role

- `OneAirBreedPassives.cs` — liste des sorts passifs par breed et logique d'application en combat.
- `OneAirBreedSpellData.cs` — tableau de correspondance breed → sorts (initial + progression).
- `OneAirBreedSpells.cs` — orchestration de l'apprentissage et de la migration des sorts Osatopia.

## Ce qu'il faut savoir pour deboguer ici

- **ALT-021 / ALT-022** sont liés à ce module ; consulter `alterya-doc/suivi/BUGS.md` pour le contexte exact.
- Le registre `OneAirBreedSpellData` est statique et se remplit au `StartupInvoke` (SixthPath) : si un sort manque en jeu, vérifier que le serveur a bien passé cette étape de boot.
- `VerifiyColors` (note : faute d'orthographe dans le nom) peut rejeter des combinaisons ; logger ici si un personnage affiche des couleurs incorrectes.
- `CharacterSpell` est un `ProtoContract` : tout changement de champ ou de numéro `ProtoMember` casse la sérialisation client/serveur.
- La migration (`OneAirBreedSpells.Migrate`) est idempotente en théorie ; vérifier en base qu'elle n'insère pas de doublons dans les données de grade.
- `ApplyAll(Fight)` est statique et sans guard visible : un `NullReferenceException` ici fait crash le combat entier.

## Commandes de chat exposees

Aucun attribut `[ChatCommand]` visible dans le squelette fourni. **À vérifier** si des commandes existent dans des handlers hors de ce sous-ensemble.
