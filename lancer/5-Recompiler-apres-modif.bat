@echo off
title Alterya - recompiler le serveur
call "%~dp0_projet.bat"
cd /d "%PROJ%"
echo == Compilation (c'est "auth" qui porte l'image ; "build world" ne fait rien)
docker compose build auth web
if errorlevel 1 ( echo !! Compilation en echec, voir au-dessus. & pause & exit /b 1 )
docker compose up -d --no-deps --force-recreate web world
echo == Relance du World
"C:\Program Files\Git\bin\bash.exe" ./scripts/retest.sh
if errorlevel 1 ( echo. & echo !! Une etape a echoue, voir au-dessus. & pause & exit /b 1 )
timeout /t 3 >nul
