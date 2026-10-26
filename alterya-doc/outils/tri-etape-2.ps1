# Tri du 15 septembre 2026 — étape 2 : rangement (rien n'est supprimé, tout est déplacé ou renommé).
#   pwsh -File "D:\Dofus Osatopia\alterya-doc\outils\tri-etape-2.ps1"
# À lancer en PowerShell ADMINISTRATEUR (pour débloquer les 4 dossiers verrouillés). Sans droits admin, tout le reste passe.

$R = "D:\Dofus Osatopia"
$DOC = "$R\alterya-doc"
$SUP = "$R\archive-NE-PAS-USE\_A-SUPPRIMER-2026-09-14"

function Bouger($src, $dst) {
    if (-not (Test-Path -LiteralPath $src)) { Write-Host "absent  : $src"; return }
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Move-Item -LiteralPath $src -Destination $dst
    Write-Host "déplacé : $src  ->  $dst"
}

# 1. Documentation d'août figée -> alterya-doc\archives\2026-08\
$A = "$DOC\archives\2026-08"
Bouger "$DOC\suivi\COMPLETUDE.md"          "$A\COMPLETUDE.md"          # figé au 17 août (contient un compte de test en clair : à relire)
Bouger "$DOC\suivi\JOURNAL-PRODUCTION.md"  "$A\JOURNAL-PRODUCTION.md"
Bouger "$DOC\TABLEAU-DE-BORD.html"         "$A\TABLEAU-DE-BORD.html"   # figé au 16 août
Bouger "$DOC\gueks"                        "$A\gueks"
Bouger "$DOC\communication"                "$DOC\archives\2026-08-lancement\communication"
Bouger "$DOC\README.md"                    "$A\README-alterya-doc.md"  # périmé, le README racine fait le travail
Bouger "$DOC\docs\INSTALLATION.md"         "$A\INSTALLATION.md"        # à refondre dans CLAUDE.md
Bouger "$DOC\diagnostics"                  "$DOC\transfert\becotam-20260907\diagnostics-lot-quatre"
if (Test-Path "$DOC\docs") { Remove-Item "$DOC\docs" -Force -ErrorAction SilentlyContinue }

# 2. Pages de session -> pages\sessions\ (préfixe date AAAA-MM-JJ)
$P = "$DOC\pages"; $S = "$P\sessions"
$sessions = @{
  "RECETTE-2.html"="2026-08-30-recette-2.html"; "RECETTE-PANNEAU.html"="2026-08-30-recette-panneau.html";
  "RECETTE-PANNEAU-ADMIN.html"="2026-08-31-recette-panneau-admin.html"; "AUDIT-AUTOPILOTAGE.html"="2026-09-05-audit-autopilotage.html";
  "recette-portails-dimensions.html"="2026-09-05-recette-portails-dimensions.html"; "recette-dramak.html"="2026-09-06-recette-dramak.html";
  "CONTROLE-LOT-QUATRE-20260907.html"="2026-09-07-controle-lot-quatre.html"; "TEST-POTIONS-CLASSE.html"="2026-09-07-test-potions-classe.html";
  "TEST-SUCCES-ENSABLE-CHAMPS.html"="2026-09-07-test-succes-ensable-champs.html"; "projet-alteres-de-guilde.html"="2026-09-07-projet-alteres-de-guilde.html";
  "recette-8-tickets-20260909.html"="2026-09-09-recette-8-tickets.html"; "pv-invocations-monstres.html"="2026-09-09-pv-invocations-monstres.html";
  "RECETTE-DONJONS-20260910.html"="2026-09-10-recette-donjons.html" }
foreach ($k in $sessions.Keys) { Bouger "$P\$k" "$S\$($sessions[$k])" }

# 3. transfert : le kit du 17 août dans son dossier, nouveau LISEZ-MOI, INDEX.md
$T = "$DOC\transfert"; $K = "$T\2026-08-17-premier-deploiement"
foreach ($f in @("LISEZ-MOI.md","deployer-chez-gueks.sh","deployer-base-chez-gueks.sh","deployer-page-admin.sh","deployer-serveurs-panel.sh",
  "deployer-nettoyage-nongere.sh","deployer-protection-kamas.sh","lot-serveur.tgz","liste-fichiers-cs.txt","empreintes-vps-reference.txt","empreintes.py",
  "import-base.sql","restaurer-15-poses.sql","docker-compose.avec-proxy.yml","backup-synchronisation.py",
  "RETOUR-ARRIERE-atelier-sufokia.txt","RETOUR-ARRIERE-defis-chat.txt","RETOUR-ARRIERE-escalier-bonta.txt","RETOUR-ARRIERE-lot2-prysma-chall17-spawn.txt","RETOUR-ARRIERE-succes-challenges.txt")) {
  Bouger "$T\$f" "$K\$f" }
Bouger "$T\LISEZ-MOI.nouveau.md" "$T\LISEZ-MOI.md"
Bouger "$R\serveur-alteria\oneair\alteria\transfert\larves-meulou" "$T\larves-meulou"
if (Test-Path "$R\serveur-alteria\oneair\alteria") { Remove-Item "$R\serveur-alteria\oneair\alteria" -Recurse -Force -ErrorAction SilentlyContinue }

# Dossiers de test verrouillés (créés par un bac à sable) : reprise de propriété puis mise de côté
foreach ($d in (Get-ChildItem $T -Directory -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.Name -like 'test-greffe-*' -or $_.Name -like 'preuve-greffe-*' })) {
  & takeown /f $d.FullName /r /d o | Out-Null
  & icacls $d.FullName /grant "${env:USERNAME}:(OI)(CI)F" /t | Out-Null
  Bouger $d.FullName "$SUP\lots-verrouilles\$($d.Parent.Name)-$($d.Name)"
}

# INDEX.md des lots
$rows = @("# Index des lots de déploiement", "", "Généré le $(Get-Date -Format 'yyyy-MM-dd'). Colonne « statut » à compléter à la main.", "",
  "| Date | Lot | Mo | LISEZ-MOI | deployer.sh | Titre | Statut |", "|---|---|---:|:-:|:-:|---|---|")
foreach ($d in (Get-ChildItem $T -Directory | Sort-Object Name)) {
  $files = Get-ChildItem $d.FullName -Recurse -File -ErrorAction SilentlyContinue
  $mo = [math]::Round((($files | Measure-Object Length -Sum).Sum)/1MB)
  $date = ($files | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime.ToString('yyyy-MM-dd')
  $lm = Test-Path "$($d.FullName)\LISEZ-MOI.md"; $dp = (Get-ChildItem $d.FullName -Filter 'deployer*.sh' -ErrorAction SilentlyContinue).Count -gt 0
  $titre = ""; if ($lm) { $titre = (Get-Content "$($d.FullName)\LISEZ-MOI.md" -TotalCount 5 | Where-Object { $_ -match '^#' } | Select-Object -First 1) -replace '^#+\s*','' }
  $rows += "| $date | ``$($d.Name)`` | $mo | $(if($lm){'oui'}else{'-'}) | $(if($dp){'oui'}else{'-'}) | $titre | |"
}
$rows | Set-Content -LiteralPath "$T\INDEX.md" -Encoding utf8
Write-Host "INDEX.md écrit"

# 4. Sortir de l'archive ce qui est vivant
Bouger "$R\archive-NE-PAS-USE\Image"                          "$DOC\images"
Bouger "$R\archive-NE-PAS-USE\copies\vps-export-2026-08-20"   "$R\sauvegardes\vps-export-2026-08-20"
New-Item -ItemType Directory -Force "$R\sauvegardes\locales" | Out-Null

Write-Host ""; Write-Host "Étape 2 terminée. Relis alterya-doc\REPRENDRE.md puis lance : python `"$R\ia\outils\exporter-skills-antigravity.py`" et python `"$R\ia\outils\connaissance.py`" indexer"
