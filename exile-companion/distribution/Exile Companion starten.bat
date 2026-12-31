@echo off
title Exile Companion
cd /d "%~dp0"
where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo Node.js wurde nicht gefunden.
  echo Bitte Node.js 22.13 oder neuer von https://nodejs.org installieren ^(die LTS-Version genuegt^)
  echo und diese Datei danach erneut starten.
  echo.
  pause
  exit /b 1
)
node start.mjs
if errorlevel 1 pause
