"""Read-only inventory of a PS5: which homebrew apps are on it, and how far each game with a recipe is set up. Never writes to the console."""
import json, os, sys

from . import catalog, games, status as status_mod
from .ps5 import Console, FTPError, HOMEBREW_ROOTS, HOME, discover


def _config():
    try:
        with open(os.path.join(HOME, "config.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def apps_on(con):
    """[(root, title_id)] for every app folder on every drive the store installs to."""
    found = []
    for root in HOMEBREW_ROOTS:
        try:
            entries = list(con.ftp.mlsd(root))
        except Exception:
            continue
        for name, fa in entries:
            if fa.get("type") == "dir" and name not in (".", ".."):
                found.append((root, name))
    return found


def scan(con):
    out = []
    for root, tid in apps_on(con):
        e = catalog.get(tid)
        row = {"title": tid, "name": e["name"] if e else tid, "where": root, "in_store": bool(e), "console": e["console"] if e else ""}
        g = games.BY_TITLE.get(tid) if hasattr(games, "BY_TITLE") else next((x for x in games.GAMES if x["title"] == tid), None)
        if g:
            try:
                r = status_mod.probe(con, g, root + "/" + tid)
                row["setup"] = {"installed": r["installed"], "total": r["total"], "items": [{"label": i["label"], "state": i["state"]} for i in r["items"]]}
                if r.get("notes"):
                    row["notes"] = r["notes"]
            except Exception as ex:
                row["setup_error"] = str(ex)[:120]
        out.append(row)
    return out


def main(argv):
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    cfg = _config()
    ip = args[0] if args else cfg.get("ip", "")
    if not ip:
        found = discover(())
        ip = found["ip"] if found else ""
    if not ip:
        print("No PS5 found on this network. Pass its address: python3 run.py scan 192.168.1.50")
        return 1
    port = int(cfg.get("port", 2121)) if not args or ip == cfg.get("ip") else 2121
    user = cfg.get("user") if ip == cfg.get("ip") else "anonymous"
    pw = cfg.get("password") if ip == cfg.get("ip") else "anonymous@"
    try:
        con = Console(ip, port, user or "anonymous", pw or "anonymous@").connect()
    except FTPError as e:
        print(e)
        return 1
    try:
        rows = scan(con)
    finally:
        con.close()
    if as_json:
        print(json.dumps(rows, indent=1))
        return 0
    print("%d apps on %s\n" % (len(rows), ip))
    for r in rows:
        line = "%-10s %-40s %s" % (r["title"], r["name"][:40], r["where"])
        s = r.get("setup")
        if s:
            line += "   set up %d/%d" % (s["installed"], s["total"])
        elif not r["in_store"]:
            line += "   (not in RecompStore)"
        print(line)
        for n in r.get("notes", []):
            print("           the game says: " + n)
    return 0
