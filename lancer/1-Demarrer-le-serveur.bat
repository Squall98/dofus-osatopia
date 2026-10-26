@echo off
title Alterya - demarrer le serveur local
call "%~dp0_projet.bat"
cd /d "%PROJ%"
echo == Serveur : %PROJ%
echo == Demarrage de la pile Docker...
docker compose up -d
if errorlevel 1 ( echo !! Docker ne repond pas : lance Docker Desktop puis relance ce script. & pause & exit /b 1 )
echo.
echo == Attente du World (peut prendre 1 a 3 minutes)...
"C:\Program Files\Git\bin\bash.exe" ./scripts/retest.sh
echo.
echo Serveur pret. Lance ensuite 2-Jouer.bat
if errorlevel 1 ( echo. & echo !! Une etape a echoue, voir au-dessus. & pause & exit /b 1 )
timeout /t 3 >nul
