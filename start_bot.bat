@echo off
chcp 65001 >nul
title Keet — Tam yerel bot (RSS bu PC)
cd /d "%~dp0"
echo.
echo [ Tam yerel bot ]  RSS bu bilgisayarda toplanir, mesaj dogrudan Keet'e gider.
echo Keet acik ve "Tether USDT Hub ^| News ^& Analysis" grubunda oldugundan emin ol.
echo.
python keet_bot.py --yes
if errorlevel 1 (
  echo.
  pause
)
