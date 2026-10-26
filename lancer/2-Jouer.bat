@echo off
rem Lance le client de test sans laisser de fenetre ouverte.
call "%~dp0_projet.bat"
if exist "%CLIENT%\compte-local.txt" (
  powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%CLIENT%\Jouer-en-local.ps1"
) else (
  start "" powershell -NoProfile -ExecutionPolicy Bypass -File "%CLIENT%\Jouer-en-local.ps1"
)
exit
