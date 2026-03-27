#!/usr/bin/env python3
# keet_local_agent.py — Bilgisayarında Keet açıkken köprüden gelen mesajları gruba yazar.
#
# Ortam:
#   KEET_BRIDGE_URL  — örn. https://senin-app.railway.app  (sonunda / olmasın)
#   BRIDGE_SECRET    — sunucudaki ile aynı BRIDGE_SECRET
#
# Çalıştır: Keet açık + doğru grup görünürken
#   python keet_local_agent.py

from __future__ import annotations

import os
import sys
import time

import requests

import keet_bot as kb

BRIDGE = os.environ.get("KEET_BRIDGE_URL", "").strip().rstrip("/")
SECRET = os.environ.get("BRIDGE_SECRET", "").strip()

if not BRIDGE or not SECRET:
    print("KEET_BRIDGE_URL ve BRIDGE_SECRET ortam değişkenlerini ayarla.", file=sys.stderr)
    sys.exit(1)

HEADERS = {"Authorization": f"Bearer {SECRET}"}


def main() -> None:
    kb.log("AGENT", f"Köprü: {BRIDGE}", kb.G)
    print(
        f"{kb.Y}Keet açık ve '{kb.CONFIG['keet_group_name']}' grubu görünür olsun.{kb.R}\n"
    )
    idle = 25

    while True:
        try:
            r = requests.get(f"{BRIDGE}/v1/next", headers=HEADERS, timeout=90)
            if r.status_code == 401:
                kb.log("AGENT", "Yetki hatası — BRIDGE_SECRET eşleşmiyor.", kb.E)
                time.sleep(60)
                continue
            r.raise_for_status()
            data = r.json()
            msg = data.get("message")
            link = (data.get("link") or "").strip()

            if not msg:
                time.sleep(idle)
                continue

            kb.log("AGENT", "Keet'e gönderiliyor…", kb.C)
            if kb.send_to_keet(msg):
                try:
                    requests.post(
                        f"{BRIDGE}/v1/ack",
                        headers=HEADERS,
                        json={"link": link},
                        timeout=30,
                    )
                except Exception as e:
                    kb.log("AGENT", f"ACK iletilemedi (mesaj Keet'te olabilir): {e}", kb.Y)
                kb.log("AGENT", "Tamam ✔", kb.G)
            else:
                kb.log("AGENT", "Keet gönderimi başarısız; bu içerik tekrar RSS'ten gelebilir.", kb.Y)

            time.sleep(max(2, kb.CONFIG["delay_between_msgs"]))

        except KeyboardInterrupt:
            kb.log("AGENT", "Durduruldu.", kb.Y)
            break
        except Exception as e:
            kb.log("AGENT_ERR", str(e), kb.E)
            time.sleep(45)


if __name__ == "__main__":
    main()
