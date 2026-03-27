#!/usr/bin/env python3
# keet_bridge_server.py — Bulutta RSS/X toplar, kuyruk tutar; Keet yazımı bilgisayarındaki ajan yapar.
# Keet uygulamasının resmi HTTP API'si yok; bu mimari otomatik "gruba düşme" için pratik çözümdür.
#
# Kurulum (ör. Railway / Render / VPS):
#   export BRIDGE_SECRET="uzun-rastgele-parola"
#   export KEET_BOT_SENT_LOG="/data/posted_urls.json"   # kalıcı disk önerilir
#   export BRIDGE_STATE_PATH="/data/bridge_state.json"
#   pip install -r requirements-bridge.txt
#   gunicorn -w 1 -t 120 -b 0.0.0.0:$PORT keet_bridge_server:app
#
# Windows’ta deneme: set BRIDGE_SECRET=test && python keet_bridge_server.py

from __future__ import annotations

import json
import os
import sys
import threading
import time

# Yalnızca onaylanan (Keet’e giden) linkler — kuyruk ayrı dosyada
os.environ.setdefault(
    "KEET_BOT_SENT_LOG",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "posted_urls.json"),
)

from flask import Flask, abort, jsonify, request

import keet_bot as kb

SECRET = os.environ.get("BRIDGE_SECRET", "").strip()
STATE_PATH = os.environ.get(
    "BRIDGE_STATE_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridge_state.json"),
)

app = Flask(__name__)
_lock = threading.Lock()
_pending: list = []


def _load_disk():
    global _pending
    if not os.path.isfile(STATE_PATH):
        _pending = []
        return
    try:
        with open(STATE_PATH, encoding="utf-8") as f:
            data = json.load(f)
        _pending = data.get("pending") or []
    except Exception as e:
        kb.log("BRIDGE_STATE", f"Yükleme hatası: {e}", kb.Y)
        _pending = []


def _persist():
    tmp = STATE_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"pending": _pending}, f, ensure_ascii=False, indent=0)
    os.replace(tmp, STATE_PATH)


def _refill():
    """Kuyruğa yeni öğe ekle (zaten gönderilmiş veya kuyrukta olanlar hariç)."""
    global _pending
    with _lock:
        queued = {p["link"].strip() for p in _pending}
    try:
        new = kb.fetch_all(extra_exclude=queued)
    except Exception as e:
        kb.log("BRIDGE_FETCH", str(e), kb.E)
        return
    added = 0
    cap = kb.CONFIG["max_per_cycle"]
    with _lock:
        q = {p["link"].strip() for p in _pending}
        for it in new:
            if added >= cap:
                break
            lk = it["link"].strip()
            if lk in q:
                continue
            _pending.append(it)
            q.add(lk)
            added += 1
        if added:
            _persist()
    if added:
        kb.log("BRIDGE", f"Kuyruğa {added} öğe eklendi.", kb.G)


def _refill_loop():
    """İlk tur hemen tarama yapar; sonra CONFIG aralığında tekrarlar."""
    while True:
        try:
            _refill()
        except Exception as e:
            kb.log("BRIDGE_LOOP", str(e), kb.E)
        delay = max(60, int(kb.CONFIG["interval_minutes"]) * 60)
        time.sleep(delay)


def _require_auth() -> None:
    auth = request.headers.get("Authorization", "")
    want = f"Bearer {SECRET}"
    if auth != want:
        abort(401)


@app.route("/health")
def health():
    return jsonify({"ok": True})


@app.route("/v1/next", methods=["GET"])
def v1_next():
    _require_auth()
    with _lock:
        if not _pending:
            return jsonify({"message": None, "link": None})
        item = _pending.pop(0)
        _persist()
    text = kb.format_msg(item)
    return jsonify({"message": text, "link": item.get("link", "")})


@app.route("/v1/ack", methods=["POST"])
def v1_ack():
    _require_auth()
    body = request.get_json(force=True, silent=True) or {}
    link = (body.get("link") or "").strip()
    if not link:
        return jsonify({"ok": False, "error": "link gerekli"}), 400
    kb.sent_urls.add(link)
    kb.save_sent(kb.sent_urls)
    kb.log("BRIDGE_ACK", link[:80], kb.G)
    return jsonify({"ok": True})


def _start():
    if not SECRET:
        print("Hata: BRIDGE_SECRET ortam değişkenini ayarla.", file=sys.stderr)
        sys.exit(1)
    _load_disk()
    threading.Thread(target=_refill_loop, daemon=True).start()


_start()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    kb.log("BRIDGE", f"Dinleniyor 0.0.0.0:{port}", kb.G)
    app.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)
