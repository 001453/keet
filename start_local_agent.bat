@echo off
chcp 65001 >nul
title Keet — Kopru Ajanı (sunucu → Keet)
cd /d "%~dp0"

if exist kopru_ayarlari.bat (
  call kopru_ayarlari.bat
) else (
  echo [X] kopru_ayarlari.bat bulunamadi.
  echo     kopru_ayarlari_ORNEK.bat dosyasini kopyala, adini kopru_ayarlari.bat yap, duzenle.
  echo.
  pause
  exit /b 1
)

if not defined KEET_BRIDGE_URL (
  echo [X] KEET_BRIDGE_URL bos. kopru_ayarlari.bat icinde ayarla.
  pause
  exit /b 1
)
if not defined BRIDGE_SECRET (
  echo [X] BRIDGE_SECRET bos. kopru_ayarlari.bat icinde ayarla.
  pause
  exit /b 1
)

echo.
echo Keet acik ve "Tether USDT Hub ^| News ^& Analysis" grubu gorunur olsun.
echo Kopru: %KEET_BRIDGE_URL%
echo.
python keet_local_agent.py
if errorlevel 1 (
  echo.
  pause
)
