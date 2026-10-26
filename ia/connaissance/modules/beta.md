<!-- fiche generee par l'IA locale (osatopia-coder, reflexion low) le 2026-09-05 11:52 a partir du squelette de Servers/Giny.World/Managers/Beta (4 fichiers) ; relue par Claude avant usage -->

# Module : beta

## Rôle en une phrase
Gère le cycle de vie du bêta-test Alteria : liste d'accès, outils de test joueur (niveau, kamas, osatons, tempotons, packs, alternats, chromas), suivi des bugs et changement de classe.

## Fichiers clés
- `OneAirBetaManager.cs` — Cœur logique : CRUD whitelist, rapports de bug, normalisation de nom, schéma BDD.
- `OneAirBetaCommands.cs` — Commandes admin de gestion (whitelist, status, bugs).
- `OneAirBetaNpc.cs` — PNJ bêta + commandes joueur de test (niveau, kamas, osatons, alternats, chromas, etc.).
- `OneAirClassChange.cs` — Schéma et application différée du changement de classe.

## Points d'entrée
- **PNJ** : `OneAirBetaNpc.TryHandleNpcAction` (système d'action PNJ).
- **Commandes admin** : classe `OneAirBetaCommands`.
- **Commandes joueur** : classes `OneAirBetaNpc` et `OneAirClassChange`.
- **Boot** : `OneAirClassChange.EnsureSchema` via `[StartupInvoke]`.

## Tables et données touchées
- `beta_whitelist` (base `giny_auth`) : nom d'utilisateur, ajouté par, horodatage.
- Table des rapports de bug : à vérifier (pas d'attribut `[Table]` visible).
- Table de changement de classe en attente : à vérifier.

## Fichiers OneAir (couche Osatopia/Alteria) et leur rôle
Les quatre fichiers sont entièrement OneAir ; aucun fichier Giny upstream n'est réécrit. Tout est ajouté en surcouche dans le namespace `Giny.World.Managers.Beta`.

## Ce qu'il faut savoir pour débugger
- **Whitelist** : `Normalize` transforme le nom avant requête — un doublon peut masquer un refus d'accès.
- **Bugs** : `Report` renvoie un `out string error` ; si non vide, l'insert a échoué. Logger ce string systématiquement.
- **Changement de classe** : `ApplyIfPending` tourne à la connexion. Si le joueur garde l'ancienne classe, vérifier l'existence de la ligne pending et que `EnsureSchema` a bien créé la table.
- **Refus silencieux** : toutes les commandes joueur passent par `BetaOnly` qui contrôle la whitelist sans lever d'exception — un joueur non listé ne voit rien.
- **PNJ** : `TryHandleNpcAction` matche sur `npcId` + `npcMapId`. Si le menu ne s'ouvre pas, vérifier que `Ensure` a été appelé au boot.
- **Base** : la whitelist vit dans `giny_auth`, pas `giny_world`.

## Commandes de chat exposées

| Commande | Rôle | Rôle |
|---|---|---|
| `/betawhitelist` | Administrator | Gérer la liste d'accès |
| `/betastatus` | Administrator | État du bêta |
| `/betabugs` | Administrator | Listes des bugs en attente |
| `/betabug` | Player | Soumettre un bug (texte libre) |
| `/betabugdone` | Administrator | Marquer un bug traité |
| `/beta` | Player | Menu du PNJ bêta |
| `/betaready` | Player | Signaler disponibilité |
| `/betanuke` | Player | Réinitialiser le perso |
| `/betaalteres` | Player | Gérer tous les alternats |
| `/betaniveau` | Player | Changer le niveau |
| `/betakamas` | Player | Modifier les kamas |
| `/betaosatons` | Player | Modifier les osatons |
| `/betatempotons` | Player | Modifier les tempotons |
| `/betapack` | Player | Gérer un pack |
| `/betaaltere` | Player | Créer/gérer un alternat |
| `/betakroma` | Player | Gérer un chroma |
| `/betaclasse` | Player | Demander un changement de classe |
