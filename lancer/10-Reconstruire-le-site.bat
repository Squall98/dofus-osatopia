@echo off
title Alterya - reconstruire le site local
call "%~dp0_projet.bat"
cd /d "%PROJ%\client-web"
call npm run build
if errorlevel 1 ( echo !! Compilation du site en echec, voir au-dessus. & pause & exit /b 1 )
cd /d "%PROJ%"
rmdir /s /q spa 2>nul
xcopy /e /i /q client-web\dist spa >nul
docker compose up -d --no-deps --force-recreate caddy >nul
echo Site reconstruit : http://localhost (Ctrl+F5 dans le navigateur)
timeout /t 3 >nul
