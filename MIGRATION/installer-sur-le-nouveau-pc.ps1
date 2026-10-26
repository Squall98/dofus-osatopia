# ============================================================================
#  KIT DE MIGRATION — à lancer sur le NOUVEAU PC, une fois le kit branché.
#  Remonte le dossier de travail, les secrets, la mémoire des IA, et complète
#  le dépôt avec ce qu'il ne contient pas.
#
#    pwsh -File "E:\KitAlterya\projet\MIGRATION\installer-sur-le-nouveau-pc.ps1" `
#         -Kit "E:\KitAlterya" -Vers "D:\Alterya"
#
#  -Controle  affiche ce qui serait fait, sans rien écrire.
# ============================================================================
param(
    [Parameter(Mandatory = $true)][string]$Kit,
    [string]$Vers = "D:\Alterya",
    [switch]$Controle
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Kit)) { Write-Host "!! Kit introuvable : $Kit"; exit 1 }

function Poser($src, $dst, $quoi) {
    if (-not (Test-Path -LiteralPath $src)) { Write-Host "  absent   : $quoi"; return }
    if ($Controle) { Write-Host "  poserait : $quoi  ->  $dst"; return }
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    if (Test-Path -LiteralPath $src -PathType Container) {
        robocopy $src $dst /E /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
    } else { Copy-Item -LiteralPath $src -Destination $dst -Force }
    Write-Host "  pose     : $quoi"
}

Write-Host "=== 1. Le dossier de travail ==="
foreach ($n in @("alterya-doc", "ia", ".agents", ".claude", "lancer", "mon-serveur", "MIGRATION")) {
    Poser "$Kit\projet\$n" "$Vers\$n" $n
}
foreach ($f in @("CLAUDE.md", "AGENTS.md", "README.md")) {
    Poser "$Kit\projet\$f" "$Vers\$f" $f
}

Write-Host "=== 2. Le depot ==="
if (-not (Test-Path "$Vers\alterya\.git")) {
    Write-Host "  !! Le depot n'est pas encore clone. Fais d'abord :"
    Write-Host "     cd '$Vers' ; git clone https://github.com/hystoriadev/alterya.git alterya"
} else {
    Poser "$Kit\hors-depot\SWF"      "$Vers\alterya\server\SWF"      "server\SWF (sans eux l'image ne se construit pas)"
    if (-not $Controle) {
        New-Item -ItemType Directory -Force "$Vers\alterya\server\init-sql" | Out-Null
        Get-ChildItem "$Kit\hors-depot\init-sql" -File -EA SilentlyContinue |
            ForEach-Object { Copy-Item $_.FullName "$Vers\alterya\server\init-sql" -Force }
        Write-Host "  pose     : server\init-sql (sans eux la base demarre VIDE)"
    } else { Write-Host "  poserait : server\init-sql" }
}

Write-Host "=== 3. Les secrets ==="
Poser "$Kit\secrets\Key client" "$Vers\Key client"        "la cle de signature du client"
Poser "$Kit\secrets\.oneair"    "$env:USERPROFILE\.oneair" "la cle installee pour les outils"

Write-Host "=== 4. La memoire et les outils des IA ==="
Poser "$Kit\ia-externe\memoire-claude" "$env:USERPROFILE\.claude\projects\D--Alterya\memory" "memoire de Claude"
Poser "$Kit\ia-externe\local-ia-mcp"   "C:\MCP\local-ia-mcp" "serveur MCP ia-osatopia"
Poser "$Kit\ia-externe\board-beta"     "C:\MCP\board-beta"   "tableau des tickets"

Write-Host "=== 5. Sauvegardes et client ==="
Poser "$Kit\sauvegardes\dumps"   "$Vers\sauvegardes\dumps" "les derniers dumps"
Poser "$Kit\client\OneAir-Local" "D:\OneAir-Local"         "client de test (si present dans le kit)"

Write-Host ""
Write-Host "=== Ce qu'il reste a faire a la main ==="
Write-Host "1. Configuration locale : pwsh -File '$Vers\alterya-doc\outils\installer-depot-alterya.ps1'"
Write-Host "   (verifie d'abord que le chemin du depot dans ce script pointe sur '$Vers\alterya')"
Write-Host "2. Demarrer : cd '$Vers\alterya' ; docker compose up -d --build"
Write-Host "3. Compte admin : ./scripts/create-account.sh <login> <motdepasse> 5"
Write-Host "4. Remettre le travail maison : '$Vers\alterya-doc\transfert\module-nyx\LISEZ-MOI.md'"
Write-Host "   py -3 module.py --installer --controle   puis   --installer"
Write-Host "5. Reconstruire l'index du MCP : python '$Vers\ia\outils\connaissance.py' indexer  (Ollama doit tourner)"
Write-Host "6. Reenregistrer les MCP : voir C:\MCP\history-mcp\register.py et 'claude mcp add'"
