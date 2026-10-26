@echo off
title Alteria - recuperer le site de la VM
rem Le site public (React) est servi par caddy sur la VM, pas par le service Go : ce script le rapatrie et le sert en local sur http://localhost
"C:\Program Files\Git\bin\bash.exe" "D:/Dofus Osatopia/serveur-alteria/recuperer-site.sh"
if errorlevel 1 ( echo. & echo !! Une etape a echoue, voir au-dessus. & pause & exit /b 1 )
timeout /t 3 >nul
