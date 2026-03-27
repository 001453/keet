#!/usr/bin/env bash
# macOS / Linux: Keet açıkken botu onaysız başlatır.
set -euo pipefail
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
  exec python3 keet_bot.py --yes "$@"
fi
if command -v python >/dev/null 2>&1; then
  exec python keet_bot.py --yes "$@"
fi
echo "python3 bulunamadı. Kur: https://python.org veya brew install python" >&2
exit 1
