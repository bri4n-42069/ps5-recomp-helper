"""Optional: put a game's app on the console straight from its developer's GitHub release (what RecompStore's Install does).

Safety: the download is checked against the SHA-256 GitHub publishes for the asset and refused without one; an existing app
folder is never overwritten; nothing is deleted. Then the same two small files the store writes are added so the store lists
the game as installed: <app>/recompstore-install.json and /data/recompstore/installed/<id>.txt (holds the version)."""
import hashlib, io, json, os, re, urllib.error, urllib.request, zipfile
from .ps5 import HOME, HOMEBREW_ROOTS, FTPError, load_config

UA = {"User-Agent": "ps5-recomp-helper", "Accept": "application/vnd.github+json"}
CACHE = os.path.join(HOME, "downloads")
RECORD_DIR = "/data/recompstore/installed"


def latest_release(repo, pattern):
    req = urllib.request.Request("https://api.github.com/repos/%s/releases/latest" % repo, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            rel = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            raise FTPError("This developer has not published a downloadable release on GitHub, so I cannot install it. Install it from RecompStore on the console instead.")
        raise FTPError("GitHub answered with an error (%s). Try again in a minute." % e.code)
    except Exception as e:
        raise FTPError("Could not read the release from GitHub (%s). Try again in a minute." % e)
    for a in rel.get("assets", []):
        if re.fullmatch(pattern, a["name"]):
            digest = (a.get("digest") or "")
            if not digest.startswith("sha256:"):
                raise FTPError("GitHub shows no checksum for %s, so I will not install it." % a["name"])
            return {"tag": rel["tag_name"], "name": a["name"], "size": a["size"], "url": a["browser_download_url"], "sha256": digest[7:]}
    raise FTPError("The latest release of %s does not have the file the store lists for it, so I cannot install it. Install it from RecompStore on the console instead." % repo)


def download(rel, progress, cancel):
    os.makedirs(CACHE, exist_ok=True)
    dest = os.path.join(CACHE, rel["name"])
    h, got = hashlib.sha256(), 0
    req = urllib.request.Request(rel["url"], headers={"User-Agent": UA["User-Agent"]})
    with urllib.request.urlopen(req, timeout=30) as r, open(dest + ".part", "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            if cancel.is_set():
                raise FTPError("Cancelled")
            f.write(chunk)
            h.update(chunk)
            got += len(chunk)
            progress(got, rel["size"])
    if h.hexdigest() != rel["sha256"]:
        os.remove(dest + ".part")
        raise FTPError("The download does not match GitHub's checksum, so I threw it away. Nothing was installed.")
    os.replace(dest + ".part", dest)
    return dest


def choose_root(con, titles):
    """The homebrew folder where your other apps already live (most known apps wins), else /data/homebrew."""
    want = load_config().get("install_root", "")
    if want in HOMEBREW_ROOTS and con.exists(want):  # the drive chosen in Preferences
        return want
    best, best_n = "/data/homebrew", 0
    for root in HOMEBREW_ROOTS:
        n = sum(1 for t in titles if con.exists(root + "/" + t))
        if n > best_n:
            best, best_n = root, n
    return best


def app_prefix(names, title):
    """The folder inside the zip that holds eboot.bin (usually '<title>/')."""
    for n in names:
        if n.endswith("eboot.bin") and n.count("/") <= 1:
            return n[: -len("eboot.bin")]
    for n in names:
        if n.endswith("sce_sys/param.json"):
            return n[: -len("sce_sys/param.json")]
    raise FTPError("This release does not look like a PS5 app folder (no eboot.bin).")


def install(job, con, game, titles, upload_files):
    rel_spec = game["release"]
    job.step("Looking up the latest release of %s" % rel_spec["repo"])
    rel = latest_release(rel_spec["repo"], rel_spec["asset"])
    job.say("Found %s (%s, %.0f MB) with a published checksum" % (rel["tag"], rel["name"], rel["size"] / 1e6))
    job.step("Downloading it from GitHub and checking the checksum")
    path = download(rel, lambda d, t: job.set_progress(d, t, rel["name"]), job.cancel)
    job.say("Checksum matches.")
    root = choose_root(con, titles)
    dest = root + "/" + game["title"]
    if con.exists(dest):
        raise FTPError("%s already exists on the console; I will not touch it." % dest)
    job.step("Copying the app to %s" % dest)
    with zipfile.ZipFile(path) as z:
        prefix = app_prefix(z.namelist(), game["title"])
        infos = [i for i in z.infolist() if i.filename.startswith(prefix) and ".." not in i.filename.split("/")]
        con.makedirs(dest)
        for i in infos:
            if i.is_dir():
                con.makedirs(dest + "/" + i.filename[len(prefix):].rstrip("/"))
        items = []
        for i in infos:
            if not i.is_dir():
                rel_path = i.filename[len(prefix):]
                con.makedirs(dest + "/" + os.path.dirname(rel_path)) if "/" in rel_path else None
                items.append((lambda i=i: z.open(i), dest + "/" + rel_path, i.file_size, rel_path))
        upload_files(job, con, items)
    for f in ("eboot.bin",) + tuple(os.path.relpath(i.filename, prefix) for i in infos if i.filename.endswith((".elf", ".prx"))):
        try:
            con.ftp.sendcmd("SITE CHMOD 777 %s/%s" % (dest, f))
        except Exception:
            pass  # the console's FTP server may not support it; the store's own installs set this another way
    job.step("Registering it with RecompStore")
    marker = {"app": game["title"], "name": game["store_name"], "titleId": game["title"], "ownId": game["title"],
              "source": "github:" + rel_spec["repo"], "version": rel["tag"]}
    con.upload(io.BytesIO(json.dumps(marker, separators=(",", ":")).encode()), dest + "/recompstore-install.json", 0)
    con.makedirs(RECORD_DIR)
    con.upload(io.BytesIO(rel["tag"].encode()), "%s/%s.txt" % (RECORD_DIR, game["title"]), 0)
    return dest, rel["tag"]
