#!/bin/sh
# Restart the helper only if no transfer is running. Usage: ./restart.sh [extra run.py args]
cd "$(dirname "$0")" || exit 1
python3 - <<'P' || exit 2
import urllib.request, re, json, sys
try:
    h = urllib.request.urlopen("http://127.0.0.1:8765/", timeout=5).read().decode()
    tok = re.search(r'\bT\s*=\s*"([^"]+)"', h).group(1)
    r = urllib.request.Request("http://127.0.0.1:8765/api/jobs", headers={"X-Token": tok})
    busy = [j["name"] for j in json.loads(urllib.request.urlopen(r, timeout=5).read())["jobs"] if j["status"] in ("queued", "running")]
except Exception:
    busy = []
if busy:
    print("NOT restarting: a transfer is running (%s)" % ", ".join(busy)); sys.exit(1)
P
pkill -f 'python3 run.py --no-browser'; sleep 1
LOG="${PS5H_LOG:-/tmp/ps5-helper.log}"
nohup python3 run.py --no-browser "$@" > "$LOG" 2>&1 &
sleep 2; curl -s -o /dev/null -w "helper %{http_code}\n" http://127.0.0.1:8765/
