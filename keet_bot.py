#!/usr/bin/env python3
# keet_bot.py — Tether İçerik Botu → Keet.io Otomatik Gönderim
# Gereksinimler: pip install pyautogui requests beautifulsoup4 schedule pillow lxml

import requests
import schedule
import time
import json
import os
import sys
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
import subprocess
import platform
import argparse

# ══════════════════════════════════════════════════════════════════════
# AYARLAR — Buradan özelleştir
# ══════════════════════════════════════════════════════════════════════
CONFIG = {
    "keet_group_name":    "Tether USDT Hub | News & Analysis",  # ← Keet'teki grup adın
    "interval_minutes":   30,              # ← Kaç dakikada bir (min 10)
    "max_per_cycle":      5,               # ← Her döngüde kaç mesaj
    "delay_between_msgs": 5,               # ← Mesajlar arası saniye
    "sent_log":           os.environ.get("KEET_BOT_SENT_LOG", "sent_urls.json"),
    "failsafe":           True,            # Fare sol-üst köşe = durdur
    "msg_box_y_ratio":    0.90,            # Mesaj kutusu Y oranı (ekranın %90'ı)
}

# Renkler
R="\033[0m"; G="\033[32m"; C="\033[36m"; Y="\033[33m"; E="\033[31m"; B="\033[1m"; D="\033[2m"
def log(tag, msg, col=C):
    print(f"{D}[{datetime.now().strftime('%H:%M:%S')}]{R} {col}{tag}{R} {msg}")

# ══════════════════════════════════════════════════════════════════════
# KAYNAKLAR
# ══════════════════════════════════════════════════════════════════════

RSS_SOURCES = [
    # Tether'in kendi kanalları
    {"name": "Tether Blog",      "url": "https://tether.to/en/feed/",                        "kw": ""},
    {"name": "Tether News",      "url": "https://tether.to/en/news/feed/",                   "kw": ""},
    # Büyük kripto medya — sadece Tether haberleri
    {"name": "CoinDesk",         "url": "https://www.coindesk.com/arc/outboundfeeds/rss/",   "kw": "tether"},
    {"name": "CoinTelegraph",    "url": "https://cointelegraph.com/rss",                      "kw": "tether"},
    {"name": "Decrypt",          "url": "https://decrypt.co/feed",                            "kw": "tether"},
    {"name": "The Block",        "url": "https://www.theblock.co/rss.xml",                    "kw": "tether"},
    {"name": "CryptoSlate",      "url": "https://cryptoslate.com/feed/",                      "kw": "tether"},
    {"name": "Bitcoin Magazine", "url": "https://bitcoinmagazine.com/.rss/full/",             "kw": "tether"},
    {"name": "Protos",           "url": "https://protos.com/feed/",                           "kw": "tether"},
]

# Twitter/X → Nitter RSS (API anahtarsız)
NITTER_INSTANCES = [
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
    "https://nitter.1d4.us",
    "https://nitter.kavin.rocks",
]
TWITTER_ACCOUNTS = [
    "Tether_to",       # Tether resmi
    "paoloardoino",    # CEO Paolo Ardoino
    "Bitfinex",        # Bitfinex (Tether'in kardeş şirketi)
    "tetherto",        # Alternatif hesap
]

# ══════════════════════════════════════════════════════════════════════
# GÖNDERİLENLERİ KAYDET
# ══════════════════════════════════════════════════════════════════════
def load_sent():
    try:
        with open(CONFIG["sent_log"]) as f:
            return set(json.load(f))
    except:
        return set()

def save_sent(sent):
    with open(CONFIG["sent_log"], "w") as f:
        json.dump(list(sent)[-1000:], f)

sent_urls = load_sent()

# ══════════════════════════════════════════════════════════════════════
# HTTP
# ══════════════════════════════════════════════════════════════════════
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; TetherBot/1.0)"}

def fetch_url(url, timeout=10):
    r = requests.get(url, headers=HEADERS, timeout=timeout)
    r.raise_for_status()
    return r.text

# ══════════════════════════════════════════════════════════════════════
# RSS PARSE
# ══════════════════════════════════════════════════════════════════════
def parse_rss(text, kw="", source=""):
    items = []
    try:
        soup = BeautifulSoup(text, "lxml-xml")
        for item in soup.find_all("item"):
            title = (item.find("title") or item.find("name"))
            link  = item.find("link") or item.find("guid")
            desc  = item.find("description") or item.find("summary")

            title = title.get_text(strip=True) if title else ""
            link  = link.get_text(strip=True)  if link  else ""
            desc  = BeautifulSoup(desc.get_text() if desc else "", "html.parser").get_text()[:400]

            if not title or not link: continue
            if kw and kw.lower() not in (title+desc).lower(): continue

            items.append({"title": title, "link": link, "desc": desc, "source": source})
    except Exception as e:
        log("PARSE_WARN", f"{source}: {e}", Y)
    return items

# ══════════════════════════════════════════════════════════════════════
# NITTER (Twitter/X RSS — API'siz)
# ══════════════════════════════════════════════════════════════════════
def fetch_twitter(account):
    for inst in NITTER_INSTANCES:
        try:
            xml = fetch_url(f"{inst}/{account}/rss", timeout=8)
            items = parse_rss(xml, kw="", source=f"@{account} / X")
            if items:
                log("TWITTER", f"@{account}: {len(items)} tweet ← {inst}", G)
                return items[:5]
        except Exception as e:
            continue
    log("TWITTER_SKIP", f"@{account}: tüm Nitter sunucuları yanıt vermedi", Y)
    return []

# ══════════════════════════════════════════════════════════════════════
# TÜM KAYNAKLARI ÇEK
# ══════════════════════════════════════════════════════════════════════
def fetch_all(extra_exclude=None):
    """extra_exclude: kuyrukta bekleyen linkler vb. (keet_bridge sunucusu için)."""
    global sent_urls
    extra_exclude = extra_exclude or set()
    all_items = []

    for src in RSS_SOURCES:
        try:
            xml   = fetch_url(src["url"])
            items = parse_rss(xml, src["kw"], src["name"])
            all_items.extend(items[:5])
            log("RSS", f"{src['name']}: {len(items)} öğe", G)
        except Exception as e:
            log("RSS_ERR", f"{src['name']}: {e}", E)
        time.sleep(0.4)

    for acc in TWITTER_ACCOUNTS:
        items = fetch_twitter(acc)
        all_items.extend(items)
        time.sleep(0.5)

    # Daha önce gönderilmişleri ve tekrarları çıkar
    seen = set()
    new  = []
    for it in all_items:
        key = it["link"].strip()
        if key not in sent_urls and key not in seen and key not in extra_exclude:
            seen.add(key)
            new.append(it)

    log("FETCH", f"Toplam {len(all_items)} öğe | {len(new)} yeni", C)
    return new

# ══════════════════════════════════════════════════════════════════════
# MESAJ FORMATI
# ══════════════════════════════════════════════════════════════════════
def format_msg(item):
    src   = item.get("source","")
    title = item["title"]
    link  = item["link"]
    desc  = (item.get("desc") or "").strip()
    ts    = datetime.now().strftime("%d.%m.%Y %H:%M")

    parts = [
        f"📡 TETHER BOT  |  {src}",
        "",
        f"📌 {title}",
    ]
    if desc and len(desc) > 40:
        parts += ["", f"💬 {desc[:250]}{'…' if len(desc)>250 else ''}"]
    parts += ["", f"🔗 {link}", "", f"⏰ {ts}  #Tether #USDT #P2P"]
    return "\n".join(parts)

# ══════════════════════════════════════════════════════════════════════
# KEET PENCERE YÖNETİMİ
# ══════════════════════════════════════════════════════════════════════
def focus_keet():
    """İşletim sistemine göre Keet penceresini öne al."""
    sys_name = platform.system()

    if sys_name == "Windows":
        try:
            import ctypes
            # EnumWindows ile Keet'i bul
            result = subprocess.run(
                ["powershell", "-Command",
                 "(Get-Process | Where-Object {$_.MainWindowTitle -like '*Keet*'}).MainWindowTitle"],
                capture_output=True, text=True, timeout=5
            )
            if "Keet" in result.stdout:
                subprocess.run(
                    ["powershell", "-Command",
                     "[System.Reflection.Assembly]::LoadWithPartialName('Microsoft.VisualBasic');"
                     "[Microsoft.VisualBasic.Interaction]::AppActivate('Keet')"],
                    capture_output=True, timeout=5
                )
                time.sleep(0.8)
                log("KEET", "Keet odaklandı (Windows)", G)
                return True
        except Exception as e:
            log("WIN_ERR", str(e), Y)

        # Alternatif: pygetwindow
        try:
            import pygetwindow as gw
            wins = gw.getWindowsWithTitle("Keet")
            if wins:
                wins[0].activate()
                time.sleep(0.8)
                return True
        except ImportError:
            pass

    elif sys_name == "Darwin":  # macOS
        try:
            subprocess.run(
                ["osascript", "-e", 'tell application "Keet" to activate'],
                timeout=5, check=True
            )
            time.sleep(0.8)
            log("KEET", "Keet odaklandı (macOS)", G)
            return True
        except:
            pass

    elif sys_name == "Linux":
        for cmd in [["wmctrl","-a","Keet"], ["xdotool","search","--name","Keet","windowactivate"]]:
            try:
                r = subprocess.run(cmd, capture_output=True, timeout=5)
                if r.returncode == 0:
                    time.sleep(0.8)
                    log("KEET", "Keet odaklandı (Linux)", G)
                    return True
            except:
                continue

    log("KEET_WARN", "Keet penceresi bulunamadı — pencereyi elle öne al!", Y)
    return False

# ══════════════════════════════════════════════════════════════════════
# MESAJ YAZ VE GÖNDER
# ══════════════════════════════════════════════════════════════════════
def send_to_keet(text):
    import pyautogui
    pyautogui.FAILSAFE = CONFIG["failsafe"]
    pyautogui.PAUSE    = 0.08

    try:
        # 1. Keet'i öne al
        focus_keet()
        time.sleep(0.6)

        # 2. Mesaj kutusuna tıkla
        sw, sh = pyautogui.size()
        cx = sw // 2
        cy = int(sh * CONFIG["msg_box_y_ratio"])
        pyautogui.click(cx, cy)
        time.sleep(0.5)

        # 3. Metni satır satır yaz
        #    Keet'te Shift+Enter = satır sonu, Enter = gönder
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if line:
                # Türkçe karakter sorunu için clipboard kullan
                _select_all_hotkey()
                _paste_text(line)
            if i < len(lines) - 1:
                pyautogui.hotkey("shift", "enter")
            time.sleep(0.06)

        time.sleep(0.3)
        pyautogui.press("enter")   # Gönder
        time.sleep(0.4)
        return True

    except pyautogui.FailSafeException:
        log("FAILSAFE", "Fare sol-üst köşeye gitti → bot durduruldu!", E)
        sys.exit(0)
    except Exception as e:
        log("SEND_ERR", str(e), E)
        return False

def _select_all_hotkey():
    """macOS'ta Tamamı Seç = Cmd+A; Windows/Linux = Ctrl+A."""
    import pyautogui

    mod = "command" if platform.system() == "Darwin" else "ctrl"
    pyautogui.hotkey(mod, "a")


def _paste_text(text):
    """Türkçe/Unicode karakterleri sorunsuz yapıştır (clipboard üzerinden)."""
    import pyautogui
    import subprocess, platform
    sys_name = platform.system()

    if sys_name == "Windows":
        import tkinter as tk
        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        pyautogui.hotkey("ctrl","v")
        root.after(200, root.destroy)
        root.mainloop()
    elif sys_name == "Darwin":
        proc = subprocess.Popen("pbcopy", env={"LANG":"en_US.UTF-8"}, stdin=subprocess.PIPE)
        proc.communicate(text.encode("utf-8"))
        pyautogui.hotkey("cmd","v")
    else:
        proc = subprocess.Popen(["xclip","-selection","clipboard"], stdin=subprocess.PIPE)
        proc.communicate(text.encode("utf-8"))
        pyautogui.hotkey("ctrl","v")

# ══════════════════════════════════════════════════════════════════════
# ANA DÖNGÜ
# ══════════════════════════════════════════════════════════════════════
def run_cycle_with_sender(send_fn):
    """send_fn(metin: str) -> bool başarılıysa True. (Keet veya bulut webhook.)"""
    global sent_urls
    log("CYCLE", "━"*50, B)
    log("CYCLE", f"Döngü başladı → {datetime.now().strftime('%d.%m.%Y %H:%M')}", B)

    items = fetch_all()
    if not items:
        log("SKIP", "Yeni içerik yok.", Y)
        return

    to_send = items[:CONFIG["max_per_cycle"]]
    ok = 0

    for item in to_send:
        msg = format_msg(item)
        log("SEND", f"→ {item['title'][:70]}…", C)

        if send_fn(msg):
            sent_urls.add(item["link"])
            ok += 1
            log("OK", f"Gönderildi ✔  ({ok}/{len(to_send)})", G)
        else:
            log("FAIL", "Gönderilemedi.", E)

        time.sleep(CONFIG["delay_between_msgs"])

    save_sent(sent_urls)
    log("DONE", f"Döngü bitti — {ok} mesaj gönderildi.", G)


def run_cycle():
    run_cycle_with_sender(send_to_keet)

# ══════════════════════════════════════════════════════════════════════
# BAŞLAT
# ══════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Tether içeriğini Keet grubuna otomatik gönderir.")
    ap.add_argument(
        "-y", "--yes",
        action="store_true",
        help="Onay sorusunu atla (Otomatik başlat / Görev Zamanlayıcı için)",
    )
    ap.add_argument(
        "--interval",
        type=int,
        metavar="N",
        help=f"Dakika cinsinden döngü aralığı (varsayılan: {CONFIG['interval_minutes']})",
    )
    args = ap.parse_args()

    if args.interval is not None:
        CONFIG["interval_minutes"] = max(10, args.interval)

    print(f"""
{B}{C}╔═══════════════════════════════════════════════════╗
║   KEET BOT — Tether Otomatik İçerik Gönderimi    ║
╚═══════════════════════════════════════════════════╝{R}

{Y}BAŞLAMADAN ÖNCE kontrol et:{R}
  ✔ Keet açık ve grubun görünüyor olsun
  ✔ Mesaj kutusu ekranda görünüyor olsun
  ✔ Fare sol-üst köşeye giderse bot DURDURULUr (güvenlik)

{G}Aktif Ayarlar:{R}
  Grup     : {CONFIG['keet_group_name']}
  Interval : her {CONFIG['interval_minutes']} dakikada bir
  Max mesaj: {CONFIG['max_per_cycle']} / döngü
  Kaynaklar: {len(RSS_SOURCES)} RSS + {len(TWITTER_ACCOUNTS)} Twitter hesabı
""")
    if not args.yes:
        input(f"  {Y}Hazır mısın? Keet açık ve grubundasın? ENTER'a bas…{R}\n  > ")

    log("START", "Başlatılıyor…", G)
    run_cycle()

    interval = CONFIG["interval_minutes"]
    schedule.every(interval).minutes.do(run_cycle)
    log("SCHED", f"Zamanlayıcı aktif — her {interval} dakikada bir çalışacak", G)

    next_run = datetime.now() + timedelta(minutes=interval)
    log("NEXT", f"Sonraki çalışma: {next_run.strftime('%H:%M')}", C)

    while True:
        schedule.run_pending()
        time.sleep(30)
