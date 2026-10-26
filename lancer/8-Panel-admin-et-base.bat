@echo off
title Alteria - panel admin local
rem Le site local sert la meme chose que la prod : panel admin, et DBGate (navigateur de base) derriere la session admin.
rem Connexion : ton compte administrateur du SITE (le meme qu'en prod, la base vient de la VM).
start "" "http://localhost/admin"
start "" "http://localhost/dbgate/"
