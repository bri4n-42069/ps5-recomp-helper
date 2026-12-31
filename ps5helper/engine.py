"""Runs one setup job in a background thread and records plain-language progress for the UI."""
import re, io, os, subprocess, sys, threading, time
from .games import BY_ID, match_disc, extras_for
from .ps5 import Console, FTPError
from .xiso import XIso, XisoError


class NeedsStoreInstall(Exception):
    pass


class Job:
    def __init__(self, jid=0, game_id="", disc=None, extras=(), conn=None, kind="send"):
        self.kind = kind
        self.id, self.game_id, self.disc, self.extras, self.conn = jid, game_id, disc or {}, list(extras), conn or {}
        self.name = BY_ID[game_id]["name"] if game_id in BY_ID else game_id
        self.status = "queued"          # queued | running | done | failed | cancelled
        self.steps, self.log = [], []
        self.progress = {"done": 0, "total": 0, "label": ""}
        self.finished = False
        self.error = None
        self.after = []
        self.sent_bytes = 0             # bytes really copied this run (0 = everything was already on the console)
        self.cancel = threading.Event()
        self.lock = threading.Lock()
        self.t0 = time.time()

    # --- helpers used by the worker
    def step(self, label):
        with self.lock:
            if self.steps and self.steps[-1]["status"] == "running":
                self.steps[-1]["status"] = "done"
            self.steps.append({"label": label, "status": "running"})
        self.say(label)

    def say(self, text):
        with self.lock:
            self.log.append("%6.0fs  %s" % (time.time() - self.t0, text))
            del self.log[:-400]

    def set_progress(self, done, total, label=None):
        with self.lock:
            self.progress["done"], self.progress["total"] = min(done, total) if total else done, total
            if label is not None:
                self.progress["label"] = label

    def snapshot(self):
        with self.lock:
            return {"id": self.id, "game": self.game_id, "name": self.name, "disc": self.disc.get("label", ""),
                    "kind": self.kind, "status": self.status, "steps": list(self.steps), "log": self.log[-40:], "progress": dict(self.progress),
                    "finished": self.finished, "error": self.error, "after": self.after,
                    "elapsed": int(time.time() - self.t0), "already_there": self.status == "done" and self.kind == "send" and self.sent_bytes == 0}


class Queue:
    """Jobs run in the background, in order. `limit` jobs at a time (1 by default: one console link, one transfer)."""

    def __init__(self, runner=None, limit=1, workers=2):
        self.runner = runner or _run
        self.limit, self.jobs, self.next_id, self.running = limit, [], 1, 0
        self.cond = threading.Condition()
        for _ in range(workers):
            threading.Thread(target=self._worker, daemon=True).start()

    def add(self, game_id, disc, extras, conn):
        with self.cond:
            for j in self.jobs:
                if j.status in ("queued", "running") and j.game_id == game_id and j.disc.get("path") == disc.get("path"):
                    return None
            job = Job(self.next_id, game_id, disc, extras, conn)
            self.next_id += 1
            self.jobs.append(job)
            self.cond.notify_all()
            return job

    def add_app(self, spec, conn):
        """Queue the app install of one game. spec is a recipe game or a catalog install_spec (title, name, store_name, release)."""
        game_id = spec["title"] if "title" in spec and spec.get("id") is None else spec["id"]
        with self.cond:
            for j in self.jobs:
                if j.status in ("queued", "running") and j.kind == "app" and j.game_id == game_id:
                    return None
            job = Job(self.next_id, game_id, {"label": "App from its GitHub release"}, [], conn, kind="app")
            job.spec = spec
            job.name = spec["name"]
            self.next_id += 1
            self.jobs.append(job)
            self.cond.notify_all()
            return job

    def get(self, jid):
        return next((j for j in self.jobs if j.id == jid), None)

    def cancel(self, jid):
        with self.cond:
            j = self.get(jid)
            if not j:
                return
            j.cancel.set()
            if j.status == "queued":
                j.status, j.finished = "cancelled", True
                j.say("Removed from the queue.")

    def clear_finished(self):
        with self.cond:
            self.jobs = [j for j in self.jobs if j.status in ("queued", "running")]

    def snapshot(self):
        with self.cond:
            return [j.snapshot() for j in self.jobs]

    def _worker(self):
        while True:
            with self.cond:
                job = None
                while job is None:
                    if self.running < self.limit:
                        job = next((j for j in self.jobs if j.status == "queued"), None)
                    if job is None:
                        self.cond.wait()
                job.status = "running"
                self.running += 1
            try:
                job.t0 = time.time()
                self.runner(job)
            finally:
                with self.cond:
                    self.running -= 1
                    if job.cancel.is_set() and job.error:
                        job.status = "cancelled"
                    else:
                        job.status = "failed" if job.error else "done"
                    self.cond.notify_all()
            if job.status == "done" and job.kind == "send" and job.game_id in BY_ID:
                try:
                    from . import tested
                    dd = job.disc or {}
                    tested.record(job.game_id, "sent", "a send finished and its files verified",
                                  {"name": os.path.basename(str(dd.get("path", ""))) or dd.get("name", ""), "kind": dd.get("kind", ""), "id": dd.get("id", ""),
                                   "size": dd.get("size", 0), "label": dd.get("label", "")})
                except Exception:
                    pass


def _run_app(job):
    from . import appinstall
    from .games import GAMES
    from . import catalog
    game = getattr(job, "spec", None) or BY_ID[job.game_id]
    recipe = BY_ID.get(next((g["id"] for g in GAMES if g["title"] == game["title"]), ""))
    c, con = job.conn, None
    try:
        job.step("Connecting to your PS5")
        con = Console(c["ip"], c["port"], c.get("user") or "anonymous", c.get("password") or "anonymous@").connect()
        if con.find_app(game["title"]):
            raise FTPError("%s is already installed on your PS5." % game["name"])
        titles = sorted({g["title"] for g in GAMES} | set(catalog.load()))
        dest, tag = appinstall.install(job, con, game, titles, _upload_files)
        with job.lock:
            job.steps[-1]["status"] = "done"
            job.after = ["%s %s is now on your PS5 at %s." % (game["name"], tag, dest),
                         "If the tile is missing from the PS5 home screen, run your loader (ShadowMountPlus) so it rescans. RecompStore should already list it as installed."]
            if recipe:
                job.after.append("Now add your disc here to finish setting it up.")
            elif game.get("needs"):
                job.after.append("It still needs: %s." % game["needs"])
                if game.get("manual"):
                    job.after.append(game["manual"])
            job.finished = True
        job.say("All done.")
    except (FTPError, OSError) as e:
        _fail(job, str(e))
    except Exception as e:
        _fail(job, "Unexpected problem: %s: %s" % (type(e).__name__, e))
    finally:
        if con:
            con.close()


def _run(job):
    if job.kind == "app":
        return _run_app(job)
    game_id, disc, extras, c = job.game_id, job.disc, job.extras, job.conn
    game = BY_ID[game_id]
    con = None
    try:
        if not match_disc(game, disc):
            raise FTPError("That disc is not one of the discs this game takes.")
        job.step("Connecting to your PS5")
        con = Console(c["ip"], c["port"], c.get("user") or "anonymous", c.get("password") or "anonymous@").connect()
        job.step("Looking for %s on the console" % game["store_name"])
        app = con.find_app(game["title"])
        if not app:
            raise NeedsStoreInstall("%s is not on your PS5 yet. Open RecompStore on the console, find \"%s\" in Games and press Install, then run this again." % (game["name"], game["store_name"]))
        job.say("Found it at " + app)
        game = dict(game, app_dir=app, target=game.get("target_abs") or app + ("/" + game["sub"] if game.get("sub") else ""))
        if game["method"] == "delegate":
            _delegate(job, game, disc, c)
        else:
            if disc.get("dir") and disc.get("kind") == "ps3":  # a PS3 disc dumped as a folder goes in as its own folder
                _copy_folder(job, dict(game, target=game["target"] + "/" + "disc-" + re.sub(r"[^A-Za-z0-9_-]", "", disc.get("id", "")), marker="PS3_DISC.SFB"), disc, con)
            elif game["method"] == "copy" and disc.get("kind") == "folder" and game.get("marker"):  # a recipe that takes either a file or a dump folder
                _copy_folder(job, game, disc, con)
            elif game["method"] == "copy":
                _copy(job, game, disc, extras, con)
            elif game["method"] == "cdimage":
                _copy_cdimage(job, game, disc, con)
            elif game["method"] == "isofiles":
                _copy_iso_files(job, game, disc, con)
            elif game["method"] == "folder":
                _copy_folder(job, game, disc, con)
            else:
                _extract(job, game, disc, extras, con)
        with job.lock:
            if job.steps:
                job.steps[-1]["status"] = "done"
            job.after = game["after"]
            job.finished = True
        job.say("All done.")
    except NeedsStoreInstall as e:
        _fail(job, str(e), kind="store")
    except (FTPError, XisoError, OSError) as e:
        _fail(job, str(e))
    except Exception as e:  # never leave the UI waiting
        _fail(job, "Unexpected problem: %s: %s" % (type(e).__name__, e))
    finally:
        if con:
            con.close()


def _fail(job, msg, kind="error"):
    with job.lock:
        if job.steps and job.steps[-1]["status"] == "running":
            job.steps[-1]["status"] = "failed"
        job.error = {"message": msg, "kind": kind}
        job.finished = True
    job.say("Stopped: " + msg)


def _real_size(opener, declared):
    """How many bytes opener() will really yield, when that can be found out cheaply; else the declared size."""
    try:
        fp = opener()
    except Exception:
        return declared
    try:
        if fp.seekable():
            fp.seek(0, 2)
            n = fp.tell()
            return n if n > 0 else declared
    except Exception:
        pass
    finally:
        if hasattr(fp, "close"):
            try:
                fp.close()
            except Exception:
                pass
    return declared


def _upload_files(job, con, items):
    """items: [(opener, remote_path, size, label)], one combined progress bar over all bytes."""
    items = [(o, r, _real_size(o, sz), lab) for o, r, sz, lab in items]  # trust the bytes we will really send, not an estimate
    total = sum(i[2] for i in items)
    base = [0]
    for opener, remote, size, label in items:
        if job.cancel.is_set():
            raise FTPError("Cancelled")
        job.set_progress(base[0], total, label)
        fp = opener()
        try:
            def prog(done, _t, b=base[0], lab=label):
                job.set_progress(b + done, total, lab)
            how = con.upload(fp, remote, size, prog, job.cancel)
        finally:
            if hasattr(fp, "close"):
                fp.close()
        if how in ("sent", "resumed"):
            job.sent_bytes += size
        if how != "sent":
            job.say("%s: %s" % (label, "already on the console" if how in ("skipped", "finished") else "continued where it stopped"))
        base[0] += size
    job.set_progress(total, total, "")


def make_cue(bin_name, size):
    """The .cue text for a single-track PlayStation image: raw 2352-byte sectors (.bin) or 2048-byte (.iso)."""
    mode = "MODE2/2352" if size % 2352 == 0 else "MODE1/2048"
    return 'FILE "%s" BINARY\r\n  TRACK 01 %s\r\n    INDEX 01 00:00:00\r\n' % (bin_name, mode)


def _copy(job, game, disc, extras, con):
    job.step("Preparing the install folder on the console")
    con.makedirs(game["target"])
    d = match_disc(game, disc)
    name = d.get("rename") or os.path.basename(disc["path"])
    if d.get("unzip_all"):  # an arcade ROM set the app wants unzipped: every file in the zip goes into the folder
        import zipfile
        items = []
        with zipfile.ZipFile(disc["path"]) as z:
            for info in z.infolist():
                if info.is_dir() or info.file_size > (512 << 20):
                    continue
                data, nm = z.read(info), os.path.basename(info.filename)
                items.append((lambda b=data: io.BytesIO(b), game["target"] + "/" + nm, len(data), nm))
        if not items:
            raise FTPError("%s is empty." % os.path.basename(disc["path"]))
        job.step("Sending the %d files of %s, unzipped" % (len(items), os.path.basename(disc["path"])))
        _upload_files(job, con, items)
        return
    if d.get("unzip"):  # send one folder out of a zip (like the ui folder of a PC release) without unpacking it here
        import zipfile
        want = d["unzip"].lower()
        items = []
        with zipfile.ZipFile(disc["path"]) as z:
            for info in z.infolist():
                parts = info.filename.split("/")
                low = [x.lower() for x in parts]
                if info.is_dir() or want not in low[:3]:
                    continue
                rel = "/".join(parts[low.index(want):])
                data = z.read(info)
                items.append((lambda b=data: io.BytesIO(b), game["target"] + "/" + rel, len(data), rel))
        if not items:
            raise FTPError("There is no '%s' folder in %s, so it may be the wrong file." % (d["unzip"], os.path.basename(disc["path"])))
        for rel in sorted({i[1].rsplit("/", 1)[0] for i in items}):
            con.makedirs(rel)
        job.step("Sending the %s folder from %s" % (d["unzip"], os.path.basename(disc["path"])))
        _upload_files(job, con, items)
        return
    if disc.get("format") in ("v64", "n64"):  # an N64 ROM in another byte order: convert it to .z64 first
        from .disc import to_z64
        job.step("Converting the ROM from .%s to .z64" % disc["format"])
        with open(disc["path"], "rb") as f:
            z = to_z64(f.read(), disc["format"])
        items = [(lambda z=z: io.BytesIO(z), game["target"] + "/" + name, len(z), name)]
    else:
        items = [(lambda p=disc["path"]: open(p, "rb"), game["target"] + "/" + name, disc["size"], name)]
    if d.get("cue"):  # the app wants a .cue beside the image: write a one-line one
        cue = make_cue(name, disc["size"]).encode()
        items.append((lambda c=cue: io.BytesIO(c), game["target"] + "/" + d["cue"], len(cue), d["cue"]))
    for p in extras:
        items.append((lambda p=p: open(p, "rb"), game["target"] + "/" + os.path.basename(p), os.path.getsize(p), os.path.basename(p)))
    job.step("Copying %s to your PS5 (this is the slow part; it can resume if interrupted)" % (d["label"]))
    _upload_files(job, con, items)


class _Slice:
    """A read-only window onto part of a file (one file inside a disc image), seekable so an interrupted send can continue."""
    def __init__(self, path, start, size):
        self.f, self.start, self.size, self.pos = open(path, "rb"), start, size, 0
        self.f.seek(start)

    def read(self, n=-1):
        left = self.size - self.pos
        n = left if n is None or n < 0 else min(n, left)
        d = self.f.read(n) if n > 0 else b""
        self.pos += len(d)
        return d

    def seek(self, off, whence=0):
        self.pos = max(0, min(self.size, off if whence == 0 else self.pos + off if whence == 1 else self.size + off))
        self.f.seek(self.start + self.pos)
        return self.pos

    def tell(self):
        return self.pos

    def close(self):
        self.f.close()


def _copy_iso_files(job, game, disc, con):
    """Send chosen files out of a disc image (ISO 9660) into one folder, without unpacking anything on this computer."""
    from .disc import _iso_find
    job.step("Reading the files inside the disc image")
    items = []
    with open(disc["path"], "rb") as f:
        for parts, name in game["iso_files"]:
            hit = _iso_find(f, parts)
            if not hit:
                if name in game.get("optional_files", ()):
                    continue
                raise FTPError("%s is not on this disc image, so it may be the wrong one." % "/".join(parts))
            items.append((lambda lba=hit[0], sz=hit[1]: _Slice(disc["path"], lba * 2048, sz), game["target"] + "/" + name, hit[1], name))
    job.step("Creating the folder on the console")
    con.makedirs(game["target"])
    job.step("Sending %d files from the disc" % len(items))
    _upload_files(job, con, items)


def _copy_cdimage(job, game, disc, con):
    """Send a disc sheet (.gdi / .cue) together with every track file it names, or a single .chd, into one folder."""
    target = game["target"]
    if game.get("subfolder"):
        target += "/" + (re.sub(r"[^A-Za-z0-9 _-]+", "", disc.get("name", "disc").rsplit(".", 1)[0]).strip() or "disc")
    files = disc.get("files") or [disc["path"]]
    job.step("Creating the folder on the console")
    con.makedirs(target)
    job.step("Sending %d file%s of the disc image" % (len(files), "" if len(files) == 1 else "s"))
    _upload_files(job, con, [(lambda p=p: open(p, "rb"), target + "/" + os.path.basename(p), os.path.getsize(p), os.path.basename(p)) for p in files])


def _copy_folder(job, game, disc, con):
    """Send a folder of game files from this computer into one folder on the console. The marker file goes last, so
    seeing it on the console means the whole folder arrived."""
    root = disc["path"]
    if not os.path.isdir(root):
        raise FTPError("%s is no longer on this computer." % root)
    job.step("Reading the folder on this computer")
    dirs, files = [], []
    inc = {x.lower() for x in game.get("include", ())}
    for dp, dn, fn in os.walk(root):
        rel = os.path.relpath(dp, root)
        if inc and rel == ".":  # only the listed top-level folders and files are wanted
            dn[:] = [d for d in dn if d.lower() in inc]
            fn = [f for f in fn if f.lower() in inc]
        rel = os.path.relpath(dp, root)
        rel = "" if rel == "." else rel.replace(os.sep, "/")
        dn[:] = [d for d in dn if not os.path.islink(os.path.join(dp, d))]
        if rel:
            dirs.append(rel)
        for f in fn:
            fp = os.path.join(dp, f)
            if os.path.isfile(fp) and not os.path.islink(fp):
                files.append((fp, (rel + "/" if rel else "") + f))
        if len(files) > 300000:
            raise FTPError("That folder holds too many files to send.")
    if not files:
        raise FTPError("That folder is empty.")
    marker = game.get("marker", "").lower()
    files.sort(key=lambda x: (x[1].lower() == marker, x[1].lower()))
    job.step("Creating folders on the console")
    con.makedirs(game["target"])
    for d in sorted(dirs):
        con.makedirs(game["target"] + "/" + d)
    items = [(lambda fp=fp: open(fp, "rb"), game["target"] + "/" + rel, os.path.getsize(fp), rel) for fp, rel in files]
    job.step("Sending %d files (this is the slow part; it resumes if interrupted)" % len(items))
    _upload_files(job, con, items)


def _extra_target(game, disc, path):
    """Where one title-update file goes: the app folder itself if its recipe says so, else the same folder as the game."""
    base = os.path.basename(path).upper()
    for e in extras_for(game, disc):
        if e.get("pattern") and base.startswith(e["pattern"].upper()):
            if e.get("to_sub"):
                return game["app_dir"] + "/" + e["to_sub"]
            return game["app_dir"] if e.get("to_app") else game["target"]
    return game["target"]


def _extract(job, game, disc, extras, con):
    job.step("Reading the disc image on this computer")
    skip = tuple(x.lower() for x in game.get("skip", ()))
    with XIso(disc["path"]) as iso:
        entries = [e for e in iso.walk() if not (skip and e.path.lower().startswith(skip))]
        dirs = [e for e in entries if e.is_dir]
        files = [e for e in entries if not e.is_dir]
        want = "default.xbe" if disc.get("kind") == "xbox" else "default.xex"
        if not any(e.path.lower() == want for e in files):
            raise XisoError("This disc image has no %s, so it is not the right %s disc." % (want, game["name"]))
        job.step("Creating folders on the console")
        for e in dirs:
            con.makedirs(game["target"] + "/" + e.path)
        items = [(lambda e=e: iso.open_entry(e), game["target"] + "/" + e.path, e.size, e.path) for e in files]
        for p in extras:
            items.append((lambda p=p: open(p, "rb"), _extra_target(game, disc, p) + "/" + os.path.basename(p), os.path.getsize(p), os.path.basename(p)))
        job.step("Sending %d game files into the app folder (resumes if interrupted)" % len(items))
        _upload_files(job, con, items)


def _delegate(job, game, disc, c):
    spec = game["delegate"]
    tool = next((os.path.expanduser(d) for d in spec["tool_dirs"] if os.path.exists(os.path.join(os.path.expanduser(d), spec["script"]))), None)
    if not tool:
        raise FTPError("The OpenGOAL-PS5 import tool was not found. Expected %s." % " or ".join(spec["tool_dirs"]))
    job.step("Converting your disc on this computer and sending it (this takes a while)")
    cmd = [sys.executable, "-I", os.path.join(tool, spec["script"]), "--game", "auto", "--iso", disc["path"], "--ps5", c["ip"]]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=tool)
    for line in p.stdout:
        job.say(line.rstrip()[:200])
        if job.cancel.is_set():
            p.terminate()
            raise FTPError("Cancelled")
    if p.wait() != 0:
        raise FTPError("The OpenGOAL import tool stopped with an error. The log shows what it said.")
