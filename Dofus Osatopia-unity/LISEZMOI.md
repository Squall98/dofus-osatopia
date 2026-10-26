# Altérya sous Unity — travaux préparatoires

Ce dossier est **séparé du dépôt `alterya`**, volontairement : rien de ce qui est
ici ne risque de partir dans une branche du serveur par accident.

## Ce qui a été établi

Le projet : remplacer le client Flash par un client Unity en 2.5D isométrique,
**sans toucher au serveur**.

La question qui pouvait tout arrêter était : *le serveur accepte-t-il un client
qui n'est pas le sien ?* Elle est réglée — voir `test-protocole/`.

## `test-protocole/` — la preuve

Un programme console qui se connecte au serveur d'authentification et tente une
identification avec de **faux identifiants volontairement**.

```
dotnet run --project test-protocole
```

Le serveur doit tourner (`giny-auth`, port 15555). Sortie attendue :

```
1) ce que le serveur envoie spontanément
  ← reçu    id 6212   ProtocolRequired                   15 octets
  ← reçu    id 6164   RawDataMessage                     2650 octets

2) identification (identifiants volontairement faux)
  → envoyé  IdentificationMessage (id 4805, 85 octets)

3) réponse du serveur
  ← reçu    id 4905   IdentificationFailedMessage        1 octets
            raison : WRONG_CREDENTIALS
```

### Pourquoi `WRONG_CREDENTIALS` est une bonne nouvelle

Le serveur refuse sur **le mot de passe**, pas sur la nature du client. Il n'a
remarqué ni la version, ni l'absence de signature, ni le fait que ce n'était pas
son client Flash. Tout le reste est donc passé : cadrage des trames, version,
format des identifiants.

Un refus pour `BAD_VERSION`, ou une déconnexion sans un mot, aurait signifié
l'inverse.

### Ce que le test prouve aussi

- **`Giny.Protocol` compile et tourne hors du serveur**, sans une seule
  modification, sur .NET 9. C'est exactement ce que ferait un client Unity.
- **Pas de RSA à reproduire.** Le commentaire de `AuthClient.cs` le dit :
  « AuthPatch construit et envoie l'IdentificationMessage, avec des credentials
  en clair ». Le format est : chaîne UTF du compte, chaîne UTF du mot de passe,
  puis 32 octets de clé AES.
- **Le garde-fou de version est désactivé par défaut**
  (`ONEAIR_REQUIRE_CLIENT_VERSION:-0` dans le compose). Même activé, il lit une
  version collée au mot de passe — qu'un client maison fournit sans difficulté.

## Le format de trame, reconstitué

Établi en lisant `Giny.Core/Network/Messages/OneAirFrameDecoder.cs`, puis
vérifié en dialoguant réellement avec le serveur.

```
serveur → client   en-tête (2 octets, gros-boutiste) + taille + corps
client  → serveur  en-tête (2 octets) + n° d'instance (4) + taille + corps

en-tête   = (identifiant du message << 2) | nombre d'octets de la taille
taille    = sur 0, 1, 2 ou 3 octets selon ces deux bits de poids faible
```

## Sur une autre machine

Le projet pointe vers les sources du serveur. Si le chemin diffère :

```
dotnet run --project test-protocole -p:GinySources="C:\chemin\vers\alterya\server\giny\Sources"
```

Et si le serveur n'est pas en local, changer `Hote` en tête de `Program.cs`.

## Ce qui reste à tester

Deux étapes, qui demandent un **compte de test avec un personnage déjà créé** :

1. **Aller jusqu'à la liste des personnages** — connexion réelle, sélection du
   monde, ticket, poignée de main sur le port 15556 (`giny-world`).
2. **Recevoir une carte** — données de carte et acteurs. Une fois celles-ci
   lues correctement, la couche réseau est acquise de bout en bout.

Après ça, il ne reste plus que du travail d'affichage.
