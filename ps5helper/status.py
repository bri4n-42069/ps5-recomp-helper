"""What is actually on the console for each game: installed, waiting to be installed, or missing. Read-only.

Sources, per game: the app's folder (the games it unpacked), its install/ folder (files you sent that are waiting),
and the app's own newest log (GTA IV writes 'installed true ... episodes installed 1/2'). Logs are as of the last time you
opened the app on the PS5, and the answer says so."""
import fnmatch, io, re

INSTALLED, READY, MISSING = "installed", "ready", "missing"


def _entries(con, path):
    try:
        return [(n, fa) for n, fa in con.ftp.mlsd(path, facts=["type", "size", "modify"]) if n not in (".", "..")]
    except Exception:
        return []


def _staged(con, app):
    return [(n, int(fa.get("size") or 0)) for n, fa in _entries(con, app + "/install") if fa.get("type") == "file" and not n.lower().startswith("readme")]


def _has_content(con, path, min_entries=1):
    return len(_entries(con, path)) >= min_entries


def _latest_log(con, app, tail=160_000):
    logs = [(fa.get("modify", ""), n) for n, fa in _entries(con, app + "/logs") if fa.get("type") == "file"]
    if not logs:
        return "", ""
    name = sorted(logs)[-1][1]
    path = "%s/logs/%s" % (app, name)
    buf = io.BytesIO()
    try:
        size = con.ftp.size(path) or 0
        con.ftp.retrbinary("RETR " + path, buf.write, rest=size - tail if size > tail else None)
    except Exception:
        return "", name
    return buf.getvalue().decode("utf-8", "replace"), name


_PROBLEM = re.compile(r"\b(not |wrong|invalid|missing|failed|fail |error|could not|cannot|can't|unsupported|mismatch|rejected|unknown)", re.I)


def log_notes(text, limit=3):
    """The last few lines of a game's own log that read like a complaint, newest last, cleaned up for people."""
    seen, out = set(), []
    for line in reversed(text.splitlines()):
        line = re.sub(r"^\s*[\[(]?\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d[^\]) ]*[\])]?\s*", "", line).strip()
        if len(line) < 12 or not _PROBLEM.search(line) or line in seen:
            continue
        seen.add(line)
        out.append(line[:220])
        if len(out) >= limit:
            break
    return out[::-1]


def _log_stamp(text, pattern):
    last = None
    for line in text.splitlines():
        if re.search(pattern, line):
            last = line
    return last


class _Probe:
    """Caches directory listings and file reads while one game is checked, so rules stay cheap."""
    def __init__(self, con, app):
        self.con, self.app, self.dirs, self.texts = con, app, {}, {}

    def path(self, p):
        return p.replace("{app}", self.app)

    def ls(self, d):
        d = self.path(d)
        if d not in self.dirs:
            self.dirs[d] = _entries(self.con, d)
        return self.dirs[d]

    def text(self, f):
        f = self.path(f)
        if f not in self.texts:
            buf = io.BytesIO()
            try:
                self.con.ftp.retrbinary("RETR " + f, buf.write)
            except Exception:
                pass
            self.texts[f] = buf.getvalue().decode("utf-8", "replace")
        return self.texts[f]

    def rule(self, r):
        """One rule from a game recipe. Kinds: file (exists, optional min bytes), count (files matching patterns, at least min),
        log (file contains text), any_of / all_of (combine rules)."""
        if "any_of" in r:
            return any(self.rule(x) for x in r["any_of"])
        if "all_of" in r:
            return all(self.rule(x) for x in r["all_of"])
        if "file" in r:
            d, _, name = self.path(r["file"]).rpartition("/")
            return any(n == name and int(fa.get("size") or 0) >= r.get("min", 1) for n, fa in self.ls(d))
        if "count" in r:
            pats = r.get("pattern", "*")
            pats = [pats] if isinstance(pats, str) else pats
            hits = [n for n, fa in self.ls(r["count"]) if fa.get("type") == "file" and any(fnmatch.fnmatch(n.lower(), q.lower()) for q in pats)
                    and int(fa.get("size") or 0) >= r.get("min_size", 1)]
            return len(hits) >= r.get("min", 1)
        if "extra" in r:  # entries in a folder other than the ones that ship empty (mods/, logs/)
            skip = {x.lower() for x in r.get("ignore", [])}
            return len([n for n, fa in self.ls(r["extra"]) if n.lower() not in skip]) >= r.get("min", 1)
        if "log" in r:
            return r["has"] in self.text(r["log"])
        return False


def _from_recipe(con, game, app):
    pr = _Probe(con, app)
    items = []
    for it in game["check"]:
        if pr.rule({"all_of": it["installed"]}):
            items.append(_item(it["label"], INSTALLED, it.get("done", "")))
        elif it.get("ready") and pr.rule({"all_of": it["ready"]}):
            items.append(_item(it["label"], READY, it.get("waiting", "files are there: open the app on the PS5 to finish")))
        else:
            items.append(_item(it["label"], MISSING, it.get("todo", "not set up yet")))
    return items


def _item(label, state, detail=""):
    return {"label": label, "state": state, "detail": detail}


def probe(con, game, app):
    gid = game["id"]
    staged = _staged(con, app)
    names = [n for n, _ in staged]
    has_iso = any(n.lower().endswith((".iso", ".img")) for n in names)
    out = {"items": [], "staged": [{"name": n, "size": s} for n, s in staged], "asof": ""}
    items = out["items"]

    if game.get("check"):
        items.extend(_from_recipe(con, game, app))
    elif gid == "gta4":
        text, _ = _latest_log(con, app)
        line = _log_stamp(text, r"PS5 hub: installed (true|false), disc image")
        m = re.search(r"installed (true|false), disc image (true|false), title update (true|false); episodes installed (true|false)/(true|false), found (true|false)/(true|false)", line or "")
        pkgs = [n for n in names if re.fullmatch(r"[0-9A-F]{30,}", n)]
        if m:
            g, disc, tu, e1, e2, f1, f2 = (x == "true" for x in m.groups())
            out["asof"] = line[1:20]
        else:
            g = e1 = e2 = f1 = f2 = False
            disc = has_iso
        items.append(_item("Grand Theft Auto IV", INSTALLED if g else READY if (disc or has_iso) else MISSING,
                           "" if g else "disc image is in install/: open the game and press X on Home" if (disc or has_iso) else "no disc image sent yet"))
        for label, ins, found, idx in (("The Lost and Damned", e1, f1, 0), ("The Ballad of Gay Tony", e2, f2, 1)):
            have = found or len(pkgs) > idx
            items.append(_item(label, INSTALLED if ins else READY if have else MISSING,
                               "" if ins else "package is in install/: install it from the app's Episodes page" if have else "episode package not sent (optional)"))
    elif gid in ("saintsrow", "prototype"):
        two = ("Saints Row", "Saints Row 2") if gid == "saintsrow" else ("Prototype", "Prototype 2")
        tu = {0: "TU_1A521UH", 1: "TU_1A521VS"} if gid == "saintsrow" else {}
        for i, label in enumerate(two):
            if _has_content(con, "%s/game%d" % (app, i + 1), 5):
                items.append(_item(label, INSTALLED))
                continue
            need_tu = tu.get(i)
            has_tu = bool(need_tu) and any(n.upper().startswith(need_tu) for n in names)
            if has_iso and (has_tu or not need_tu):
                items.append(_item(label, READY, "files are in install/: open the app and it installs them"))
            else:
                why = []
                if not has_iso:
                    why.append("disc image")
                if need_tu and not has_tu:
                    why.append("Title Update %d" % (1 if i == 0 else 3))
                items.append(_item(label, MISSING, "still needs: " + " and ".join(why) if why else ""))
        text, _ = _latest_log(con, app)
        line = _log_stamp(text, r"menu: .*(MISSING|DLC pack)")
        if line:
            out["asof"] = line[1:20]
            m = re.search(r"(\d+) DLC packs?", line)
            if m:
                items.append(_item("DLC packs", INSTALLED if int(m.group(1)) else MISSING, "%s found by the app (optional)" % m.group(1)))
    elif gid == "mkdd":
        # the port stores its own, smaller copy of the disc, so size means nothing: trust its boot log instead
        buf = io.BytesIO()
        try:
            con.ftp.retrbinary("RETR /data/mkdd/boot.log", buf.write)
        except Exception:
            pass
        log = buf.getvalue().decode("utf-8", "replace")
        has_iso = con.remote_size("/data/mkdd/game.iso") > 0
        if has_iso and "disc and executable verified" in log:
            items.append(_item("Mario Kart: Double Dash!!", INSTALLED, "the game verified its disc and starts normally"))
        elif has_iso:
            items.append(_item("Mario Kart: Double Dash!!", READY, "a disc is on the console but the game has not verified it yet: launch the game"))
        else:
            items.append(_item("Mario Kart: Double Dash!!", MISSING, "no disc on the console yet"))
    elif gid == "banjo":
        roms = [n for n, fa in _entries(con, "/data/lighthouse") if n.lower().endswith(".z64")]
        log, _ = "", ""
        buf = io.BytesIO()
        try:
            con.ftp.retrbinary("RETR /data/lighthouse/logs/Lighthouse.log", buf.write)
            log = buf.getvalue().decode("utf-8", "replace")
        except Exception:
            pass
        if roms and log:
            items.append(_item("Banjo-Kazooie", INSTALLED, "ROM is on the console and the game has run"))
        elif roms:
            items.append(_item("Banjo-Kazooie", READY, "ROM is on the console: open the game and press X to convert it"))
        else:
            items.append(_item("Banjo-Kazooie", MISSING, "no ROM in /data/lighthouse yet"))
    elif gid == "fable2":
        ok = any(n == "default.xex" for n, _ in _entries(con, app)) and _has_content(con, app + "/data", 2)
        items.append(_item("Fable II", INSTALLED if ok else MISSING, "" if ok else "game files are not in the app folder yet"))
    elif gid == "jak":
        for n, label in ((1, "Jak and Daxter: The Precursor Legacy"), (2, "Jak II"), (3, "Jak 3")):
            ok = _has_content(con, "/data/opengoal/jak%d/data" % n, 1)
            items.append(_item(label, INSTALLED if ok else MISSING, "" if ok else "add its disc to install it"))
    done = sum(1 for i in items if i["state"] == INSTALLED and i["label"] != "DLC packs")
    total = sum(1 for i in items if i["label"] != "DLC packs")
    out["installed"], out["total"] = done, total
    out["waiting"] = sum(1 for i in items if i["state"] == READY)
    if out["waiting"]:  # files are on the console but the game has not taken them: its own log often says why
        try:
            text, _ = _latest_log(con, app, tail=40_000)
            out["notes"] = log_notes(text)
        except Exception:
            out["notes"] = []
    return out
