"""A rolling list of which recipes have been seen working on a real console, kept in ~/.ps5-recomp-helper/tested.json.

A recipe is recorded when the helper reads the console and finds it really set up (every check passed), or when a send
for it finishes and the files verify. Nothing here is sent anywhere. Entries keep the first and last time they were seen."""
import json, os, re, threading, time
from .ps5 import HOME

FILE = os.path.join(HOME, "tested.json")
_lock = threading.Lock()


def load():
    try:
        with open(FILE, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _cfg(key):
    try:
        with open(os.path.join(HOME, "config.json"), encoding="utf-8") as f:
            return str(json.load(f).get(key, ""))[:30]
    except (OSError, ValueError):
        return ""


def model():
    """The console model the user picked (the helper cannot read it from the console)."""
    return _cfg("model")


def detect_firmware(con):
    """The firmware version from what the console's own tools wrote to their logs (read only), as '14.42', or ''.
    Sources: ShadowMount+'s debug log ('FW: 14.42') and kstuff's log ('fwver=0x1442')."""
    import re
    for path, rx in (("/data/shadowmount/debug.log", r"FW: (\d{1,2}\.\d{2})"), ("/data/shadowmount/debug.log.1", r"FW: (\d{1,2}\.\d{2})"),
                     ("/data/kstuff_p3.log", r"fwver=0x([0-9a-f]{3,4})\b")):
        try:
            txt = bytes(con.read_remote(path, 0, 80000)).decode("utf8", "ignore")
        except Exception:
            continue
        m = re.findall(rx, txt)
        if m:
            v = m[-1]
            return v if "." in v else "%d.%s" % (int(v[:-2], 16), v[-2:])
    return ""


def firmware():
    """The console firmware the user entered in the Compatibility page (the helper cannot read it from the console)."""
    try:
        with open(os.path.join(HOME, "config.json"), encoding="utf-8") as f:
            return str(json.load(f).get("firmware", ""))[:20]
    except (OSError, ValueError):
        return ""


def record(gid, how, detail="", file=None):
    """how: 'setup' (all checks pass on the console) or 'sent' (a send finished and verified). file: what was sent, if known."""
    now = time.strftime("%Y-%m-%d %H:%M")
    with _lock:
        d = load()
        e = d.get(gid) or {"first": now}
        e.update(last=now, how=how, detail=detail[:120], fw=firmware() or e.get("fw", ""), model=model() or e.get("model", ""))
        if file:
            files = [f for f in e.get("files", []) if f.get("name") != file.get("name")]
            e["files"] = ([dict(file, at=now, fw=firmware())] + files)[:6]
        d[gid] = e
        os.makedirs(HOME, exist_ok=True)
        tmp = FILE + ".part"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1, sort_keys=True)
        os.replace(tmp, FILE)
    return e


def set_result(gid, result, notes=""):
    """The user's own verdict after trying the game: '' (not tried), 'plays' or 'problems'."""
    if result not in ("", "plays", "problems"):
        return None
    with _lock:
        d = load()
        e = d.get(gid)
        if e is None:
            return None
        e["result"], e["notes"] = result, notes[:300]
        tmp = FILE + ".part"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=1, sort_keys=True)
        os.replace(tmp, FILE)
        return e


def report(gid, title, version):
    """A shareable report for one recipe, with no address, path, file name or account in it."""
    e = load().get(gid)
    if not e:
        return None
    f = (e.get("files") or [{}])[0]
    ext = os.path.splitext(f.get("name", ""))[1].lower().lstrip(".")
    kind = f.get("kind", "")
    if not re.fullmatch(r"[a-z0-9]{1,6}", ext):  # names like "Game (v02.00)" have no real extension
        ext = ""
    fmt = "folder" if f.get("name") and not ext else ext
    out = {"recipe": gid, "title": title, "result": e.get("result") or "setup-verified", "firmware": e.get("fw") or firmware(), "console": e.get("model") or model(), "helper": version,
           "date": e.get("last", "")[:10]}
    if f:
        out["file"] = {"kind": kind, "format": fmt, "id": f.get("id", ""), "size_gb": round((f.get("size") or 0) / 1e9, 1)}
    if e.get("notes"):
        out["notes"] = e["notes"]
    return out


def community(dirpath):
    """{recipe: {'count': n, 'plays': n, 'problems': n, 'firmware': [..], 'formats': [..]}} from the shipped reports folder."""
    out = {}
    try:
        names = sorted(os.listdir(dirpath))
    except OSError:
        return out
    for n in names:
        if not n.endswith(".json"):
            continue
        try:
            with open(os.path.join(dirpath, n), encoding="utf-8") as f:
                r = json.load(f)
            gid = str(r["recipe"])
        except (OSError, ValueError, KeyError, TypeError):
            continue
        c = out.setdefault(gid, {"count": 0, "plays": 0, "problems": 0, "firmware": [], "formats": []})
        c["count"] += 1
        res = r.get("result")
        c["plays"] += res == "plays"
        c["problems"] += res == "problems"
        if res == "plays":
            c.setdefault("plays_on", []).append([str(r.get("firmware", ""))[:20], str(r.get("console", ""))[:30]])
        c.setdefault("reports", []).append({"result": str(res or "")[:16], "firmware": str(r.get("firmware", ""))[:20], "console": str(r.get("console", ""))[:30], "date": str(r.get("date", ""))[:10],
                                            "format": (str(r["file"].get("format", ""))[:12] if isinstance(r.get("file"), dict) else ""), "note": str(r.get("notes", ""))[:200]})
        fw = str(r.get("firmware", ""))[:20]
        if fw and fw not in c["firmware"]:
            c["firmware"].append(fw)
        fm = r.get("file", {}).get("format") if isinstance(r.get("file"), dict) else ""
        if fm and fm not in c["formats"]:
            c["formats"].append(str(fm)[:12])
    return out
