@echo off
title Alteria - creer un objet
cd /d "%~dp0"
python creer-objet-gui.py
if errorlevel 1 pause
