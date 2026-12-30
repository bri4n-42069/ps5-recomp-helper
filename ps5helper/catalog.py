"""The RecompStore catalog (recompstore.com/catalog.json): every game and app the store lists, cached on disk.

The catalog is data from the internet, so every field that could end up in a file path, a URL or a GitHub request is
validated here before anything else sees it: ids, repo names, asset patterns and picture links."""
import fnmatch, json, os, re, threading, time, urllib.request
from .ps5 import HOME

SITE = "https://recompstore.com"
FILE = os.path.join(HOME, "catalog.json")
TTL = 6 * 3600
UA = {"User-Agent": "ps5-recomp-helper"}
ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{3,23}")
REPO_RE = re.compile(r"[A-Za-z0-9_.-]{1,60}/[A-Za-z0-9_.-]{1,100}")
ASSET_RE = re.compile(r"[A-Za-z0-9_.*+()\[\] -]{1,120}")
_lock = threading.Lock()
_items = None
_by_id = {}
_loaded_at = 0.0
_retry_at = 0.0  # after a failed fetch, do not try again until then (so a slow site never stalls every page)
error = ""
OFFLINE = os.environ.get("PS5H_OFFLINE") == "1"


def _s(v, n=400):
    return v.strip()[:n] if isinstance(v, str) else ""


def _media(url):
    return url if isinstance(url, str) and url.startswith(SITE + "/media/") and ".." not in url and len(url) < 300 else ""


def _norm(x):
    if not isinstance(x, dict) or not ID_RE.fullmatch(str(x.get("id", ""))):
        return None
    src = x.get("source") if isinstance(x.get("source"), dict) else {}
    repo, asset = _s(src.get("repo"), 160), _s(src.get("asset"), 160)
    ok = bool(src.get("type") == "github" and REPO_RE.fullmatch(repo) and ASSET_RE.fullmatch(asset) and "/.." not in repo)
    try:
        order = int(x.get("order"))
    except (TypeError, ValueError):
        order = 9999
    return {
        "id": x["id"], "name": _s(x.get("name"), 100) or x["id"], "blurb": _s(x.get("blurb"), 300), "description": _s(x.get("description"), 3000),
        "needs": _s(x.get("needs"), 400), "manual": _s(x.get("manualSetup"), 800), "news": _s(x.get("news"), 400), "credits": _s(x.get("credits"), 300),
        "console": _s(x.get("console"), 16).lower(), "category": _s(x.get("category"), 16).lower() or "games",
        "tags": [_s(t, 24) for t in (x.get("tags") or [])[:6] if isinstance(t, str)], "version": _s(x.get("version"), 24),
        "released": _s(x.get("released"), 12), "size": _s(x.get("size"), 16), "author": _s(x.get("author"), 60), "order": order,
        "cover": _media(x.get("cover")) or _media(x.get("icon")), "hero": _media(x.get("heroWeb")) or _media(x.get("hero")),
        "repo": repo if ok else "", "asset": asset if ok else "", "installable": ok,
    }


def _fetch():
    req = urllib.request.Request(SITE + "/catalog.json", headers=UA)
    with urllib.request.urlopen(req, timeout=12) as r:
        raw = r.read(24 << 20)
    d = json.loads(raw)
    os.makedirs(HOME, exist_ok=True)
    with open(FILE + ".part", "wb") as f:
        f.write(raw)
    os.replace(FILE + ".part", FILE)
    return d


def _build(d):
    out = {}
    for k in ("apps", "newerStoreApps", "v2Apps"):  # later lists are the newer records and win
        for x in d.get(k) or []:
            n = _norm(x)
            if n:
                out[n["id"]] = n
    return out


def load(force=False):
    """The catalog as {id: entry}. Fetched at most every few hours; an old copy on disk is used if the site is unreachable."""
    global _items, _by_id, _loaded_at, _retry_at, error
    with _lock:
        if _by_id and not force and time.time() - _loaded_at < TTL:
            return _by_id
        d = None
        if _by_id and not force and time.time() < _retry_at:
            return _by_id
        try:
            age = time.time() - os.path.getmtime(FILE)
        except OSError:
            age = None
        # A copy on disk that is still fresh is used as it is, so restarting the helper while developing never asks the store again.
        # PS5H_OFFLINE=1 (or --offline) uses any copy on disk, however old.
        if not force and age is not None and (age < TTL or OFFLINE):
            try:
                with open(FILE, encoding="utf-8") as f:
                    d = json.load(f)
                error = ""
                _by_id = _build(d)
                _items = sorted(_by_id.values(), key=lambda e: (e["order"], e["name"].lower()))
                _loaded_at = time.time() - min(age, TTL - 60)
                return _by_id
            except (OSError, ValueError):
                d = None
        try:
            if OFFLINE:
                raise OSError("offline mode")
            d = _fetch()
            error = ""
            _retry_at = 0.0
        except Exception as e:
            _retry_at = time.time() + 300
            error = "recompstore.com is not answering (%s). Showing the copy saved on this computer." % type(e).__name__
            try:
                with open(FILE, encoding="utf-8") as f:
                    d = json.load(f)
            except (OSError, ValueError):
                d = None
        if d:
            _by_id = _build(d)
            _items = sorted(_by_id.values(), key=lambda e: (e["order"], e["name"].lower()))
            _loaded_at = time.time() if not error else time.time() - TTL + 300
        return _by_id


def items():
    load()
    return list(_items or [])


def get(gid):
    return load().get(gid)


def release_spec(entry):
    """The {repo, asset-as-regex} the installer wants, from a catalog entry (the catalog uses shell-style * patterns)."""
    return {"repo": entry["repo"], "asset": fnmatch.translate(entry["asset"])}


def install_spec(entry):
    return {"title": entry["id"], "name": entry["name"], "store_name": entry["name"], "release": release_spec(entry),
            "needs": entry["needs"], "manual": entry["manual"], "version": entry["version"]}


def refresh_names():
    load()


def info(gid):
    e = get(gid)
    return (e["name"], e["needs"]) if e else (gid, "")
