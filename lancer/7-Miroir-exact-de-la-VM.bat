@echo off
title Alteria - miroir exact de la VM en local
echo Ce script REMPLACE le local par une copie fidele de la production :
echo   sources serveur + client, client de test D:\OneAir-Local, base de donnees, image recompilee.
echo Docker Desktop doit tourner. Compter 10 a 20 minutes.
echo.
pause
"C:\Program Files\Git\bin\bash.exe" "D:/Dofus Osatopia/serveur-alteria/miroir-exact-vm.sh"
if errorlevel 1 ( echo. & echo !! Une etape a echoue, voir au-dessus. & pause & exit /b 1 )
timeout /t 3 >nul
