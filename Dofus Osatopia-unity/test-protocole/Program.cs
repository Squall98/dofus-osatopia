// Client de test du protocole Altérya — sans Unity, sans un pixel dessiné.
//
// CE QU'IL PROUVE
// ---------------
// Tout le projet « client Unity » repose sur une hypothèse : le serveur accepte
// un client qui n'est pas le sien. Ce programme la vérifie, et va jusqu'au bout
// de la chaîne d'entrée en jeu :
//
//     authentification → liste des mondes → ticket → serveur de jeu
//     → liste des personnages
//
// Il ne réimplémente rien : il RÉUTILISE `Giny.Protocol`, la couche du serveur,
// telle quelle. S'il dialogue, un client Unity le peut aussi — Unity exécute du
// C#, et cette bibliothèque n'a aucune dépendance exotique.
//
// SANS IDENTIFIANTS, LE TEST RESTE UTILE. Lancé sans argument, il envoie des
// identifiants volontairement faux : un refus pour « mot de passe incorrect »
// prouve déjà que le cadrage, la version et le format des credentials sont
// passés. Avec un compte, il va jusqu'aux personnages.
//
//     dotnet run --project test-protocole                     (test à vide)
//     dotnet run --project test-protocole -- <compte> <mdp>    (chaîne complète)

using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using Giny.Core.IO;
using Giny.Core.Network.Messages;
using Giny.Protocol.Messages;
using Giny.Protocol.Types;

internal static class Programme
{
    private const string HoteAuth = "127.0.0.1";
    private const int PortAuth = 15555;

    // Le serveur annonce son port interne (5556) ; depuis l'hôte, Docker
    // l'expose sur 15556. On essaie l'annoncé, puis celui-ci.
    private const int PortJeuReplique = 15556;

    private static async Task<int> Main(string[] args)
    {
        Console.OutputEncoding = Encoding.UTF8;

        // Les messages qui contiennent des types polymorphes — la liste des
        // personnages en est un — instancient leurs elements par identifiant.
        // Sans ce registre, la relecture leve « Type <id:7798> doesn't exist ».
        Giny.Protocol.ProtocolTypeManager.Initialize();

        string compte = args.Length > 0 ? args[0] : "cobaye_test";
        string motDePasse = args.Length > 1 ? args[1] : "motdepasse_invalide";
        bool aVide = args.Length < 2;

        var cleAes = new byte[32];
        RandomNumberGenerator.Fill(cleAes);

        Console.WriteLine($"— serveur d'authentification {HoteAuth}:{PortAuth}");
        Console.WriteLine(aVide
            ? "— mode « à vide » : identifiants volontairement faux\n"
            : $"— compte : {compte}\n");

        // ===================================================================
        //  1. Authentification
        // ===================================================================
        Console.WriteLine("1) AUTHENTIFICATION");
        using var auth = new Lien();
        if (!await auth.Connecter(HoteAuth, PortAuth))
        {
            Console.WriteLine($"  serveur injoignable sur {HoteAuth}:{PortAuth} — est-il démarré ?");
            return 1;
        }

        for (int i = 0; i < 3; i++)
        {
            var t = await auth.Lire(2500);
            if (t is null) break;
            Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");
        }

        var cred = new BigEndianWriter();
        cred.WriteUTF(compte);
        cred.WriteUTF(motDePasse);
        cred.WriteBytes(cleAes);

        await auth.Envoyer(new IdentificationMessage(
            version: new Giny.Protocol.Types.Version { major = 2, minor = 69, code = 3, build = 12, buildType = 0 },
            lang: "fr",
            credentials: cred.Data,
            serverId: 0,
            autoconnect: false,
            useCertificate: false,
            useLoginToken: false,
            sessionOptionalSalt: 0,
            failedAttempts: Array.Empty<short>()));

        ServersListMessage mondes = null;
        bool identifie = false;

        for (int i = 0; i < 16; i++)
        {
            var t = await auth.Lire();
            if (t is null) break;
            Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");

            if (t.Value.id == IdentificationFailedMessage.Id && t.Value.corps.Length >= 1)
            {
                byte raison = t.Value.corps[0];
                string libelle = raison switch
                {
                    1 => "BAD_VERSION",
                    2 => "WRONG_CREDENTIALS",
                    3 => "BANNED",
                    5 => "IN_MAINTENANCE",
                    6 => "TOO_MANY_ON_IP",
                    _ => "raison " + raison,
                };
                Console.WriteLine($"     raison : {libelle}");
                Console.WriteLine();
                Console.WriteLine(raison == 2
                    ? "VERDICT : le serveur refuse sur le MOT DE PASSE, pas sur la nature du\n"
                    + "          client. Cadrage, version et credentials sont tous passés —\n"
                    + "          un client étranger est traité comme n'importe quel client."
                    : $"VERDICT : refus pour {libelle}.");
                return 0;
            }

            // Le serveur reclame un pseudo quand le compte n'en a pas encore :
            // le client officiel ouvre une fenetre, nous repondons directement.
            // C'est une etape obligatoire, sans quoi rien ne suit.
            if (t.Value.id == NicknameRegistrationMessage.Id)
            {
                string pseudo = "Cobaye" + Random.Shared.Next(1000, 9999);
                Console.WriteLine($"     le serveur reclame un pseudo -> « {pseudo} »");
                await auth.Envoyer(new NicknameChoiceRequestMessage { nickname = pseudo });
                continue;
            }

            if (t.Value.id == IdentificationSuccessMessage.Id) identifie = true;

            if (t.Value.id == ServersListMessage.Id)
            {
                mondes = Relire<ServersListMessage>(t.Value.corps);
                break;
            }
        }

        if (!identifie || mondes is null)
        {
            Console.WriteLine("\nVERDICT : authentification incomplète — aucune liste de mondes reçue.");
            return 1;
        }

        Console.WriteLine($"  authentifié. {mondes.servers.Length} monde(s) annoncé(s) :");
        foreach (var s in mondes.servers)
            Console.WriteLine($"     monde {s.id} — état {s.status}, {s.charactersCount} personnage(s)");

        // ===================================================================
        //  2. Sélection du monde et obtention du ticket
        // ===================================================================
        Console.WriteLine("\n2) SÉLECTION DU MONDE");
        var choisi = mondes.servers.FirstOrDefault(s => s.charactersCount > 0)
                     ?? mondes.servers.FirstOrDefault();
        if (choisi is null) { Console.WriteLine("  aucun monde disponible."); return 1; }

        Console.WriteLine($"  monde retenu : {choisi.id}");
        await auth.Envoyer(new ServerSelectionMessage { serverId = (short)choisi.id });

        SelectedServerDataMessage acces = null;
        for (int i = 0; i < 8; i++)
        {
            var t = await auth.Lire();
            if (t is null) break;
            Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");
            if (t.Value.id == SelectedServerDataMessage.Id)
            {
                acces = Relire<SelectedServerDataMessage>(t.Value.corps);
                break;
            }
        }

        if (acces is null) { Console.WriteLine("\nVERDICT : aucun accès au monde reçu."); return 1; }

        string ticket = DechiffrerTicket(acces.ticket, cleAes);
        Console.WriteLine($"  adresse annoncée : {acces.address}:{string.Join(',', acces.ports)}");
        Console.WriteLine($"  ticket déchiffré : {ticket.Length - 1} caractères (+ son préfixe de longueur)");

        // ===================================================================
        //  3. Serveur de jeu
        // ===================================================================
        Console.WriteLine("\n3) SERVEUR DE JEU");
        using var jeu = new Lien();
        int portAnnonce = acces.ports.Length > 0 ? acces.ports[0] : PortJeuReplique;

        if (!await jeu.Connecter(acces.address, portAnnonce))
        {
            Console.WriteLine($"  {acces.address}:{portAnnonce} injoignable — essai sur {PortJeuReplique}");
            if (!await jeu.Connecter(HoteAuth, PortJeuReplique))
            {
                Console.WriteLine("\nVERDICT : serveur de jeu injoignable.");
                return 1;
            }
        }
        Console.WriteLine("  connecté");

        for (int i = 0; i < 2; i++)
        {
            var t = await jeu.Lire(2000);
            if (t is null) break;
            Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");
        }

        await jeu.Envoyer(new AuthenticationTicketMessage { lang = "fr", ticket = ticket });

        // Le serveur envoie D'ABORD l'etat du compte (reglages, capacites,
        // heure du serveur), et SEULEMENT ENSUITE l'acceptation du ticket.
        // Une boucle trop courte s'arretait juste avant et concluait a un refus
        // alors que tout s'etait bien passe.
        bool ticketAccepte = false;
        for (int i = 0; i < 20; i++)
        {
            var t = await jeu.Lire();
            if (t is null) break;
            Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");
            if (t.Value.id == AuthenticationTicketAcceptedMessage.Id) { ticketAccepte = true; break; }
        }

        if (!ticketAccepte)
        {
            Console.WriteLine("\nVERDICT : ticket refusé par le serveur de jeu.");
            return 1;
        }
        Console.WriteLine("  ticket accepté");

        // ===================================================================
        //  4. Liste des personnages
        // ===================================================================
        Console.WriteLine("\n4) PERSONNAGES");
        await jeu.Envoyer(new CharactersListRequestMessage());

        CharactersListMessage liste = null;
        for (int i = 0; i < 12; i++)
        {
            var t = await jeu.Lire();
            if (t is null) break;
            Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");
            if (t.Value.id == CharactersListMessage.Id)
            {
                liste = Relire<CharactersListMessage>(t.Value.corps);
                break;
            }
        }

        Console.WriteLine();
        if (liste is null)
        {
            Console.WriteLine("VERDICT : ticket accepté, mais aucune liste de personnages reçue.");
            return 1;
        }

        Console.WriteLine($"  {liste.characters.Length} personnage(s) :");
        foreach (var p in liste.characters.OfType<CharacterBaseInformations>())
            Console.WriteLine($"     [{p.id}] {p.name} — niveau {p.level}, classe {p.breed}");

        // ===================================================================
        //  5. Creation d'un personnage, si le compte est vide
        //
        //  Cette etape prouve le SENS MONTANT du protocole : jusqu'ici le
        //  client n'avait fait que repondre a des questions. Creer un
        //  personnage, c'est demander au serveur d'ecrire quelque chose.
        // ===================================================================
        if (liste.characters.Length == 0)
        {
            Console.WriteLine();
            Console.WriteLine("5) CREATION D'UN PERSONNAGE");
            // Les noms Dofus n'acceptent QUE des lettres (et un tiret) : un
            // nom contenant des chiffres est refuse en ERR_INVALID_NAME.
            var lettres = "abcdefghijklmnopqrstuvwxyz";
            string nom = "Cobaye" + new string(Enumerable.Range(0, 4)
                .Select(_ => lettres[Random.Shared.Next(lettres.Length)]).ToArray());
            Console.WriteLine($"  nom demande : {nom}");

            await jeu.Envoyer(new CharacterCreationRequestMessage
            {
                name = nom,
                breed = 1,                    // Feca
                sex = false,
                colors = new[] { -1, -1, -1, -1, -1 },
                // Le serveur verifie que la tete existe (HeadRecord) : zero
                // n'existe pas, et le refus remonte en « ERR_NO_REASON », ce
                // qui n'aide personne. La tete 1 existe en base.
                cosmeticId = 1,
            });

            for (int i = 0; i < 10; i++)
            {
                var t = await jeu.Lire();
                if (t is null) break;
                Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");
                if (t.Value.id == 1293 && t.Value.corps.Length >= 1)
                {
                    byte code = t.Value.corps[0];
                    byte detail = t.Value.corps.Length > 1 ? t.Value.corps[1] : (byte)0;
                    Console.WriteLine(code == 0
                        ? "  personnage cree."
                        : $"  creation refusee (resultat {code}, detail {detail}).");
                    break;
                }
            }
        }

        // ===================================================================
        //  6. Entree en jeu : selection du personnage, puis la carte
        //
        //  C'est le dernier maillon. Une fois la carte recue, le client sait
        //  ou il est et ce qu'il y a autour : tout ce qui suit n'est plus que
        //  de l'affichage.
        // ===================================================================
        var perso = liste.characters.OfType<CharacterBaseInformations>().FirstOrDefault();
        if (perso is null)
        {
            // Le personnage vient peut-etre d'etre cree : on redemande la liste.
            await jeu.Envoyer(new CharactersListRequestMessage());
            for (int i = 0; i < 10; i++)
            {
                var t = await jeu.Lire();
                if (t is null) break;
                if (t.Value.id == CharactersListMessage.Id)
                {
                    liste = Relire<CharactersListMessage>(t.Value.corps);
                    perso = liste.characters.OfType<CharacterBaseInformations>().FirstOrDefault();
                    break;
                }
            }
        }

        if (perso is not null)
        {
            Console.WriteLine();
            Console.WriteLine("6) ENTREE EN JEU");
            Console.WriteLine($"  personnage : [{perso.id}] {perso.name}");
            await jeu.Envoyer(new CharacterSelectionMessage { id = perso.id });

            bool enJeu = false;
            double carte = 0;

            for (int i = 0; i < 40; i++)
            {
                var t = await jeu.Lire(6000);
                if (t is null) break;
                Console.WriteLine($"  ← {Nommer(t.Value.id),-38} {t.Value.corps.Length} o");

                if (t.Value.id == CharacterSelectedSuccessMessage.Id) enJeu = true;

                // Le serveur annonce la carte, puis attend que le client la
                // reclame : sans cette demande, aucune donnee de carte n'arrive.
                if (t.Value.id == CurrentMapMessage.Id)
                {
                    var m = Relire<CurrentMapMessage>(t.Value.corps);
                    carte = m.mapId;
                    Console.WriteLine($"     carte annoncee : {carte}");
                    await jeu.Envoyer(new MapInformationsRequestMessage { mapId = carte });
                }

                if (t.Value.id == MapComplementaryInformationsDataMessage.Id)
                {
                    var m = Relire<MapComplementaryInformationsDataMessage>(t.Value.corps);
                    Console.WriteLine();
                    Console.WriteLine($"  CARTE RECUE : {m.mapId}, sous-zone {m.subAreaId}, "
                                    + $"{m.actors.Length} acteur(s) presents");
                    Console.WriteLine();
                    Console.WriteLine("VERDICT : un client etranger est ENTRE EN JEU et a recu une carte.");
                    Console.WriteLine("          Authentification, personnage, monde, carte : toute la");
                    Console.WriteLine("          couche reseau d'un client Unity est demontree.");
                    return 0;
                }
            }

            Console.WriteLine();
            Console.WriteLine(enJeu
                ? "  personnage selectionne, mais aucune donnee de carte recue."
                : "  selection du personnage sans reponse.");
        }

        Console.WriteLine();
        Console.WriteLine("VERDICT : chaîne complète parcourue par un client étranger —");
        Console.WriteLine("          authentification, monde, ticket, serveur de jeu, personnages.");
        Console.WriteLine("          La couche réseau d'un client Unity est acquise.");
        return 0;
    }

    /// <summary>Relit un message connu depuis son corps brut.</summary>
    private static T Relire<T>(byte[] corps) where T : NetworkMessage, new()
    {
        var m = new T();
        using var r = new BigEndianReader(corps);
        m.Deserialize(r);
        return m;
    }

    private static string Nommer(ushort id) => id switch
    {
        6212 => "ProtocolRequired",
        6164 => "RawDataMessage",
        4905 => "IdentificationFailedMessage",
        1693 => "IdentificationSuccessMessage",
        5993 => "IdentificationSuccessWithLoginToken",
        6831 => "LoginQueueStatusMessage",
        2411 => "NicknameRegistrationMessage",
        1279 => "NicknameAcceptedMessage",
        1947 => "NicknameRefusedMessage",
        8557 => "ServersListMessage",
        2882 => "SelectedServerDataMessage",
        9044 => "AuthenticationTicketAcceptedMessage",
        1165 => "CharactersListMessage",
        9868 => "CharacterSelectedSuccessMessage",
        1918 => "AccountInformationsUpdateMessage",
        6808 => "BasicTimeMessage",
        666  => "ServerSettingsMessage",
        5407 => "ServerOptionalFeaturesMessage",
        3329 => "ServerSessionConstantsMessage",
        7413 => "AccountCapabilitiesMessage",
        6694 => "HelloGameMessage",
        396  => "AuthenticationTicketRefusedMessage",
        1293 => "CharacterCreationResultMessage",
        6179 => "CurrentMapMessage",
        7827 => "MapComplementaryInformationsDataMessage",
        1030 => "GameContextCreateMessage",
        2545 => "(reglage de session)",
        _ => "(id " + id + ")",
    };

    /// <summary>Déchiffre le ticket d'accès au monde.
    ///
    /// Le serveur le chiffre en AES-CBC avec la clé qu'on lui a fournie dans
    /// les credentials ; le vecteur d'initialisation est constitué des seize
    /// premiers octets de cette clé (cf. Giny.Core/Cryptography/AES.cs). Le
    /// clair est un octet de longueur suivi du ticket en UTF-8.</summary>
    private static string DechiffrerTicket(byte[] chiffre, byte[] cle)
    {
        using var aes = Aes.Create();
        aes.Key = cle;
        aes.IV = cle.Take(16).ToArray();
        aes.Mode = CipherMode.CBC;
        aes.Padding = PaddingMode.PKCS7;
        byte[] clair = aes.CreateDecryptor().TransformFinalBlock(chiffre, 0, chiffre.Length);

        // ON NE RETIRE PAS LE PREFIXE DE LONGUEUR. Le serveur de jeu refait
        // lui-meme `ReadByte` puis `ReadUTFBytes(count)` sur la chaine recue
        // (ApproachHandler.cs) : il attend donc l'octet de longueur EN TETE.
        // Le retirer paraissait propre et faisait refuser le ticket.
        //
        // On transcrit octet par octet plutot que par un decodeur : le serveur
        // relit la chaine en ASCII, et tout ecart d'encodage casserait le
        // ticket. L'alphabet des tickets est imprimable, la correspondance est
        // donc exacte.
        var sb = new StringBuilder(clair.Length);
        int longueur = 1 + clair[0];
        for (int i = 0; i < longueur && i < clair.Length; i++) sb.Append((char)clair[i]);
        return sb.ToString();
    }
}

/// <summary>Une connexion au serveur, et le cadrage des trames.</summary>
internal sealed class Lien : IDisposable
{
    // FORMAT DE TRAME, relevé dans OneAirFrameDecoder.cs puis vérifié sur le fil.
    //
    //   serveur → client   en-tête (2, gros-boutiste) + taille + corps
    //   client  → serveur  en-tête (2) + n° d'instance (4) + taille + corps
    //
    //   en-tête = (identifiant du message << 2) | nombre d'octets de la taille
    //
    // Le nombre d'octets de la taille tient dans les deux bits de poids faible :
    // 0, 1, 2 ou 3. C'est le seul piège du format.
    private readonly TcpClient m_tcp = new();
    private NetworkStream m_flux;
    private int m_instance = 1;

    public async Task<bool> Connecter(string hote, int port)
    {
        try
        {
            await m_tcp.ConnectAsync(hote, port).WaitAsync(TimeSpan.FromSeconds(5));
            m_flux = m_tcp.GetStream();
            return true;
        }
        catch { return false; }
    }

    private async Task<byte[]> LireExact(int n, int msDelai)
    {
        var tampon = new byte[n];
        int lus = 0;
        using var jeton = new CancellationTokenSource(msDelai);
        try
        {
            while (lus < n)
            {
                int k = await m_flux.ReadAsync(tampon.AsMemory(lus, n - lus), jeton.Token);
                if (k == 0) return null;          // le serveur a fermé
                lus += k;
            }
        }
        catch (OperationCanceledException) { return null; }
        return tampon;
    }

    public async Task<(ushort id, byte[] corps)?> Lire(int msDelai = 4000)
    {
        var entete = await LireExact(2, msDelai);
        if (entete is null) return null;

        int valeur = (entete[0] << 8) | entete[1];
        ushort id = (ushort)(valeur >> 2);
        int octetsTaille = valeur & 3;

        int taille = 0;
        if (octetsTaille > 0)
        {
            var brut = await LireExact(octetsTaille, 5000);
            if (brut is null) return null;
            foreach (var o in brut) taille = (taille << 8) | o;
        }

        var corps = taille > 0 ? await LireExact(taille, 8000) : Array.Empty<byte>();
        return corps is null ? null : (id, corps);
    }

    public async Task Envoyer(NetworkMessage message)
    {
        var corpsW = new BigEndianWriter();
        message.Serialize(corpsW);
        byte[] corps = corpsW.Data;

        int octetsTaille = corps.Length > 65535 ? 3 : corps.Length > 255 ? 2 : corps.Length > 0 ? 1 : 0;
        var trame = new BigEndianWriter();
        trame.WriteShort((short)((message.MessageId << 2) | octetsTaille));
        trame.WriteInt(m_instance++);
        if (octetsTaille == 1) trame.WriteByte((byte)corps.Length);
        else if (octetsTaille == 2) trame.WriteShort((short)corps.Length);
        else if (octetsTaille == 3)
        {
            trame.WriteByte((byte)((corps.Length >> 16) & 0xff));
            trame.WriteShort((short)(corps.Length & 0xffff));
        }
        trame.WriteBytes(corps);

        await m_flux.WriteAsync(trame.Data);
        await m_flux.FlushAsync();
        Console.WriteLine($"  → {message.GetType().Name} ({corps.Length} o)");
    }

    public void Dispose()
    {
        m_flux?.Dispose();
        m_tcp.Dispose();
    }
}
