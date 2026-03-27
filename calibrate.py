#!/usr/bin/env python3
# calibrate.py — Keet'teki mesaj kutusunun koordinatlarını bul
# Çalıştır: python calibrate.py
# Sonra keet_bot.py içinde msg_box_y_ratio değerini güncelle

import pyautogui
import time

print("""
╔══════════════════════════════════════════════╗
║    KEET MESAJ KUTUSU KALİBRASYONU           ║
╚══════════════════════════════════════════════╝

Bu script Keet'teki mesaj kutusunun tam konumunu bulmanı sağlar.

macOS: Terminal (veya kullandığın Python) için
  Sistem Ayarları → Gizlilik ve Güvenlik → Erişilebilirlik — izin ver.
  Tıklama kayıyorsa Ekran ölçeklendirmesini kontrol et; gerekirse calibrate'ı tekrarla.

ADIMLAR:
  1. Keet'i aç, grubuna gir
  2. Bu pencereye dön
  3. ENTER'a bas
  4. 5 saniye içinde fareyi Keet'in MESAJ KUTUSUNA götür
  5. Koordinatlar ekrana yazılacak
""")

input("Hazır mısın? ENTER'a bas…\n> ")

print("\n5 saniye sonra fare konumunu okuyorum…")
for i in range(5, 0, -1):
    print(f"  {i}…")
    time.sleep(1)

x, y = pyautogui.position()
sw, sh = pyautogui.size()
ratio = y / sh

print(f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Fare konumu  : X={x}, Y={y}
  Ekran boyutu : {sw}x{sh}
  Y oranı      : {ratio:.3f}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

keet_bot.py dosyasında şu satırı güncelle:

  "msg_box_y_ratio": {ratio:.3f},

""")
