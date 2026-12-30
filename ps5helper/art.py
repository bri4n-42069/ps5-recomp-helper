"""Game artwork from recompstore.com, cached on disk. Only public pictures are fetched, and nothing about you is sent.

Games that are in the store's public catalog.json use their real cover. Others use the right-hand side of the store's
share picture for that game (the left side carries the store's own text), cropped if Pillow is installed."""
import io, json, os, threading, time, urllib.request
from .ps5 import HOME
from .games import GAMES

DIR = os.path.join(HOME, "art")
SITE = "https://recompstore.com"
UA = {"User-Agent": "ps5-recomp-helper"}
_lock = threading.Lock()


def _get(url, limit=8 << 20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.read(limit)


def path_for(gid):
    return os.path.join(DIR, gid + ".jpg")


def fetch_all():
    """Fill the cache for every known game (run in a background thread; failures are silent, tiles just stay plain)."""
    os.makedirs(DIR, exist_ok=True)
    from . import catalog
    todo = [g for g in GAMES if not os.path.exists(path_for(g["id"]))]
    if not todo or catalog.OFFLINE:  # everything is cached already (or offline mode): do not touch the store at all
        return
    cat = {i["id"]: {"cover": i["cover"]} for i in catalog.items()}  # covers come from the catalog already on disk
    fails = 0
    for g in GAMES:
        p = path_for(g["id"])
        if os.path.exists(p):
            continue
        if fails >= 3:  # the site is not answering: stop, and try again next time the helper starts
            break
        time.sleep(0.15)  # be gentle with the store's server
        try:
            a = cat.get(g["title"], {})
            url = a.get("cover")
            if url and url.startswith(SITE + "/media/") and ".." not in url:
                data = _get(url)
            else:
                data = _crop_og(_get("%s/og/%s.jpg" % (SITE, g["title"])))
            with _lock:
                tmp = p + ".part"
                with open(tmp, "wb") as f:
                    f.write(data)
                os.replace(tmp, p)
            fails = 0
        except Exception:
            fails += 1
            continue


def _crop_og(data):
    try:
        from PIL import Image
    except ImportError:
        return data
    im = Image.open(io.BytesIO(data)).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * .58), 0, w, h))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=88)
    return out.getvalue()


def ensure(gid):
    """Cover for any catalog id: the store's real cover picture (a validated recompstore.com/media link), else its share picture cropped.
    Returns the cached path or None."""
    from . import catalog
    if not catalog.ID_RE.fullmatch(gid):
        return None
    p = path_for(gid)
    if os.path.exists(p):
        return p
    try:
        os.makedirs(DIR, exist_ok=True)
        e = catalog.get(gid)
        url = e and e.get("cover")
        data = _get(url) if url else _crop_og(_get("%s/og/%s.jpg" % (SITE, gid)))
        with _lock:
            with open(p + ".part", "wb") as f:
                f.write(data)
            os.replace(p + ".part", p)
        return p
    except Exception:
        return None
