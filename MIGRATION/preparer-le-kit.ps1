# ============================================================================
#  KIT DE MIGRATION — à lancer sur CE PC (l'ancien).
#  Rassemble tout ce qui ne se retélécharge pas, vers un disque externe.
#  Ne supprime rien, ne modifie rien : il ne fait que copier.
#
#    pwsh -File "D:\Dofus Osatopia\MIGRATION\preparer-le-kit.ps1" -Vers "E:\KitAlterya"
#    pwsh -File "...\preparer-le-kit.ps1" -Vers "E:\KitAlterya" -AvecClient
#
#  -AvecClient ajoute le client de test (6 Go). Sans lui, le kit pèse ~2 Go et
#  le client se reconstruit sur place (plus long : assets Ankama à retélécharger).
# ============================================================================
param(
    [Parameter(Mandatory = $true)][string]$Vers,
    [switch]$AvecClient
)

$P = "D:\Dofus Osatopia"
$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force $Vers | Out-Null
$journal = @()

function Copier($src, $nom, $pourquoi) {
    if (-not (Test-Path -LiteralPath $src)) { Write-Host "  absent  : $src"; return }
    $dst = Join-Path $Vers $nom
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Write-Host "  copie   : $nom" -NoNewline
    if (Test-Path -LiteralPath $src -PathType Container) {
        robocopy $src $dst /E /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
    } else {
        Copy-Item -LiteralPath $src -Destination $dst -Force
    }
    $mo = [math]::Round((Get-ChildItem -LiteralPath $dst -Recurse -File -Force -EA SilentlyContinue |
           Measure-Object Length -Sum).Sum / 1MB, 1)
    Write-Host "   ($mo Mo)"
    $script:journal += "| ``$nom`` | $mo Mo | $pourquoi |"
}

Write-Host "=== 1. Le travail maison, irremplaçable ==="
Copier "$P\alterya-doc"                    "projet\alterya-doc"        "toute la doc, les lots, le module Nyx, l'atelier de creation d'objets"
Copier "$P\ia"                             "projet\ia"                 "base de connaissances des IA (recettes, fiches, index)"
Copier "$P\.agents"                        "projet\.agents"            "les competences des IA de releve"
Copier "$P\.claude"                        "projet\.claude"            "les agents specialises de Claude Code"
Copier "$P\lancer"                         "projet\lancer"             "les raccourcis du quotidien"
Copier "$P\mon-serveur"                    "projet\mon-serveur"        "le projet de serveur personnel"
Copier "$P\CLAUDE.md"                      "projet\CLAUDE.md"          "instructions de Claude Code"
Copier "$P\AGENTS.md"                      "projet\AGENTS.md"          "instructions des IA de releve"
Copier "$P\README.md"                      "projet\README.md"          "la carte du dossier"
Copier "$P\MIGRATION"                      "projet\MIGRATION"          "ce kit, pour le retrouver sur place"

Write-Host "=== 2. Ce que le depot GitHub ne contient pas ==="
Copier "$P\alterya\server\SWF"             "hors-depot\SWF"            "AuthPatch.swf + DofusInvoker.swf : sans eux l'image serveur ne se construit pas"
$sql = Join-Path $Vers "hors-depot\init-sql"
New-Item -ItemType Directory -Force $sql | Out-Null
Get-ChildItem "$P\alterya\server\init-sql" -File -Filter "*.sql" | ForEach-Object { Copy-Item $_.FullName $sql -Force }
Get-ChildItem "$P\alterya\server\init-sql" -File -Filter "*.sh"  | ForEach-Object { Copy-Item $_.FullName $sql -Force }
$moSql = [math]::Round((Get-ChildItem $sql -File | Measure-Object Length -Sum).Sum / 1MB, 1)
Write-Host "  copie   : hors-depot\init-sql   ($moSql Mo)"
$journal += "| ``hors-depot\init-sql`` | $moSql Mo | les 8 fichiers de base d'origine : sans eux la base demarre VIDE |"

Write-Host "=== 3. Les secrets (a transporter a la main, jamais en ligne) ==="
Copier "$P\Key client"                     "secrets\Key client"        "cle de signature du client : NE SE REGENERE PAS"
Copier "$env:USERPROFILE\.oneair"          "secrets\.oneair"           "la meme cle, installee au format attendu par les outils"

Write-Host "=== 4. La memoire et les outils des IA ==="
Copier "$env:USERPROFILE\.claude\projects\D--Dofus-Osatopia\memory" "ia-externe\memoire-claude" "ce que Claude sait du projet entre deux sessions"
Copier "C:\MCP\local-ia-mcp"               "ia-externe\local-ia-mcp"   "le serveur MCP ia-osatopia (recherche dans la base de connaissances)"
Copier "C:\MCP\board-beta"                 "ia-externe\board-beta"     "le tableau des tickets des betatesteurs"

Write-Host "=== 5. Les sauvegardes de base utiles ==="
$dumps = Join-Path $Vers "sauvegardes\dumps"
New-Item -ItemType Directory -Force $dumps | Out-Null
Get-ChildItem "$P\sauvegardes\vm" -File -Filter "*.sql.gz" -EA SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 2 |
    ForEach-Object { Copy-Item $_.FullName $dumps -Force; Write-Host "  copie   : dump $($_.Name)" }
$moDump = [math]::Round((Get-ChildItem $dumps -File -EA SilentlyContinue | Measure-Object Length -Sum).Sum / 1MB, 1)
$journal += "| ``sauvegardes\dumps`` | $moDump Mo | les 2 derniers dumps de l'ancienne production (comptes en clair : ne jamais partager) |"

if ($AvecClient) {
    Write-Host "=== 6. Le client de test (6 Go) ==="
    Copier "D:\OneAir-Local"               "client\OneAir-Local"       "client de test avec le sprite de Nyx et les objets maison ; sinon a reconstruire"
} else {
    Write-Host "=== 6. Client de test : ignore (relance avec -AvecClient pour l'inclure) ==="
    $journal += "| _(client non inclus)_ | — | relancer avec ``-AvecClient``, ou le reconstruire sur place |"
}

# --- Journal du kit ---------------------------------------------------------
$total = [math]::Round((Get-ChildItem -LiteralPath $Vers -Recurse -File -Force -EA SilentlyContinue |
          Measure-Object Length -Sum).Sum / 1GB, 2)
$entete = @(
    "# Kit de migration Altérya",
    "",
    "Préparé le $(Get-Date -Format 'dd/MM/yyyy à HH:mm') depuis $P.",
    "Poids total : **$total Go**.",
    "",
    "| Dossier du kit | Poids | Pourquoi il voyage |",
    "|---|---:|---|"
)
($entete + $journal + @(
    "",
    "## Sur le nouveau PC",
    "",
    "1. Installer Docker Desktop (WSL2), Git, Python 3, Node.",
    "2. ``git clone https://github.com/hystoriadev/alterya.git`` dans le dossier de travail.",
    "3. Lancer ``installer-sur-le-nouveau-pc.ps1`` (il est dans ``projet\MIGRATION\``).",
    "",
    "⚠️ Le dossier ``secrets\`` contient la clé de signature du client. Il ne doit jamais",
    "partir en ligne, ni dans le dépôt, ni sur un partage."
)) | Set-Content -LiteralPath (Join-Path $Vers "LISEZ-MOI-DU-KIT.md") -Encoding utf8

Write-Host ""
Write-Host "Kit prêt : $Vers  ($total Go)"
Write-Host "Détail : $Vers\LISEZ-MOI-DU-KIT.md"
