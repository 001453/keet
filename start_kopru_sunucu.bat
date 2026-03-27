@echo off
chcp 65001 >nul
title Keet — Kopru sunucusu (test / yerel)
cd /d "%~dp0"

if exist kopru_ayarlari.bat call kopru_ayarlari.bat
if not defined BRIDGE_SECRET (
  set "BRIDGE_SECRET=yerel-test-parola"
  echo [!] BRIDGE_SECRET yok, yerel-test-parola kullaniliyor. kopru_ayarlari.bat olusturman onerilir.
)

if not defined PORT set "PORT=8080"

echo.
echo Kopru bu PC'de: http://127.0.0.1:%PORT%
echo Saglik: http://127.0.0.1:%PORT%/health
echo Ajan icin kopru_ayarlari.bat ornegi:
echo   set KEET_BRIDGE_URL=http://127.0.0.1:%PORT%
echo   set BRIDGE_SECRET=%BRIDGE_SECRET%
echo.

python -c "import flask" 2>nul
if errorlevel 1 (
  echo Flask yukleniyor...
  pip install -r requirements-bridge.txt -q
)

python keet_bridge_server.py
if errorlevel 1 (
  echo.
  pause
)
