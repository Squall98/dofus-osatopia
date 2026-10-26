# Client Alteria - lancement LOCAL (auth 127.0.0.1:15555), sans le launcher auto-update.
# Reproduit DofusLaunch.cs : zaap-server.exe (auto-connexion) puis Dofus.exe avec les
# six arguments exiges par le SWF en RELEASE. Sans identifiants : ecran de connexion du jeu.
# Recree le 16 septembre 2026 (perdu lors de la resynchronisation du client du 15).
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
Set-Location $root

# Compte memorise dans compte-local.txt (ligne 1 = compte, ligne 2 = mot de passe).
# Fichier local au client de test, hors depot. Supprimer le fichier pour changer de compte.
$compteFile = Join-Path $root 'compte-local.txt'
$login = ''; $password = ''
if (Test-Path $compteFile) {
    $lines = @(Get-Content $compteFile | Where-Object { $_.Trim() -ne '' })
    if ($lines.Count -ge 2) { $login = $lines[0].Trim(); $password = $lines[1].Trim() }
}
if (-not $login) {
    $login = Read-Host 'Compte (vide = ecran de connexion du jeu)'
    if ($login) {
        $password = XXX 'Mot de passe'
        Set-Content -Path $compteFile -Value @($login, $password) -Encoding ascii
        Write-Host "Compte memorise dans $compteFile : les prochains lancements se connectent seuls."
    }
}
$args = @()

Get-Process zaap-server -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue

if ($login) {
    $instanceId = Get-Random -Minimum 1 -Maximum 1000000
    $hash = ([guid]::NewGuid().ToString()).ToLower()
    $version = (Get-Content (Join-Path $root 'VERSION') -Raw).Trim()
    $logDir = Join-Path $env:LOCALAPPDATA 'OneAir-Local\Logs'
    New-Item -ItemType Directory -Force $logDir | Out-Null

    # credentials.json : inoffensif, ecrit comme le launcher.
    @{ port = 4242; name = 'dofus'; release = 'main'; instanceId = $instanceId; hash = $hash } |
        ConvertTo-Json -Compress | Set-Content (Join-Path $root 'credentials.json') -Encoding ascii

    $env:ONEAIR_GAME_TOKEN = $password
    Start-Process -FilePath (Join-Path $root 'zaap-server.exe') -WorkingDirectory $root -WindowStyle Hidden -ArgumentList @(
        '--port=4242', '--http-port=4243', "--hash=$hash", "--instance-id=$instanceId",
        "--login=$login", "--client-version=$version", '--auth-addr=127.0.0.1:15555',
        "--log-file=$(Join-Path $logDir 'zaap-server.log')")
    Remove-Item Env:ONEAIR_GAME_TOKEN
    Start-Sleep -Milliseconds 700

    $args = @('--port=4242', '--gameName=dofus', '--gameRelease=main',
              "--instanceId=$instanceId", "--hash=$hash", '--canLogin=true')
}

if ($args.Count) {
    Start-Process -FilePath (Join-Path $root 'Dofus.exe') -WorkingDirectory $root -ArgumentList $args
} else {
    Start-Process -FilePath (Join-Path $root 'Dofus.exe') -WorkingDirectory $root
}
