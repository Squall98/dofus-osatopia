<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:56 a partir du squelette de Giny.IO/D2O,Giny.IO/D2P,Giny.IO/DLM,Giny.IO/ELE (37 fichiers) ; relue par Claude avant usage -->

# Module : lecture-des-donnees-client-d2o

## Rôle en une phrase

Couche IO qui lit, écrit et navigue dans les fichiers binaires du client Dofus (D2O, D2P, DLM, ELE) pour fournir au serveur les données de jeu (classes, éléments graphiques, cartes, paquets).

## Fichiers clés

| Fichier | Rôle |
|---------|------|
| `Giny.IO/D2O/D2OManager.cs` | Point d'entrée statique : initialisation du chemin, lecture d'objets par nom de fichier, vérification d'existence. |
| `Giny.IO/D2O/D2OReader.cs` | Lecture générique d'un fichier D2O : retourne des dictionnaires id→objet, gère les définitions de classes. |
| `Giny.IO/D2O/D2OWriter.cs` | Écriture/suppression d'objets dans un D2O, avec backup et gestion de l'index. |
| `Giny.IO/D2O/D2OFieldDefinition.cs` | Résolution de champs (lecture/écriture via réflexion) sur les 299 classes générées. |
| `Giny.IO/D2P/D2PFile.cs` | Conteneur package (type ZIP) : ajout, lecture, extraction, sauvegarde d'entrées. |
| `Giny.IO/D2P/D2PEntry.cs` | Entrée individuelle dans un D2P : définition, état, modification. |
| `Giny.IO/DLM/DlmMap.cs` | Parsing d'une carte DLM (buffer compressé) : couches, cellules, éléments. |
| `Giny.IO/DLM/DlmCell.cs` | Cellule de grille : serialisable selon la version de carte. |
| `Giny.IO/ELE/Elements.cs` | Lecture d'un fichier ELE : dictionnaire id→élément graphique. |
| `Giny.IO/ELE/EleReader.cs` | Facade statique pour charger un ELE depuis un chemin. |
| `Giny.IO/ELE/Repertory/EntityGraphicalElementData.cs` | Élément graphique de type entité (monstre, PNJ) avec ses sous-types (animé, fusionné, particules, bounding box). |

## Points d'entrée

- **`D2OManager.Initialize(path)`** — appelé au démarrage du serveur, configure le répertoire racine.
- **`D2OManager.GetObjects(filename)`** — consommé par les managers de données (sorts, items, monstres, etc.).
- **`D2PFile`** — instancié directement par les modules qui gèrent les assets (maps, textures).
- **`DlmMap(compressedBuffer)`** — instancié par le gestionnaire de cartes à la demande.
- **`EleReader.ReadElements(filePath)`** — appelé par le système d'affichage des entités.

## Tables et données touchées

Aucune table SQL directe. Ce module lit des **fichiers binaires locaux** (`.d2o`, `.d2p`, `.dlm`, `.ele`) du client. Les données lues alimentent ensuite les tables via les managers supérieurs (à vérifier côté Giny.World).

## Fichiers OneAir (couche Osatopia/Alteria) et leur rôle

Aucun fichier OneAir n'apparaît dans ce squelette. Ce module est 100 % Giny core. Les éventuels overrides Alteria (patch de données D2O, surcharge de maps) sont à vérifier dans la branche `Alteria` du dépôt.

## Ce qu'il faut savoir pour déboguer ici

- **Version de carte (DLM) :** `CellData` et `DlmCell` sérialisent différemment selon le paramètre `mapVersion` (sbyte). Une incohérence entre la version du client 2.69 et le code produit des cellules illisibles.
- **299 classes D2O générées :** si un champ manque dans une classe, `D2OFieldDefinition.SetValue` échouera silencieusement. Vérifier que l'attribut `[D2OField]` correspond au nom exact dans le binaire.
- **`D2OReader.FindFreeId()`** : utile pour le débogage, permet de trouver l'index libre suivant sans lire tout le fichier.
- **Compression DLM :** le constructeur `DlmMap(byte[] compressedBuffer)` décompresse en interne. Si la carte est tronquée, l'exception surviendra au milieu du parsing des couches.
- **D2P links :** un `D2PFile` peut référencer d'autres fichiers via `AddLink`. Si le fichier lié est absent, `ReadFile` retourne null sans erreur explicite.

## Commandes de chat exposées

Aucune commande `[ChatCommand]` n'est visible dans ce squelette. Ce module est purement infrastructure IO.
