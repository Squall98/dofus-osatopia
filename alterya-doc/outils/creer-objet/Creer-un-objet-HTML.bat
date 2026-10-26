@echo off
title Alteria - creer un objet (HTML)
cd /d "%~dp0"
python serveur-objets.py
if errorlevel 1 pause
