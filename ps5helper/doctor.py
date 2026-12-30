"""`python3 run.py doctor`: checks every RecompStore app the helper can install against its GitHub release, so a stale
asset name, a deleted release or a missing checksum shows up here instead of in front of a user.

GitHub allows 60 anonymous requests an hour. Set GITHUB_TOKEN (any token, no scopes needed) for 5000. Results are kept in
~/.ps5-recomp-helper/doctor.json, so a run that hits the limit can be continued later and skips what it already checked.
"""
import fnmatch, json, os, sys, time, urllib.error, urllib.request

from . import catalog
from .ps5 import HOME

CACHE = os.path.join(HOME, "doctor.json")
DAY = 24 * 3600


def _get(repo):
    h = {"User-Agent": "ps5-recomp-helper-doctor", "Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        h["Authorization"] = "Bearer " + tok
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/repos/%s/releases/latest" % repo, headers=h), timeout=20) as r:
        return json.load(r)


def check(entry):
    """-> (state, detail). state: ok | no-release | no-asset | no-checksum | gone | limit | error"""
    try:
        rel = _get(entry["repo"])
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "no-release", "no published release (or the repository is gone)"
        if e.code in (403, 429):
            return "limit", "GitHub rate limit: set GITHUB_TOKEN or wait"
        return "error", "GitHub answered %s" % e.code
    except Exception as e:
        return "error", str(e)
    hits = [a for a in rel.get("assets", []) if fnmatch.fnmatchcase(a["name"], entry["asset"])]
    if not hits:
        return "no-asset", "release %s has no file matching %s (it has: %s)" % (rel.get("tag_name"), entry["asset"], ", ".join(a["name"] for a in rel.get("assets", [])[:6]) or "nothing")
    if not (hits[0].get("digest") or "").startswith("sha256:"):
        return "no-checksum", "%s has no SHA-256 on GitHub, so the helper refuses to install it" % hits[0]["name"]
    return "ok", "%s: %s" % (rel.get("tag_name"), hits[0]["name"])


def main(argv):
    fresh = "--fresh" in argv
    limit = next((int(a.split("=")[1]) for a in argv if a.startswith("--limit=")), 10 ** 9)
    try:
        with open(CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    except (OSError, ValueError):
        cache = {}
    ents = [e for e in catalog.items() if e.get("repo") and e.get("asset")]
    if not ents:
        print("No saved catalog yet. Start the helper once online, then run this again.")
        return 2
    done = 0
    for e in ents:
        c = cache.get(e["id"])
        if c and not fresh and time.time() - c["t"] < DAY and c["state"] != "limit":
            continue
        if done >= limit:
            break
        st, detail = check(e)
        done += 1
        if st == "limit":
            print("Stopped: %s. Run again later; finished checks are kept." % detail)
            break
        cache[e["id"]] = {"state": st, "detail": detail, "t": time.time(), "name": e["name"], "repo": e["repo"]}
        if st != "ok":
            print("%-12s %-34s %s" % (st, e["name"][:34], detail))
        time.sleep(0.05)
    os.makedirs(HOME, exist_ok=True)
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, indent=1)
    cur = [cache[e["id"]] for e in ents if e["id"] in cache]
    bad = [c for c in cur if c["state"] not in ("ok",)]
    print("\nChecked %d of %d apps this run; %d of the %d known are installable, %d are not." % (done, len(ents), len(cur) - len(bad), len(cur), len(bad)))
    return 1 if bad else 0
