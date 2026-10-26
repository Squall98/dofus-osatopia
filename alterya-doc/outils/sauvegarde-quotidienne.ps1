<#
    sauvegarde-quotidienne.ps1
    ---------------------------------------------------------------------------
    Backup quotidien DATÉ de la stack Alteria LOCALE (Docker `giny-*`).

    Ce qu'il fait :
      - dump des bases giny_auth + giny_world depuis DANS le conteneur MySQL
        (le mot de passe n'est JAMAIS écrit ici : on lit celui du conteneur) ;
      - fichier horodaté  giny_AAAA-MM-JJ_HHmmss.sql.gz  dans -Dest ;
      - option -AvecCode : archive aussi le code + .env du serveur ;
      - rotation : supprime les dumps plus vieux que -GarderJours.

    Ce qu'il NE fait PAS : toucher à la VM de Gueks. 100 % ta machine.

    Destination : par défaut en local (couvert par .gitignore). Quand le Mac
    est prêt, repointe -Dest vers son partage réseau (ex. \\MacBureau\backups)
    — c'est la SEULE ligne à changer.

    Test manuel :
        pwsh -File "D:\Dofus Osatopia\alterya-doc\outils\sauvegarde-quotidienne.ps1"
    Avec le code en plus :
        pwsh -File "...\sauvegarde-quotidienne.ps1" -AvecCode
#>

[CmdletBinding()]
param(
    # Où déposer les sauvegardes. Repointer ici vers le Mac le moment venu.
    [string]$Dest = "D:\Dofus Osatopia\sauvegardes\locales",

    # Nom du conteneur MySQL de la stack.
    [string]$Conteneur = "giny-mysql",

    # Bases à sauvegarder.
    [string[]]$Bases = @("giny_auth", "giny_world"),

    # Combien de jours de dumps garder (les plus vieux sont supprimés).
    [int]$GarderJours = 30,

    # Ajoute une archive .zip du code + .env du serveur.
    [switch]$AvecCode
)

$ErrorActionPreference = "Stop"
$horodatage = Get-Date -Format "yyyy-MM-dd_HHmmss"
$racineServeur = "D:\Dofus Osatopia\serveur-alteria\oneair"

function Journal($msg) {
    $ligne = "[{0}] {1}" -f (Get-Date -Format "yyyy-MM-dd HH:mm:ss"), $msg
    Write-Host $ligne
    Add-Content -LiteralPath (Join-Path $Dest "sauvegarde.log") -Value $ligne -Encoding utf8
}

# --- Préparation ----------------------------------------------------------
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Journal "=== Début sauvegarde ($horodatage) → $Dest"

# Docker présent ?
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Journal "ERREUR : docker introuvable. Sauvegarde annulée."
    exit 1
}

# Conteneur MySQL en marche ?
$actif = docker ps --filter "name=$Conteneur" --filter "status=running" --format "{{.Names}}"
if ($actif -ne $Conteneur) {
    Journal "ERREUR : conteneur '$Conteneur' non démarré. Lance le serveur d'abord (docker compose up -d). Sauvegarde annulée."
    exit 1
}

# --- Dump des bases -------------------------------------------------------
# On dump ET on gzippe DANS le conteneur, puis on copie le .gz sorti : ça
# évite que PowerShell corrompe le binaire dans un pipe, et le mot de passe
# root reste dans l'env du conteneur (jamais sur le disque hôte).
$nomFichier = "giny_$horodatage.sql.gz"
$sortieLocale = Join-Path $Dest $nomFichier
$tmpConteneur = "/tmp/$nomFichier"
$listeBases = $Bases -join " "

$cmdInterne = "mysqldump -uroot -p`"`$MYSQL_ROOT_PASSWORD`" --single-transaction --quick --routines --triggers --databases $listeBases | gzip -c > $tmpConteneur"

try {
    Journal "Dump des bases : $listeBases"
    docker exec $Conteneur sh -c $cmdInterne
    if ($LASTEXITCODE -ne 0) { throw "mysqldump a renvoyé le code $LASTEXITCODE" }

    docker cp "${Conteneur}:${tmpConteneur}" "$sortieLocale"
    if ($LASTEXITCODE -ne 0) { throw "docker cp a échoué (code $LASTEXITCODE)" }

    docker exec $Conteneur rm -f $tmpConteneur | Out-Null

    $taille = "{0:N1} Mo" -f ((Get-Item $sortieLocale).Length / 1MB)
    Journal "OK base → $nomFichier ($taille)"
}
catch {
    Journal "ERREUR pendant le dump : $($_.Exception.Message)"
    # On tente de nettoyer le fichier temporaire du conteneur.
    docker exec $Conteneur rm -f $tmpConteneur 2>$null | Out-Null
    exit 1
}

# --- Archive du code (optionnel) -----------------------------------------
if ($AvecCode) {
    $zipCode = Join-Path $Dest "code_$horodatage.zip"
    try {
        Journal "Archive du code + .env → code_$horodatage.zip"
        # On exclut les gros dossiers reconstructibles (build, backups, git).
        $aExclure = @("client\build", "server\backups", ".git", "node_modules")
        $items = Get-ChildItem -LiteralPath $racineServeur -Force |
            Where-Object { $aExclure -notcontains $_.Name }
        Compress-Archive -Path $items.FullName -DestinationPath $zipCode -CompressionLevel Optimal -Force
        $tailleZip = "{0:N1} Mo" -f ((Get-Item $zipCode).Length / 1MB)
        Journal "OK code → code_$horodatage.zip ($tailleZip)"
    }
    catch {
        Journal "AVERTISSEMENT : archive du code échouée : $($_.Exception.Message)"
    }
}

# --- Rotation : on supprime ce qui est plus vieux que -GarderJours --------
$limite = (Get-Date).AddDays(-$GarderJours)
$vieux = Get-ChildItem -LiteralPath $Dest -Filter "*.sql.gz" -ErrorAction SilentlyContinue |
    Where-Object { $_.LastWriteTime -lt $limite }
$vieuxCode = Get-ChildItem -LiteralPath $Dest -Filter "code_*.zip" -ErrorAction SilentlyContinue |
    Where-Object { $_.LastWriteTime -lt $limite }
foreach ($f in @($vieux) + @($vieuxCode)) {
    Remove-Item -LiteralPath $f.FullName -Force
    Journal "Rotation : supprimé $($f.Name)"
}

Journal "=== Sauvegarde terminée."
exit 0
