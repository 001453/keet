#!/usr/bin/env bash
# KEET_BRIDGE_URL ve BRIDGE_SECRET ortam değişkenleri gerekli.
set -euo pipefail
cd "$(dirname "$0")"

if command -v python3 >/dev/null 2>&1; then
  exec python3 keet_local_agent.py "$@"
fi
if command -v python >/dev/null 2>&1; then
  exec python keet_local_agent.py "$@"
fi
echo "python3 bulunamadı." >&2
exit 1
