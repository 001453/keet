#!/usr/bin/env python3
# cloud_live.py — Sunucuda çalışır: aynı RSS/X kaynakları → Discord ve/veya Telegram.
# Keet masaüstü uygulaması gerekmez; Keet grubuna otomatik post için resmi API yok,
# bu yüzden içeriği kanala düşürmek için webhook kullanılır (gruptakiler yönlendirme ile izleyebilir).

"""
Ortam değişkenleri (Railway, Render, Fly.io, VPS):

  DISCORD_WEBHOOK_URL   — Discord kanal webhook URL'i (isteğe bağlı)
  TELEGRAM_BOT_TOKEN    — @BotFather'dan token (isteğe bağlı)
  TELEGRAM_CHAT_ID      — Hedef sohbet/kanal ID (isteğe bağlı)

En az biri tanımlı olmalı. İkisi de varsa her iki kanala da gider (birinde hata olursa
yine de diğeri başarılıysa öğe "gönderilmiş" sayılır).

  KEET_BOT_SENT_LOG     — Gönderilen URL log dosyası (varsayılan: sent_urls_cloud.json)

Çalıştırma:
  pip install -r requirements-cloud.txt
  python cloud_live.py              # her N dakikada döngü (keet_bot CONFIG interval)
  python cloud_live.py --interval 30
  python cloud_live.py --once       # tek döngü (cron ile uyumlu)
"""

from __future__ import annotations

import argparse
import os
import sys
import time

if "KEET_BOT_SENT_LOG" not in os.environ:
    _root = os.path.dirname(os.path.abspath(__file__))
    os.environ["KEET_BOT_SENT_LOG"] = os.path.join(_root, "sent_urls_cloud.json")

import requests

import keet_bot as kb


def _discord(msg: str) -> bool:
    url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not url:
        return False
    chunk = msg[:1900]
    try:
        r = requests.post(url, json={"content": chunk}, timeout=30)
        return 200 <= r.status_code < 300
    except Exception as e:
        kb.log("DISCORD_ERR", str(e), kb.E)
        return False


def _telegram(msg: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat:
        return False
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={
                "chat_id": chat,
                "text": msg[:4000],
                "disable_web_page_preview": False,
            },
            timeout=45,
        )
        data = r.json() if r.content else {}
        if not (r.ok and data.get("ok")):
            kb.log("TG_ERR", (data.get("description") or r.text)[:300], kb.E)
            return False
        return True
    except Exception as e:
        kb.log("TG_ERR", str(e), kb.E)
        return False


def send_cloud(msg: str) -> bool:
    targets = []
    if os.environ.get("DISCORD_WEBHOOK_URL", "").strip():
        targets.append("discord")
    if os.environ.get("TELEGRAM_BOT_TOKEN", "").strip() and os.environ.get(
        "TELEGRAM_CHAT_ID", ""
    ).strip():
        targets.append("telegram")
    if not targets:
        kb.log(
            "CONFIG",
            "DISCORD_WEBHOOK_URL veya TELEGRAM_BOT_TOKEN+TELEGRAM_CHAT_ID gerekli.",
            kb.E,
        )
        return False

    ok_any = False
    if "discord" in targets:
        ok_any = _discord(msg) or ok_any
    if "telegram" in targets:
        ok_any = _telegram(msg) or ok_any
    return ok_any


def main() -> None:
    ap = argparse.ArgumentParser(description="Tether özetleri → Discord/Telegram (bulut)")
    ap.add_argument(
        "--interval",
        type=int,
        default=None,
        metavar="N",
        help="Döngü aralığı (dakika); varsayılan keet_bot CONFIG",
    )
    ap.add_argument(
        "--once",
        action="store_true",
        help="Tek döngü çalıştır ve çık (ör. sistem cron)",
    )
    args = ap.parse_args()

    interval = args.interval
    if interval is not None:
        kb.CONFIG["interval_minutes"] = max(10, interval)
    interval = kb.CONFIG["interval_minutes"]

    kb.log(
        "CLOUD",
        f"Bulut gönderici | log={kb.CONFIG['sent_log']} | aralık={interval} dk",
        kb.G,
    )

    while True:
        kb.run_cycle_with_sender(send_cloud)
        if args.once:
            break
        kb.log("WAIT", f"{interval} dakika sonra tekrar.", kb.C)
        time.sleep(interval * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
