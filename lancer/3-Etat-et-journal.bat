@echo off
title Alterya - etat du serveur local
call "%~dp0_projet.bat"
cd /d "%PROJ%"
echo == Serveur : %PROJ%
docker compose ps
echo.
echo == Dernieres lignes du World (Ctrl+C pour quitter)
docker logs giny-world --tail 60 -f
