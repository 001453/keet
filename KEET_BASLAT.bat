@echo off
chcp 65001 >nul
title Keet Tether — Baslat
cd /d "%~dp0"

:menu
cls
echo.
echo  ========================================
echo   KEET TETHER — Ne calistirilsin?
echo  ========================================
echo.
echo   [1] Tam yerel bot
echo       RSS bu bilgisayarda, mesaj dogrudan Keet^e ^(start_bot^)
echo.
echo   [2] Kopru ajanı
echo       Icerik sunucuda toplanir, mesaj bu PC^den Keet^e ^(Railway vs.^)
echo.
echo   [3] Kopru sunucusu ^(yerel test^)
echo       Bu PC'de port 8080 — Railway yerine deneme
echo.
echo   [4] Cikis
echo.
choice /c 1234 /n /m "  Secimin (1-4): "

if errorlevel 4 goto :eof
if errorlevel 3 goto kopru_srv
if errorlevel 2 goto kopru_agent
if errorlevel 1 goto tam_bot

:tam_bot
call start_bot.bat
goto menu

:kopru_agent
call start_local_agent.bat
goto menu

:kopru_srv
call start_kopru_sunucu.bat
goto menu
