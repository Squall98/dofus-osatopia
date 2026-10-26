@echo off
title Cartographe Alterya
cd /d "%~dp0"
py cartographe.py 2>nul || python cartographe.py
pause
