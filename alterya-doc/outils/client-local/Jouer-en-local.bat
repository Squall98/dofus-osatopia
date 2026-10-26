@echo off
rem ============================================================
rem  Client Alteria - VERSION LOCALE (serveur 127.0.0.1)
rem  Reproduit le launcher (zaap-server + Dofus.exe + auto-login)
rem  SANS l'etape MAJ qui repointerait sur la VM de prod.
rem ============================================================
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Jouer-en-local.ps1"
