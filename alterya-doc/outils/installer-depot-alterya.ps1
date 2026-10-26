# Installation locale du dépôt Altérya (hystoriadev/alterya) — 19 septembre 2026.
# Ne touche PAS à l'ancienne installation (serveur-alteria\oneair) ni au client D:\OneAir-Local.
# Crée seulement le fichier .env de D:\Dofus Osatopia\alterya avec des secrets neufs.
#   pwsh -File "D:\Dofus Osatopia\alterya-doc\outils\installer-depot-alterya.ps1"

# Chemin déduit de l'emplacement du script (…\alterya-doc\outils) : aucun chemin en dur,
# le script suit le dossier s'il change de nom ou de machine.
$RACINE = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$R = Join-Path $RACINE "alterya"
if (-not (Test-Path "$R\.env.example")) {
    Write-Host "!! Depot introuvable : $R"
    Write-Host "   Clone-le d'abord : cd '$RACINE' ; git clone https://github.com/hystoriadev/alterya.git alterya"
    exit 1
}
Write-Host "Depot : $R"

# --- 1. Contrôle des pièces que le dépôt ne contient pas -----------------------
$manque = @()
foreach ($f in @("server\SWF\AuthPatch.swf", "server\SWF\DofusInvoker.swf",
                 "server\init-sql\02a_giny_world.sql", "server\init-sql\02b_giny_world.sql")) {
    if (-not (Test-Path "$R\$f")) { $manque += $f }
}
if ($manque) { Write-Host "!! Pieces manquantes :"; $manque | ForEach-Object { Write-Host "   $_" }; exit 1 }
Write-Host "Pieces hors depot : presentes (SWF + init-sql)."

# --- 2. Fichier .env : secrets neufs, ports de la machine locale ---------------
if (Test-Path "$R\.env") {
    Write-Host ".env deja present : rien ecrase. Supprime-le d'abord si tu veux le regenerer."
} else {
    function Secret { -join ((1..64) | ForEach-Object { '0123456789abcdef'[(Get-Random -Max 16)] }) }

    # Ports identiques a l'ancienne installation, pour que le client de test
    # D:\OneAir-Local (pointe sur 127.0.0.1:15555) fonctionne sans retouche.
    $valeurs = @{
        'MYSQL_ROOT_PASSWORD'  = (Secret); 'MYSQL_PASSWORD' = (Secret)
        'WEB_SESSION_KEY'      = (Secret); 'INTERNAL_API_SECRET' = (Secret)
        'IPC_SHARED_SECRET'    = (Secret); 'ACTIONS_HMAC_SECRET' = (Secret)
        'DBGATE_PASSWORD'      = (Secret)
        'MYSQL_PORT'           = '3307'
        'AUTH_PORT'            = '15555'
        'WORLD_PORT'           = '15556'
        'WEB_PORT'             = '8080'
        'SERVER_HOST'          = '127.0.0.1'
    }

    $out = Get-Content "$R\.env.example" | ForEach-Object {
        $l = $_
        if ($l -match '^([A-Z_0-9]+)=') {
            $cle = $Matches[1]
            if ($valeurs.ContainsKey($cle)) { $l = "$cle=$($valeurs[$cle])" }
        }
        $l
    }
    # Variables de l'ancienne installation absentes du modele
    $out += ""
    $out += "# Reprises de l'ancienne installation locale (19/09/2026)"
    $out += "ONEAIR_BETA=1"
    $out += "PUBLIC_AUTH_API_PORT=19001"
    $out += "PUBLIC_WORLD_API_PORT=19000"

    Set-Content -LiteralPath "$R\.env" -Value $out -Encoding utf8
    Write-Host ".env cree avec des secrets neufs (jamais affiches)."
    Write-Host "   ports : auth 15555, world 15556, mysql 3307, site 8080"
}

Write-Host ""
Write-Host "=== La suite, a faire quand tu es pret (ca coupe l'ancien serveur local) ==="
Write-Host "1. Arreter l'ancienne pile   : cd 'D:\Dofus Osatopia\serveur-alteria\oneair' ; docker compose stop"
Write-Host "   (obligatoire : les deux piles utilisent les memes noms de conteneurs giny-*)"
Write-Host "2. Construire la nouvelle    : cd '$R' ; docker compose up -d --build"
Write-Host "3. Compte admin local        : ./scripts/create-account.sh <login> <motdepasse> 5"
Write-Host "4. Remettre le travail local : voir alterya-doc\transfert\module-nyx\LISEZ-MOI.md"
