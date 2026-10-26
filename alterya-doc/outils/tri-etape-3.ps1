# Tri du 15 septembre 2026 — étape 3, la dernière : registre des bugs réordonné, essais Kroma, données personnelles.
#   pwsh -File "D:\Dofus Osatopia\alterya-doc\outils\tri-etape-3.ps1"
$R = "D:\Dofus Osatopia"

# 1. Registre des bugs : la version réordonnée remplace l'ancienne (l'ancienne est gardée dans archives\)
$S = "$R\alterya-doc\suivi"
if (Test-Path "$S\BUGS.md.nouveau") {
  Move-Item -LiteralPath "$S\BUGS.md" -Destination "$R\alterya-doc\archives\2026-08\BUGS-avant-reordre-2026-09-15.md" -Force
  Move-Item -LiteralPath "$S\BUGS.md.nouveau" -Destination "$S\BUGS.md"
  Write-Host "BUGS.md réordonné (17 ouvertes, 38 fermées ; ex-ALT-052 doublon renuméroté ALT-056)"
}

# 2. Essais du chantier Kroma (terminé le 22 août) : 90 000 fichiers de travail. Les scripts durables sont dans archive-NE-PAS-USE\kroma-poc\.
foreach ($d in @("$R\archive-NE-PAS-USE\scratch\kroma-poc", "$R\archive-NE-PAS-USE\scratch\sprites-ia")) {
  if (Test-Path -LiteralPath $d) { Remove-Item -LiteralPath $d -Recurse -Force; Write-Host "supprimé : $d" }
}

# 3. Médias de l'export Bro'Fus (1,1 Go) : le texte (.md/.json/.html) reste, les images et vidéos partent
$b = "$R\archive-NE-PAS-USE\Discord\Export Brofus"
if (Test-Path -LiteralPath $b) {
  Get-ChildItem $b -Recurse -File | Where-Object { $_.Extension -in '.png','.jpg','.webp','.gif','.mp4','.mov' } | Remove-Item -Force
  Write-Host "médias Bro'Fus supprimés"
}

# 4. Tes messages personnels extraits pour l'IA locale : hors du projet, dans tes Documents
$c = "$R\ia\archives\ia-locale\corpus"
if (Test-Path -LiteralPath $c) {
  $dest = "$env:USERPROFILE\Documents\corpus-ia-locale-osatopia"
  New-Item -ItemType Directory -Force $dest | Out-Null
  Move-Item -LiteralPath $c -Destination "$dest\corpus" -Force
  Write-Host "corpus personnel déplacé vers $dest"
}

# 5. Le dossier vide D:\Ia Local Osatopia (l'IA locale vit maintenant dans ia\archives\ia-locale)
if ((Test-Path "D:\Ia Local Osatopia") -and -not (Get-ChildItem "D:\Ia Local Osatopia" -Force)) { Remove-Item "D:\Ia Local Osatopia" -Force; Write-Host "dossier vide D:\Ia Local Osatopia supprimé" }

$t = (Get-ChildItem -LiteralPath $R -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
Write-Host ("Terminé. Le dossier pèse {0:N1} Go." -f ($t/1GB))
