#!/usr/bin/env python3
import os, sys
for _s in (sys.stdout, sys.stderr):  # a Windows console can be cp1252: never crash on a game name
    try:
        _s.reconfigure(errors="replace")
    except Exception:
        pass
if sys.version_info < (3, 10):
    raise SystemExit("PS5 Recomp Helper needs Python 3.10 or newer: https://www.python.org/downloads/")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if "--offline" in sys.argv:
    os.environ["PS5H_OFFLINE"] = "1"
from ps5helper.server import main
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "scan":
        from ps5helper.scan import main as scan_main
        raise SystemExit(scan_main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == "doctor":
        from ps5helper.doctor import main as doctor_main
        raise SystemExit(doctor_main(sys.argv[2:]))
    if len(sys.argv) > 1 and sys.argv[1] == "tested":
        from ps5helper import tested
        from ps5helper.games import BY_ID, GAMES
        t = tested.load()
        print("Seen working on your PS5: %d of %d recipes\n" % (len([g for g in t if g in BY_ID]), len(GAMES)))
        for gid, e in sorted(t.items(), key=lambda x: x[1]["last"], reverse=True):
            print("  %-32s %s  (first %s, %s)" % (BY_ID[gid]["name"][:32] if gid in BY_ID else gid, e["last"], e["first"], e["how"]))
        raise SystemExit(0)
    main(open_browser="--no-browser" not in sys.argv)
