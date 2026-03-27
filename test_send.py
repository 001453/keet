#!/usr/bin/env python3
# test_send.py — Tek test mesajı gönder (bot çalışmadan önce dene)
# Çalıştır: python test_send.py

import os
import pyautogui, time, platform, subprocess

MSG_BOX_Y_RATIO = 0.90   # ← calibrate.py'den aldığın değeri buraya yaz

print("""
╔══════════════════════════════════════════════╗
║         KEET BOT — TEST GÖNDERIMI           ║
╚══════════════════════════════════════════════╝

1. Keet'i aç, grubuna gir
2. Mesaj kutusu görünür olsun
3. Bu pencereye dön, ENTER'a bas
4. 3 saniye içinde Keet penceresine geç
5. Test mesajı otomatik yazılıp gönderilecek
""")

input("Hazır? ENTER'a bas…\n> ")

print("3 saniye sonra başlıyor…")
for i in [3,2,1]:
    print(f"  {i}…"); time.sleep(1)

# Mesaj kutusu konumu
sw, sh = pyautogui.size()
cx = sw // 2
cy = int(sh * MSG_BOX_Y_RATIO)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

# Tıkla
pyautogui.click(cx, cy)
time.sleep(0.5)

# Test mesajını yapıştır (clipboard)
test_msg = "🤖 KEET BOT — Test mesajı | Bu mesaj otomatik gönderildi. #TetherBot"

sys_name = platform.system()
if sys_name == "Windows":
    import tkinter as tk
    root = tk.Tk(); root.withdraw()
    root.clipboard_clear(); root.clipboard_append(test_msg); root.update()
    pyautogui.hotkey("ctrl","v")
    root.after(300, root.destroy); root.mainloop()
elif sys_name == "Darwin":
    p = subprocess.Popen(
        "pbcopy",
        env={**os.environ, "LANG": "en_US.UTF-8"},
        stdin=subprocess.PIPE,
    )
    p.communicate(test_msg.encode("utf-8"))
    pyautogui.hotkey("cmd", "v")
else:
    p = subprocess.Popen(["xclip","-selection","clipboard"], stdin=subprocess.PIPE)
    p.communicate(test_msg.encode()); pyautogui.hotkey("ctrl","v")

time.sleep(0.4)
pyautogui.press("enter")

print("\n✔ Test mesajı gönderildi!")
print("  Keet grubunda göründü mü? Evet ise bot kullanıma hazır.")
print("  Hayır ise calibrate.py ile msg_box_y_ratio değerini güncelle.\n")
