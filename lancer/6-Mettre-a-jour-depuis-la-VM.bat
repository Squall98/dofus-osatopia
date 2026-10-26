@echo off
title Alteria - export VM vers local
rem Rapatrie les sources serveur + client, le bundle client (D:\OneAir-Local) et le dernier dump de la prod. Lecture seule sur la VM.
"C:\Program Files\Git\bin\bash.exe" "D:/Dofus Osatopia/serveur-alteria/exporter-vm.sh"
if errorlevel 1 ( echo. & echo !! Une etape a echoue, voir au-dessus. & pause & exit /b 1 )
timeout /t 3 >nul
