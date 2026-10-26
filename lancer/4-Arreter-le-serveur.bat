@echo off
title Alterya - arreter le serveur local
call "%~dp0_projet.bat"
cd /d "%PROJ%"
docker compose stop
echo Serveur arrete (%PROJ%).
if errorlevel 1 ( echo. & echo !! Une etape a echoue, voir au-dessus. & pause & exit /b 1 )
timeout /t 3 >nul
