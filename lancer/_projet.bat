@echo off
rem Trouve le dossier du projet (le parent de \lancer) et choisit l'installation :
rem le depot \alterya une fois sa configuration locale creee, sinon l'ancienne.
rem Aucun chemin en dur : marche quel que soit l'emplacement du dossier.
for %%I in ("%~dp0..") do set "RACINE=%%~fI"
if exist "%RACINE%\alterya\.env" (
  set "PROJ=%RACINE%\alterya"
) else (
  set "PROJ=%RACINE%\serveur-alteria\oneair"
)
set "CLIENT=D:\OneAir-Local"
