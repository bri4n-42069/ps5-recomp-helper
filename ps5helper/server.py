"""Local web UI + JSON API. Listens on 127.0.0.1 only; every request must carry the page's random token."""
import json, os, re, secrets, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from . import __version__
import io
from . import art, catalog
from .disc import identify, scan_for_isos, find_extras
from .engine import Queue
from . import status as status_mod
from . import tested
from .games import GAMES, BY_ID, match_disc, format_problem, extras_for, disc_matches, extras_of
from .ps5 import Console, FTPError, HOMEBREW_ROOTS, discover, load_config, probe, save_config
from .appinstall import choose_root

REPO = "bri4n-42069/ps5-recomp-helper"  # where community compatibility reports go
UI = os.path.join(os.path.dirname(__file__), "ui", "index.html")
HOME = os.path.expanduser("~")
SEARCH = [os.path.join(HOME, d) for d in ("Downloads", "Documents", "Desktop", "Games", "ISOs", "GOG Games", ".local/share/Steam/steamapps/common", ".steam/steam/steamapps/common", ".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common")] + ["/run/media/" + os.path.basename(HOME), "/mnt", os.path.join(HOME, "Library", "Application Support", "Steam", "steamapps", "common"),
    r"C:\Program Files (x86)\Steam\steamapps\common", r"C:\Program Files\Steam\steamapps\common", r"C:\GOG Games", r"C:\Games"]



def mark_sending(res, g):
    """A game with a transfer queued or running is never reported as installed: its half-sent files only look like the real thing."""
    busy = [j for j in State.queue.snapshot() if j["game"] == g["id"] and j["status"] in ("queued", "running")]
    if not busy:
        return res
    items = res.get("items", [])
    for j in busy:
        idx = next((i for i, d in enumerate(g["discs"]) if d["label"] == j["disc"]), None)
        if idx is not None and len(items) == len(g["discs"]):
            items[idx] = dict(items[idx], state="sending", detail="a transfer is %s" % ("running now" if j["status"] == "running" else "waiting in the queue"))
    res["installed"] = sum(1 for i in items if i["state"] == "installed")
    res["sending"] = True
    return res


def found_files(pattern):
    """Files for one extra on this computer. Several files that differ only by disc build (one title update, a copy per build) are all kept."""
    seen, out = set(), []
    for f in find_extras(SEARCH, pattern):
        if os.path.basename(f) not in seen:
            seen.add(os.path.basename(f)); out.append(f)
    return out[:8]


def found_by_display(name):
    """Xbox 360 add-on packages found by the scan whose own name (read from inside the file) is `name`."""
    with State.lock:
        res = list(State.scan["results"])
    return [d["path"] for d in res if d.get("kind") == "xbox360pkg" and d.get("display") == name][:2]


class State:
    fw_checked = 0.0
    token = secrets.token_urlsafe(16)
    queue = Queue(limit=1)
    scan = {"running": False, "results": []}
    lock = threading.Lock()


def conn_args(body, cfg):
    return {"ip": body.get("ip") or cfg.get("ip"), "port": int(body.get("port") or cfg.get("port") or 2121),
            "user": body.get("user") or cfg.get("user", ""), "password": body.get("password") or cfg.get("password", "")}


class H(BaseHTTPRequestHandler):
    server_version = "ps5helper/" + __version__

    def log_message(self, *a):
        pass

    def _send(self, code, obj, ctype="application/json"):
        data = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _authed(self):
        return self.headers.get("X-Token") == State.token and self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if self.path.split("?", 1)[0] in ("/", "/index.html"):
            html = open(UI, encoding="utf-8").read().replace("__TOKEN__", State.token).replace("__VERSION__", __version__)
            return self._send(200, html.encode(), "text/html; charset=utf-8")
        m = re.fullmatch(r"/art/([A-Za-z0-9_-]{3,24})\.jpg", self.path)
        if m and self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost"):
            gid = m.group(1)
            p = art.path_for(gid) if gid in BY_ID else art.ensure(gid)
            try:
                return self._send(200, open(p, "rb").read(), "image/jpeg")
            except (OSError, TypeError):
                return self._send(404, b"", "image/jpeg")
        if not self._authed():
            return self._send(403, {"error": "forbidden"})
        if self.path == "/api/games":
            return self._send(200, [{k: g[k] for k in ("id", "name", "blurb", "store_name", "method", "after", "title")} | {"discs": [d["label"] for d in g["discs"]], "disc_ids": [{"kind": d["kind"], "ids": d.get("ids", []), "size": d.get("size", 0), "markers": d.get("markers", [])} for d in g["discs"]]} for g in GAMES])
        if self.path == "/api/store":
            recipes = {g["title"]: g["id"] for g in GAMES}
            keep = ("id", "name", "blurb", "needs", "console", "category", "tags", "version", "released", "size", "author", "order", "installable")
            return self._send(200, {"items": [{k: e[k] for k in keep} | {"recipe": recipes.get(e["id"], "")} for e in catalog.items()], "error": catalog.error})
        if self.path == "/api/build":  # lets an open page notice that the helper or its screen files changed
            try:
                return self._send(200, {"build": "%s-%d" % (State.token[:6], int(os.path.getmtime(UI)))})
            except OSError:
                return self._send(200, {"build": ""})
        if self.path == "/api/config":
            c = load_config()
            return self._send(200, {"ip": c.get("ip", ""), "port": c.get("port", 2121), "user": c.get("user", ""), "has_password": bool(c.get("password"))})
        if self.path == "/api/scan":
            with State.lock:
                return self._send(200, dict(State.scan))
        if self.path == "/api/jobs":
            return self._send(200, {"jobs": State.queue.snapshot()})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        if not self._authed():
            return self._send(403, {"error": "forbidden"})
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}") if n else {}
        cfg = load_config()
        try:
            if self.path == "/api/find":
                r = discover([body.get("ip"), cfg.get("ip")])
                if not r:
                    return self._send(200, {"found": False})
                cfg.update(ip=r["ip"], port=r["ftp"] or cfg.get("port", 2121))
                save_config(cfg)
                return self._send(200, {"found": True, **r})
            if self.path == "/api/connect":  # test the FTP login and remember it
                a = conn_args(body, cfg)
                if not a["ip"]:
                    return self._send(200, {"ok": False, "error": "Enter the PS5's address first."})
                try:
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    present = {g["id"]: c.find_app(g["title"]) or "" for g in GAMES}
                    c.close()
                except FTPError as e:
                    return self._send(200, {"ok": False, "error": str(e)})
                cfg.update(ip=a["ip"], port=a["port"], user=a["user"], password=a["password"])
                save_config(cfg)
                return self._send(200, {"ok": True, "installed": present})
            if self.path == "/api/scan":
                with State.lock:
                    if State.scan["running"]:
                        return self._send(200, {"ok": True})
                    State.scan = {"running": True, "results": []}

                def work():
                    res = scan_for_isos([p for p in SEARCH])
                    with State.lock:
                        State.scan = {"running": False, "results": res}
                threading.Thread(target=work, daemon=True).start()
                return self._send(200, {"ok": True})
            if self.path == "/api/library":  # everything the last scan found on this computer, and which games each file fits
                with State.lock:
                    found = list(State.scan["results"])
                rows = []
                for d in found:
                    ms, loose = [], []
                    for g in GAMES:
                        m = g["discs"] and match_disc(g, d)
                        if not m:
                            continue
                        pinned = any(m.get(k) for k in ("ids", "id_prefix", "md5s", "sha1s", "sha256s", "n64codes", "crc32s", "titles", "markers", "regions"))
                        (ms if pinned else loose).append({"id": g["id"], "name": g["name"], "idx": g["discs"].index(m)})
                    # a disc the recipe names exactly (by id or hash) is the game it is; recipes that take any disc of a console are not listed per file
                    addon = next(((g["name"], g["id"]) for g in GAMES for e in g.get("extras", {}).get("*", []) if d.get("display") and e.get("display") == d["display"]), None)
                    rows.append({"disc": d, "addon_for": addon[0] if addon else "", "addon_id": addon[1] if addon else "", "games": ms or (loose if len(loose) <= 3 else []), "loose": len(loose) if not ms and len(loose) > 3 else 0})
                return self._send(200, {"rows": rows})
            if self.path == "/api/status":
                g = BY_ID[body["game"]]
                a = conn_args(body, cfg)
                try:
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    try:
                        app = c.find_app(g["title"])
                        res = status_mod.probe(c, g, app) if app else {"items": [], "installed": 0, "total": 0, "staged": [], "waiting": 0, "asof": ""}
                    finally:
                        c.close()
                except FTPError as e:
                    return self._send(200, {"error": str(e)})
                res = mark_sending(res, g)
                res["app"] = app or ""
                if app and res.get("total") and res.get("installed") == res.get("total"):
                    try:
                        tested.record(g["id"], "setup", "%d of %d checks pass on the console" % (res["installed"], res["total"]))
                    except OSError:
                        pass
                return self._send(200, res)
            if self.path == "/api/tested":
                if cfg.get("ip") and not cfg.get("firmware_manual") and time.time() - State.fw_checked > 600:
                    State.fw_checked = time.time()
                    try:
                        a = conn_args({}, cfg)
                        c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                        try:
                            fw = tested.detect_firmware(c)
                        finally:
                            c.close()
                        if fw and fw != cfg.get("firmware"):
                            cfg["firmware"] = fw
                            cfg["firmware_auto"] = True
                            save_config(cfg)
                    except Exception:
                        pass
                return self._send(200, {"tested": tested.load(), "firmware": tested.firmware(), "model": tested.model(), "auto": bool(cfg.get("firmware_auto") and not cfg.get("firmware_manual")),
                                        "community": tested.community(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "compat", "reports"))})
            if self.path == "/api/compat/result":
                gid = str(body.get("game", ""))
                e = tested.set_result(gid, str(body.get("result", "")), str(body.get("notes", ""))) if gid in BY_ID else None
                return self._send(200, {"ok": bool(e)})
            if self.path == "/api/compat/report":
                gid = str(body.get("game", ""))
                r = tested.report(gid, BY_ID[gid]["title"], __version__) if gid in BY_ID else None
                fn = "%s-%s.json" % (gid, re.sub(r"[^0-9A-Za-z._-]", "", (r or {}).get("firmware") or "fw"))
                url = ""
                if r:  # opens GitHub's own "create a new file" page, pre-filled; the person reviews it and sends it as a pull request
                    import urllib.parse
                    url = "https://github.com/%s/new/main/compat/reports?%s" % (REPO, urllib.parse.urlencode({"filename": fn, "value": json.dumps(r, indent=2) + "\n"}))
                return self._send(200, {"ok": bool(r), "report": r, "filename": fn, "url": url})
            if self.path == "/api/storage":
                a = conn_args(body, cfg)
                try:
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    try:
                        devs = c.storage_devices()
                        auto = choose_root(c, [g["title"] for g in GAMES])
                    finally:
                        c.close()
                except FTPError as e:
                    return self._send(200, {"ok": False, "error": str(e)})
                return self._send(200, {"ok": True, "devices": devs, "auto": auto, "pref": cfg.get("install_root", "")})
            if self.path == "/api/storage/set":
                root = str(body.get("root", ""))
                if root and root not in HOMEBREW_ROOTS:
                    return self._send(400, {"ok": False, "error": "Unknown location"})
                cfg["install_root"] = root
                save_config(cfg)
                return self._send(200, {"ok": True})
            if self.path == "/api/firmware":
                fw = re.sub(r"[^0-9A-Za-z. _-]", "", str(body.get("firmware", "")))[:20]
                cfg["firmware"] = fw
                cfg["firmware_manual"] = bool(fw)  # typed by hand: stop auto-detecting. Empty goes back to auto.
                if "model" in body:
                    cfg["model"] = re.sub(r"[^0-9A-Za-z.()/ _-]", "", str(body["model"]))[:30]
                save_config(cfg)
                return self._send(200, {"ok": True, "firmware": fw})
            if self.path == "/api/precheck":  # what is already on the console for this game + disc?
                g, disc = BY_ID[body["game"]], body["disc"]
                a = conn_args(body, cfg)
                d = match_disc(g, disc)
                warns = []
                if g.get("unverified"):
                    warns.append({"level": "loose", "text": "I cannot check that this disc really is %s: its instructions only say which release it needs (%s). The game checks the disc itself when it starts, and tells you if it is wrong." % (g["name"], g["unverified"])})
                item_label = g["name"]
                try:
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    try:
                        app = c.find_app(g["title"])
                        st = status_mod.probe(c, g, app) if app else None
                    finally:
                        c.close()
                except FTPError as e:
                    return self._send(200, {"ok": True, "warnings": [], "unreachable": True, "note": str(e)})
                if not app:
                    warns.append({"level": "block", "text": "%s is not installed on your PS5. Install \"%s\" from RecompStore first." % (g["name"], g["store_name"])})
                elif st and d in g["discs"]:
                    idx = g["discs"].index(d)
                    item = st["items"][idx] if idx < len(st["items"]) else None
                    name = d.get("rename") or os.path.basename(disc["path"])
                    gb = "%.1f GB" % (disc["size"] / 1e9)
                    on_disk = [f for f in st["staged"] if f["name"] == name and abs(f["size"] - disc["size"]) < 1024]
                    others = [i["label"] for j, i in enumerate(st["items"]) if j != idx and i["state"] != "installed" and i["label"] != "DLC packs"]
                    more = (" Still to add in this app: %s." % ", ".join(others)) if others else ""
                    if item and item["state"] == "installed":
                        warns.append({"level": "installed", "text": "%s is already installed on your PS5. You do not need to send this disc again unless you want to reinstall it.%s" % (item["label"], more)})
                    elif item and item["state"] == "ready":
                        warns.append({"level": "waiting", "text": "%s is already waiting on your PS5. Open the app on the console and it installs it; no need to send it again.%s" % (item["label"], more)})
                    item_label = item["label"] if item else g["name"]
                    if on_disk and g["method"] == "copy":
                        warns.append({"level": "staged", "text": "This disc image (%s) is already in the install folder on the console, so the copy would be skipped." % gb})
                return self._send(200, {"ok": True, "warnings": warns, "item": item_label if app and st and d in g["discs"] else g["name"]})
            if self.path == "/api/needs":  # one card per game in an app: what it needs, what is found here, what is already on the console
                g = BY_ID[body["game"]]
                with State.lock:
                    found = list(State.scan.get("results", []))
                items, app, staged, notes = [], None, [], []
                try:
                    a = conn_args(body, cfg)
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    try:
                        app = c.find_app(g["title"])
                        if app:
                            st = status_mod.probe(c, g, app)
                            items = st["items"]
                            notes = st.get("notes", [])
                            target = g.get("target_abs") or app + ("/" + g["sub"] if g.get("sub") else "")
                            staged = [n.rsplit("/", 1)[-1].upper() for n in c.listdir(target)]
                    finally:
                        c.close()
                except (FTPError, OSError):
                    pass
                aligned = len(items) == len(g["discs"])
                cards = []
                for idx, d in enumerate(g["discs"]):
                    state = ("sending" if any(j["game"] == g["id"] and j["disc"] == d["label"] and j["status"] in ("queued", "running") for j in State.queue.snapshot()) else None) or items[idx]["state"] if aligned else (("installed" if all(i["state"] == "installed" for i in items) else "ready" if any(i["state"] == "ready" for i in items) and not any(i["state"] == "missing" for i in items) else "missing") if items and len(g["discs"]) == 1 else items[0]["state"] if len(items) == 1 else "")
                    cands = [x for x in found if disc_matches(d, x)]
                    ex = []
                    for e in extras_of(g, d):
                        ex.append({"label": e["label"], "required": e.get("required", False), "hint": e.get("hint", ""), "found": found_by_display(e["display"]) if e.get("display") else found_files(e["pattern"]),
                                   "on_console": (state == "installed" and not e.get("display")) or bool(e.get("pattern") and sum(1 for n in staged if n.startswith(e["pattern"].upper())) >= e.get("count", 1))})
                    cards.append({"idx": idx, "label": d["label"], "state": state, "detail": items[idx]["detail"] if aligned else "", "discs": cands[:3], "extras": ex})
                return self._send(200, {"ok": True, "app": bool(app), "cards": cards, "notes": notes, "scanned": not State.scan.get("running", False)})
            if self.path == "/api/store/item":
                e = catalog.get(str(body.get("id", "")))
                if not e:
                    return self._send(200, {"error": "That game is not in the store list."})
                recipe = next((g["id"] for g in GAMES if g["title"] == e["id"]), "")
                return self._send(200, {"item": e, "recipe": recipe, "recipe_after": BY_ID[recipe]["after"] if recipe else [], "recipe_needs": BY_ID[recipe]["blurb"] if recipe else "", "recipe_formats": BY_ID[recipe].get("formats", "") if recipe else "", "recipe_kind": BY_ID[recipe]["discs"][0]["kind"] if recipe and BY_ID[recipe]["discs"] else ""})
            if self.path == "/api/apps":  # every app the console has: store records plus the recipe games, with the version RecompStore recorded
                a = conn_args(body, cfg)
                try:
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    try:
                        try:
                            rec = [n[:-4] for n in (x.split("/")[-1] for x in c.ftp.nlst("/data/recompstore/installed")) if n.endswith(".txt")]
                        except Exception:
                            rec = []
                        ids = sorted(({i for i in rec if catalog.ID_RE.fullmatch(i)}) | {g["title"] for g in GAMES})
                        apps = {}
                        for t in ids:
                            f = c.find_app(t)
                            if f:
                                ver = io.BytesIO()
                                try:
                                    c.ftp.retrbinary("RETR /data/recompstore/installed/%s.txt" % t, ver.write)
                                except Exception:
                                    pass
                                apps[t] = {"folder": f, "version": ver.getvalue().decode("utf-8", "replace").strip()[:24]}
                    finally:
                        c.close()
                except FTPError as e:
                    return self._send(200, {"error": str(e)})
                return self._send(200, {"apps": apps})
            if self.path == "/api/others":  # apps RecompStore put on the console that the helper has no recipe for yet
                a = conn_args(body, cfg)
                try:
                    c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                    try:
                        ids = sorted(n[:-4] for n in (x.split("/")[-1] for x in c.ftp.nlst("/data/recompstore/installed")) if n.endswith(".txt"))
                        folders = {t: c.find_app(t) for t in ids}
                    finally:
                        c.close()
                except FTPError as e:
                    return self._send(200, {"error": str(e)})
                mine = {g["title"] for g in GAMES}
                out = []
                for t in ids:
                    if t in mine or not folders.get(t):
                        continue
                    name, bring = catalog.info(t)
                    out.append({"id": t, "name": name, "bring": bring})
                return self._send(200, {"others": out})
            if self.path == "/api/identify":
                p = os.path.expanduser(body.get("path", "").strip().strip('"'))
                if not (os.path.isfile(p) or os.path.isdir(p)):
                    return self._send(200, {"error": "That file or folder does not exist."})
                return self._send(200, identify(p))
            if self.path == "/api/prepare":  # which extras does this game+disc need, and which did we find on disk?
                g, disc = BY_ID[body["game"]], body["disc"]
                d = match_disc(g, disc)
                if not d:
                    fp = format_problem(g, disc)
                    if fp:
                        return self._send(200, {"ok": False, "format": fp, "error": "This is the right game, but %s only reads %s. Convert it first (for GameCube and Wii images, Dolphin can do it: right-click the game, then Convert)." % (g["name"], " or ".join(fp))})
                    return self._send(200, {"ok": False, "error": "This is not one of the files %s takes." % g["name"]})
                ex = []
                for e in extras_for(g, disc):
                    ex.append(dict(e, found=found_by_display(e["display"]) if e.get("display") else found_files(e["pattern"]), multi=False, on_console=False))
                if ex:  # look on the console first: a title update already there (or already unpacked by the game) is not asked for again
                    try:
                        a = conn_args(body, cfg)
                        c = Console(a["ip"], a["port"], a["user"] or "anonymous", a["password"] or "anonymous@").connect()
                        try:
                            app = c.find_app(g["title"])
                            if app:
                                target = g.get("target_abs") or app + ("/" + g["sub"] if g.get("sub") else "")
                                names = [n.rsplit("/", 1)[-1].upper() for n in c.listdir(target)]
                                its = status_mod.probe(c, g, app)["items"]
                                items = {i["label"]: i["state"] for i in its}
                                idx = g["discs"].index(d)
                                done = len(its) == len(g["discs"]) and its[idx]["state"] == "installed"  # this very game is already installed: its updates were used up
                                for e in ex:
                                    if e.get("display"):  # an add-on is judged by its own state, not by the base game's
                                        stt = items.get(e["display"])
                                        if stt in ("installed", "ready"):
                                            e["on_console"], e["reason"] = True, "already on your PS5" if stt == "installed" else "already on your PS5, install it from the app's Episodes page"
                                    elif done:
                                        e["on_console"], e["reason"] = True, "this game is already installed"
                                    elif e.get("pattern") and sum(1 for n in names if n.startswith(e["pattern"].upper())) >= e.get("count", 1):
                                        e["on_console"], e["reason"] = True, "already in the install folder"
                                    elif items.get(e.get("item", "")) == "installed":
                                        e["on_console"], e["reason"] = True, "the game has already unpacked it"
                        finally:
                            c.close()
                    except (FTPError, OSError, KeyError):
                        pass
                return self._send(200, {"ok": True, "disc_label": d["label"], "extras": ex, "idx": g["discs"].index(d)})
            if self.path == "/api/start":
                a = conn_args(body, cfg)
                job = State.queue.add(body["game"], body["disc"], body.get("extras", []), a)
                if not job:
                    return self._send(200, {"ok": False, "error": "That game and disc are already in the queue."})
                return self._send(200, {"ok": True, "id": job.id})
            if self.path == "/api/appinstall":
                a = conn_args(body, cfg)
                gid = str(body["game"])
                if gid in BY_ID:
                    spec = dict(BY_ID[gid])
                    e = catalog.get(spec["title"])
                    if e and e["installable"]:  # the file the store itself installs beats a pattern typed by hand
                        spec["release"] = catalog.release_spec(e)
                    elif "release" not in spec:
                        return self._send(200, {"ok": False, "error": "I cannot install that app automatically. Install it from RecompStore on the console."})
                else:
                    e = catalog.get(gid)
                    if not e or not e["installable"]:
                        return self._send(200, {"ok": False, "error": "I cannot install that one automatically: it has no GitHub release I can verify."})
                    spec = catalog.install_spec(e)
                job = State.queue.add_app(spec, a)
                if not job:
                    return self._send(200, {"ok": False, "error": "That app is already being installed."})
                return self._send(200, {"ok": True, "id": job.id})
            if self.path == "/api/cancel":
                State.queue.cancel(int(body.get("id", 0)))
                return self._send(200, {"ok": True})
            if self.path == "/api/clear":
                State.queue.clear_finished()
                return self._send(200, {"ok": True})

        except KeyError as e:
            return self._send(400, {"error": "missing %s" % e})
        self._send(404, {"error": "not found"})


def main(port=8765, open_browser=True):
    srv = None
    for p in range(port, port + 20):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", p), H)
            break
        except OSError:
            continue
    if not srv:
        raise SystemExit("Could not open a local port.")
    url = "http://127.0.0.1:%d/" % srv.server_address[1]
    print("PS5 Recomp Helper %s\nOpen %s in your browser (it should open by itself). Ctrl+C to quit." % (__version__, url))
    threading.Thread(target=art.fetch_all, daemon=True).start()
    threading.Thread(target=catalog.refresh_names, daemon=True).start()
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
