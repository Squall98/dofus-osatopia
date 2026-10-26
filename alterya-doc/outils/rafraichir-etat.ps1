<#
    rafraichir-etat.ps1 — remesure le serveur et réécrit ETAT-DU-SERVEUR.html.

        pwsh alterya-doc\outils\rafraichir-etat.ps1

    POURQUOI UN INSTANTANÉ, ET PAS DU DIRECT. La page équivalente sur notre
    ancien serveur 2.68 interrogeait `/OneAirAudit/` en direct : rien à tenir à
    jour. Ce serveur-ci n'a pas cette API — c'était notre ajout, pas le sien.

    Plutôt qu'une page qui *prétend* être à jour, celle-ci affiche des chiffres
    DATÉS, et ce script les remesure. Un tableau de bord qui ment est pire
    qu'un tableau de bord périmé : le second se voit.

    ⚠️ Requiert que la pile Docker tourne. Si MySQL ne répond pas, le script
    s'arrête sans rien réécrire — mieux vaut un instantané vieux qu'un
    instantané faux.
#>

$ErrorActionPreference = 'Stop'

$racine = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$page   = Join-Path $PSScriptRoot '..\ETAT-DU-SERVEUR.html' | Resolve-Path -ErrorAction SilentlyContinue

function Invoke-MySql([string]$Requete) {
    $sortie = docker exec giny-mysql sh -c "mysql -u root -p`"`$MYSQL_ROOT_PASSWORD`" -N -B -e `"$Requete`"" 2>$null
    if ($LASTEXITCODE -ne 0) { throw "MySQL ne repond pas — la pile Docker tourne-t-elle ?" }
    return $sortie
}

Write-Host '  Mesure du contenu...'
$compte = @{}
$req = @(
    'cartes|giny_world.maps', 'objets|giny_world.items', 'sorts|giny_world.spells',
    'monstres|giny_world.monsters', 'pnj|giny_world.npcs', 'recettes|giny_world.recipes',
    'quetes|giny_world.quests', 'souszones|giny_world.subareas',
    'personnages|giny_world.characters', 'comptes|giny_auth.accounts',
    'alteresTemplates|giny_world.alteres_templates', 'alteresZones|giny_world.alteres_zones',
    'alteresEvolutions|giny_world.alteres_evolutions',
    'alteresPossedes|giny_world.characters_alteres',
    'alteresDeck|giny_world.characters_alteres_deck',
    'alterations|giny_world.alterations', 'nonGeres|giny_world.unhandled_log'
)
foreach ($r in $req) {
    $nom, $table = $r -split '\|'
    $compte[$nom] = [int](Invoke-MySql "SELECT COUNT(*) FROM $table")
}

Write-Host '  Mesure des actions non gerees...'
$cat = @{}
foreach ($l in (Invoke-MySql 'SELECT Category, COUNT(*) FROM giny_world.unhandled_log GROUP BY Category ORDER BY 2 DESC')) {
    if ($l -match '^(\S+)\s+(\d+)$') { $cat[$Matches[1]] = [int]$Matches[2] }
}

Write-Host '  Etat des conteneurs...'
$conteneurs = @()
foreach ($l in (docker ps -a --filter 'name=giny-' --format '{{.Names}}|{{.Status}}' 2>$null)) {
    $n, $s = $l -split '\|'
    $conteneurs += @{ nom = $n; etat = $s; actif = $s.StartsWith('Up') }
}

Write-Host '  Ports...'
$ports = @()
foreach ($p in 15555, 15556, 3307, 80) {
    $ouvert = $false
    try { $c = [System.Net.Sockets.TcpClient]::new(); $ouvert = $c.ConnectAsync('127.0.0.1', $p).Wait(700); $c.Close() } catch { }
    $ports += @{ port = $p; ouvert = $ouvert }
}

Write-Host '  Lecture de l''API d''audit...'
# La page lit l'API EN DIRECT quand le serveur répond. Cet instantané n'est
# qu'un filet, pour qu'elle reste lisible serveur éteint — et elle dit alors
# clairement qu'elle affiche du figé.
$api = @{}
foreach ($route in 'resume', 'monde', 'classes') {
    try {
        $api[$route] = Invoke-RestMethod -Uri "http://127.0.0.1:19000/OneAirAudit/$route" -TimeoutSec 90
        Write-Host "    $route ok"
    } catch {
        Write-Host "    $route indisponible : $($_.Exception.Message)" -ForegroundColor Yellow
    }
}

$instantane = @{
    date       = (Get-Date -Format 'yyyy-MM-dd HH:mm')
    compte     = $compte
    categories = $cat
    conteneurs = $conteneurs
    ports      = $ports
    api        = $api
} | ConvertTo-Json -Depth 10 -Compress

if (-not $page) { throw 'ETAT-DU-SERVEUR.html introuvable' }
$html = Get-Content $page -Raw -Encoding UTF8

# Le bloc est délimité par deux marqueurs : on remplace ce qu'il y a entre eux,
# jamais le fichier entier. Le reste de la page est écrit à la main.
$motif = '(?s)(/\* INSTANTANE-DEBUT \*/).*?(/\* INSTANTANE-FIN \*/)'
if ($html -notmatch $motif) { throw 'Marqueurs INSTANTANE introuvables dans la page' }
$html = [regex]::Replace($html, $motif, "`$1`nconst INSTANTANE = $instantane;`n`$2")
Set-Content -Path $page -Value $html -Encoding UTF8 -NoNewline

Write-Host ''
Write-Host "  [ok] Instantane du $($compte.cartes) cartes / $($compte.nonGeres) actions non gerees ecrit" -ForegroundColor Green
Write-Host "       $page"
