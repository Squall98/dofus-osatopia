# Tri du 14 septembre 2026 — étape 1 : les doublons et les fichiers régénérables.
# NE SUPPRIME RIEN : tout est déplacé dans archive-NE-PAS-USE\_A-SUPPRIMER-2026-09-14\
# Tu vérifies, puis tu supprimes ce dossier toi-même quand tu es d'accord.
#   pwsh -File "D:\Dofus Osatopia\alterya-doc\outils\tri-2026-09-14.ps1"

$R = "D:\Dofus Osatopia"
$D = "$R\archive-NE-PAS-USE\_A-SUPPRIMER-2026-09-14"
New-Item -ItemType Directory -Force $D | Out-Null

function Deplacer($src, $nom) {
    $s = Join-Path $R $src
    if (-not (Test-Path -LiteralPath $s)) { Write-Host "absent  : $src"; return }
    $dst = Join-Path $D $nom
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    Move-Item -LiteralPath $s -Destination $dst
    Write-Host "déplacé : $src"
}

# 1. Archive : doublon octet pour octet, assets Ankama retéléchargeables, binaires republiables
Deplacer "archive-NE-PAS-USE\copies\dofus-v1-2.68"                    "copies-dofus-v1-2.68"          # 13,3 Go, copie exacte d'ancien-2.68
Deplacer "archive-NE-PAS-USE\ancien-2.68\serveur\client\.cache"       "ancien-2.68-client-cache"      # 5,1 Go
Deplacer "archive-NE-PAS-USE\ancien-2.68\serveur\client\build"        "ancien-2.68-client-build"      # 4,8 Go
Deplacer "archive-NE-PAS-USE\ancien-2.68\runtime"                     "ancien-2.68-runtime"           # 2,3 Go
Deplacer "archive-NE-PAS-USE\kroma-deploy\OneAir-Windows"             "kroma-deploy-OneAir-Windows"   # 4,9 Go (le .swf et le manifeste restent)
Deplacer "archive-NE-PAS-USE\scratch-a-jeter"                         "scratch-a-jeter"               # 52 Mo, marqué « à jeter »
Deplacer "archive-NE-PAS-USE\scratch-dechets"                         "scratch-dechets"

# 2. Lot de synchronisation du 7 septembre (livré) : les deux copies du client. Sources et osatopia-data RESTENT.
Deplacer "alterya-doc\transfert\synchronisation-20260907\candidat"                  "sync-candidat"                 # 5,3 Go
Deplacer "alterya-doc\transfert\synchronisation-20260907\sauvegarde-local\client"   "sync-sauvegarde-local-client"  # 5 Go
Deplacer "alterya-doc\transfert\synchronisation-20260907\compilation"               "sync-compilation"              # 53 Mo

# 3. Serveur : doublon du robot et produits de compilation
Deplacer "serveur-alteria\runtime-robot"   "runtime-robot"   # 109 Mo, identique à runtime\robot
Deplacer "serveur-alteria\robot\bin"       "robot-bin"       # 172 Mo, recompilable
Deplacer "serveur-alteria\robot\obj"       "robot-obj"

# 4. Temporaires, journaux, secrets qui traînent
Deplacer "tmp"                                                       "tmp"
Deplacer "tmp_dramak.txt"                                            "tmp_dramak.txt"
Deplacer "alterya-doc\becotam-build-local.log"                       "becotam-build-local.log"
Deplacer "alterya-doc\suivi\bugtracker.html.bak-avant-descriptions"  "bugtracker.html.bak-avant-descriptions"
Deplacer "ia\archives\ia-locale\.webui_secret_key"                   "webui_secret_key"
Deplacer "ia\archives\ia-locale\installer-qwen38.err.log"            "installer-qwen38.err.log"
Deplacer "ia\archives\ia-locale\installer-qwen38.pid"                "installer-qwen38.pid"
Deplacer "ia\outils\generation.pid"                                  "generation.pid"
Deplacer "ia\outils\generation-fiches.log"                           "ia-outils-logs\generation-fiches.log"
Deplacer "ia\outils\generation-stderr.log"                           "ia-outils-logs\generation-stderr.log"
Deplacer "ia\outils\generation-stdout.log"                           "ia-outils-logs\generation-stdout.log"

# 5. Compilations de test dans les lots (bin, obj, robot compilé, __pycache__)
Get-ChildItem "$R\alterya-doc\transfert" -Directory -Recurse -ErrorAction SilentlyContinue |
  Where-Object { $_.Name -in @('bin','obj','__pycache__') -or ($_.Name -eq 'robot' -and (Test-Path "$($_.FullName)\Giny.Core.dll")) } |
  ForEach-Object {
    $rel = $_.FullName.Substring($R.Length + 1)
    Deplacer $rel ("lots-compilations\" + $rel.Replace('alterya-doc\transfert\',''))
  }

# 6. Sauvegardes automatiques locales : on garde les manual-* et le dernier dump ; le reste part
$b = "$R\serveur-alteria\oneair\server\backups"
$auto = Get-ChildItem $b -File | Where-Object { $_.Name -like 'giny_*' } | Sort-Object LastWriteTime
$auto | Select-Object -SkipLast 1 | ForEach-Object { Deplacer ("serveur-alteria\oneair\server\backups\" + $_.Name) ("backups-auto\" + $_.Name) }

Write-Host ""
$t = (Get-ChildItem -LiteralPath $D -Recurse -File -Force -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum
Write-Host ("Total mis de côté : {0:N1} Go dans {1}" -f ($t/1GB), $D)
Write-Host "Vérifie, puis supprime ce dossier toi-même."
