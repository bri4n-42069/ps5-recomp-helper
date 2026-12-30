"""Recognise a disc image: Xbox 360, GameCube or PS2. Reads only headers, never modifies anything."""
import hashlib, os, re, struct, zipfile, zlib
from .xiso import XIso, XisoError

# friendly names for title IDs we know; anything else is still recognised as "an Xbox 360 disc"
KNOWN_X360 = {
    "4D53082D": "Gears of War 2",
    "545107D1": "Saints Row (2006)", "545107FC": "Saints Row 2",
    "4156084E": "Prototype", "415608A7": "Prototype 2",
    "4D5307F1": "Fable II", "545407F2": "Grand Theft Auto IV",
}
KNOWN_PS3 = {"BCUS98119": "inFAMOUS (USA)", "BCES00220": "inFAMOUS (Europe)", "BCUS98125": "inFAMOUS 2 (USA)"}
KNOWN_PS1 = {"SLPS-00215": "Policenauts (Japan, disc 1)", "SLPS-00216": "Policenauts (Japan, disc 2)", "SCUS-94254": "Legend of Legaia (USA)",
    "SLUS-01041": "Chrono Cross (USA, disc 1)", "SLUS-01080": "Chrono Cross (USA, disc 2)",
    "SLUS-00662": "Parasite Eve (USA, disc 1)", "SLUS-00668": "Parasite Eve (USA, disc 2)",
    "SCUS-94491": "The Legend of Dragoon (USA, disc 1)", "SCUS-94584": "The Legend of Dragoon (USA, disc 2)",
    "SCUS-94585": "The Legend of Dragoon (USA, disc 3)", "SCUS-94586": "The Legend of Dragoon (USA, disc 4)"}
KNOWN_SERIALS = {
    "SCUS-97133": "The Getaway (USA)", "SCES-51159": "The Getaway (Europe)",
    "SCUS-97113": "ICO (USA)", "SCES-50760": "ICO (Europe)", "SCPS-11003": "ICO (Japan)", "SCPS-56001": "ICO (Korea)", "SCPS-55001": "ICO (Asia)",
    "SCUS-97124": "Jak and Daxter (USA)", "SCES-50361": "Jak and Daxter (PAL)", "SCPS-15021": "Jak and Daxter (Japan)", "SCPS-56003": "Jak and Daxter (Korea)",
    "SCUS-97265": "Jak II (USA)", "SCES-51608": "Jak II (PAL)", "SCPS-15057": "Jak II (Japan)", "SCKA-20010": "Jak II (Korea)",
    "SLUS-21590": "Grand Theft Auto: Vice City Stories (USA)", "SCUS-97125": "FreQuency (USA)",
    "SCUS-97330": "Jak 3 (USA)", "SCUS-97516": "Jak 3 (USA, Greatest Hits)", "SCES-52460": "Jak 3 (PAL)", "SCKA-20040": "Jak 3 (Korea)",
}
KNOWN_XBOX = {"4D530004": "Halo: Combat Evolved", "54540082": "GTA: San Andreas (Xbox, USA)"}


def _xbe_info(x):
    """(title id, sha1 of default.xbe) for an original Xbox disc, or None."""
    e = x.find("default.xbe")
    if not e or e.size > 48 << 20:
        return None
    data = x.open_entry(e).read()
    if data[:4] != b"XBEH" or len(data) < 0x120:
        return None
    base, cert = struct.unpack_from("<II", data, 0x104)[0], struct.unpack_from("<I", data, 0x118)[0]
    off = cert - base
    tid = "%08X" % struct.unpack_from("<I", data, off + 8)[0] if 0 <= off < len(data) - 12 else ""
    return tid, hashlib.sha1(data).hexdigest()


def _xex_sha256(x):
    e = x.find("default.xex")
    if not e or e.size > 96 << 20:
        return ""
    return hashlib.sha256(x.open_entry(e).read()).hexdigest()


KNOWN_N64 = {
    "01b0a31b1accc18061e8c85f6c5edf0dbd79f097": "Rush 2: Extreme Racing USA (USA)", "508dfc2d4caa42b6f6de5263d0aed5e44ac7966a": "Wave Race 64 (USA, Rev A)",
    "cf806ff2603640a748fca5026ded28802f1f4a50": "Donkey Kong 64 (USA 1.0)", "4cbadd3c4e0729dec46af64ad018050eada4f47a": "Conker's Bad Fur Day (USA)",
    "9bef1128717f958171a4afac3ed78ee2bb4e86ce": "Super Mario 64 (USA)", "8a20a5c83d6ceb0f0506cfc9fa20d8f438cafe51": "Super Mario 64 (Japan)",  # SHA-1 of the big-endian (.z64) ROM, from the Lighthouse install docs
    "1fe1632098865f639e22c11b9a81ee8f29c75d7a": "Banjo-Kazooie (USA 1.0)", "ded6ee166e740ad1bc810fd678a84b48e245ab80": "Banjo-Kazooie (USA 1.1)",
    "90726d7e7cd5bf6cdfd38f45c9acbf4d45bd9fd8": "Banjo-Kazooie (Japan)", "bb359a75941df74bf7290212c89fbc6e2c5601fe": "Banjo-Kazooie (PAL)",
}
N64_MAGIC = {b"\x80\x37\x12\x40": "z64", b"\x37\x80\x40\x12": "v64", b"\x40\x12\x37\x80": "n64"}


def to_z64(data, fmt):
    """Byte-swap a .v64 or .n64 ROM into big-endian .z64 order."""
    b = bytearray(len(data))
    if fmt == "v64":
        b[0::2], b[1::2] = data[1::2], data[0::2]
    elif fmt == "n64":
        b[0::4], b[1::4], b[2::4], b[3::4] = data[3::4], data[2::4], data[1::4], data[0::4]
    else:
        return bytes(data)
    return bytes(b)


def _identify_n64(path, base):
    size = os.path.getsize(path)
    if size < (1 << 20) or size > (80 << 20):
        return None
    with open(path, "rb") as f:
        data = f.read()
    fmt = N64_MAGIC.get(data[:4])
    if not fmt:
        return None
    zdata = to_z64(data, fmt)
    sha = hashlib.sha1(zdata).hexdigest()
    md5, sha256 = hashlib.md5(zdata).hexdigest(), hashlib.sha256(zdata).hexdigest()
    hdr = to_z64(data[:0x40], fmt)
    title = hdr[0x20:0x34].decode("ascii", "replace").strip(" \x00")
    label = KNOWN_N64.get(sha) or ("N64 ROM: %s (%s)" % (title.title(), hdr[0x3B:0x3F].decode("ascii", "replace")) if title else "N64 ROM")
    if fmt != "z64":
        label += " [%s format, will be converted to .z64]" % fmt
    z = to_z64(data[:0x40], fmt)
    return dict(base, kind="n64", id=sha, md5=md5, sha256=sha256, label=label, format=fmt, n64code=z[0x3B:0x3F].decode("ascii", "replace"))


KNOWN_SNES = {"6b47bb75d16514b6a476aa0c73a683a2a4c18765": "Super Mario World (USA)"}


def _identify_snes(path, base):
    if base["size"] > 8 << 20:
        return None
    with open(path, "rb") as f:
        data = f.read()
    sha = hashlib.sha1(data).hexdigest()
    body = data[512:] if len(data) % 1024 == 512 else data  # a copier header is not part of the game's own checksum
    return dict(base, kind="snes", id=sha, crc32="%08x" % (zlib.crc32(body) & 0xFFFFFFFF), label=KNOWN_SNES.get(sha, "SNES ROM (not one I know)") + (" [has a copier header]" if len(data) % 1024 == 512 else ""))


KNOWN_GC = {
    "GZLE01": "Zelda: The Wind Waker (USA)", "GMSE01": "Super Mario Sunshine (USA)",
    "GZ2E01": "Zelda: Twilight Princess (USA)","GM4E01": "Mario Kart: Double Dash!! (USA)", "GALE01": "Super Smash Bros. Melee (USA)",
    "GEDE01": "Eternal Darkness (USA)", "GEDP01": "Eternal Darkness (Europe)", "GEDJ01": "Eternal Darkness (Japan)", "GEDW01": "Eternal Darkness (Korea)"}


ROM_EXT = (".z64", ".v64", ".n64", ".sfc", ".smc")
ZIP_MAX_ROM = 80 << 20  # only small cartridge ROMs are read out of zips; big disc images stay as they are


def unzip_rom(path):
    """If the zip holds exactly one cartridge ROM, unpack it into the helper's own cache and return that path (else None).
    The name inside the zip is never used as a path: the cache file is named from the zip's size and date."""
    from .ps5 import HOME
    try:
        with zipfile.ZipFile(path) as z:
            roms = [i for i in z.infolist() if not i.is_dir() and i.filename.lower().endswith(ROM_EXT)]
            if len(roms) != 1 or roms[0].file_size > ZIP_MAX_ROM or roms[0].file_size < 100000:
                return None
            info = roms[0]
            st = os.stat(path)
            key = hashlib.sha1(("%s|%d|%d" % (os.path.abspath(path), st.st_size, int(st.st_mtime))).encode()).hexdigest()[:16]
            out_dir = os.path.join(HOME, "unzipped")
            out = os.path.join(out_dir, key + os.path.splitext(info.filename)[1].lower())
            if not (os.path.exists(out) and os.path.getsize(out) == info.file_size):
                os.makedirs(out_dir, exist_ok=True)
                n = 0
                with z.open(info) as src, open(out + ".part", "wb") as dst:
                    while True:
                        b = src.read(1 << 20)
                        if not b:
                            break
                        n += len(b)
                        if n > info.file_size:  # the zip lied about its size: stop
                            raise zipfile.BadZipFile("size mismatch")
                        dst.write(b)
                os.replace(out + ".part", out)
            return out
    except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError):
        return None


ARCADE_ZIPS = set()  # arcade ROM-set zips the recipes know by name; games.py fills this in


def identify(path):
    if path.lower().endswith(".zip") and os.path.basename(path).lower() in ARCADE_ZIPS:
        return {"path": path, "size": os.path.getsize(path), "name": os.path.basename(path), "kind": "file", "id": os.path.basename(path).lower(), "label": os.path.basename(path)}
    if path.lower().endswith(".zip"):
        inner = unzip_rom(path)
        if not inner:
            return {"path": path, "size": os.path.getsize(path), "name": os.path.basename(path), "kind": "unknown", "id": "", "label": "A zip I cannot use (it needs to hold one ROM)"}
        r = identify(inner)
        r["name"] = os.path.basename(path) + " (unpacked)"
        r["zip"] = path
        return r
    return _identify(path)


KNOWN_WII = {"RWLE01": "Wario Land: Shake It! (USA)", "SB4E01": "Super Mario Galaxy 2 (USA)", "SB4P01": "Super Mario Galaxy 2 (Europe)",
             "RMGE01": "Super Mario Galaxy (USA)", "RMCP01": "Mario Kart Wii (Europe)", "RMCE01": "Mario Kart Wii (USA)"}
_WII_PACKED = {b"RVZ\x01": 0x58, b"WIA\x01": 0x58, b"WBFS": 0x200, b"CISO": 0x8000}


def _wii_header(path):
    """The 128-byte disc header of a Wii or GameCube image, plain or packed (RVZ, WIA, WBFS, CISO). None if it is neither."""
    with open(path, "rb") as f:
        magic = f.read(4)
        off = _WII_PACKED.get(magic, 0)
        if off:
            f.seek(off)
        else:
            f.seek(0)
        head = f.read(0x80)
    if len(head) < 0x20:
        return None
    if struct.unpack(">I", head[0x18:0x1C])[0] == 0x5D1C9EA3:
        return dict(system="wii", head=head)
    if struct.unpack(">I", head[0x1C:0x20])[0] == 0xC2339F3D:
        return dict(system="gc", head=head)
    return None


MARKERS = set()  # lower-case file names that mark a game folder; games.py fills this in from the folder recipes
FILE_EXT = (".mpq", ".pak", ".pk3", ".wad", ".o2r", ".adf")
FILE_GLOBS = set()  # file-name patterns (lower case, with *) that recipes know, such as main.*.obb; games.py fills this in
FILE_NAMES = set()  # whole file names (lower case) that recipes know, such as twinsen.bin; games.py fills this in


APK_PACKAGES = set()  # Android package names the recipes know; games.py fills this in
APK_EXT = (".apk", ".xapk", ".apks", ".apkm")


def _identify_mobile(path, base):
    """An Android package (.apk/.xapk/.apks/.apkm), an iOS app (.ipa) or a Java game (.jar). Android ones are matched to a known
    package name by looking for it in the package's manifest; if it is not one we know, the id stays empty."""
    low = path.lower()
    if low.endswith(".ipa"):
        return dict(base, kind="ipa", id="", label="iOS app: " + base["name"])
    if low.endswith(".jar"):
        return dict(base, kind="jar", id="", label="Java game: " + base["name"])
    pkg = ""
    try:
        with zipfile.ZipFile(path) as z:
            blob = b""
            for info in z.infolist():
                n = info.filename
                if n in ("AndroidManifest.xml", "manifest.json", "info.json") and info.file_size < (4 << 20):
                    blob += z.read(n)
            for cand in sorted(APK_PACKAGES):
                if cand.encode() in blob or cand.encode("utf-16-le") in blob:
                    pkg = cand
                    break
    except (zipfile.BadZipFile, OSError, RuntimeError):
        return dict(base, kind="unknown", id="", label="Not a readable Android package")
    return dict(base, kind="apk", id=pkg, label=("Android game: " + pkg) if pkg else "Android package: " + base["name"])


def _identify_folder(path, base):
    """A folder of game files (an installed PC game): its top-level names, and its total size."""
    try:
        top = sorted(e.name.lower() for e in os.scandir(path))
    except OSError:
        top = []
    total = n = 0
    for dp, dn, fn in os.walk(path):
        for f in fn:
            fp = os.path.join(dp, f)
            if not os.path.islink(fp):
                try:
                    total += os.path.getsize(fp)
                except OSError:
                    pass
            n += 1
        if n > 300000:
            break
    name = os.path.basename(path.rstrip("/\\"))
    if "ps3_game" in top and "ps3_disc.sfb" in top:  # a PS3 disc dumped as a folder: PS3_GAME/PARAM.SFO holds the title id
        tid = _sfo_file_value(os.path.join(path, [e for e in os.listdir(path) if e.lower() == "ps3_game"][0]), "TITLE_ID")
        if tid:
            return dict(base, kind="ps3", id=tid, entries=top, size=total, name=name, dir=True, label=KNOWN_SERIALS.get(tid, "PS3 disc folder (%s)" % tid))
    return dict(base, kind="folder", id="", entries=top, size=total, name=name, label="Folder: " + name)


def _sfo_file_value(game_dir, key):
    """One text value from PARAM.SFO in a PS3_GAME folder on disk, or ''."""
    try:
        sfo = next(os.path.join(game_dir, e) for e in os.listdir(game_dir) if e.lower() == "param.sfo")
        with open(sfo, "rb") as f:
            d = f.read(65536)
        if d[:4] != b"\0PSF":
            return ""
        kt, dt, n = struct.unpack_from("<III", d, 8)
        for i in range(n):
            ko, fmt, ln, mx, do = struct.unpack_from("<HHIII", d, 20 + i * 16)
            if d[kt + ko:d.index(b"\0", kt + ko)] == key.encode():
                return d[dt + do:dt + do + ln].split(b"\0")[0].decode("ascii", "ignore").strip()
    except (OSError, StopIteration, ValueError, struct.error):
        pass
    return ""


CD_EXT = (".gdi", ".cue", ".chd")


def _cd_read_sector(path, offset_in_file, mode_size):
    """The first 2048 user bytes of a data track starting at offset_in_file, whether the track is raw (2352) or cooked (2048)."""
    with open(path, "rb") as f:
        f.seek(offset_in_file)
        raw = f.read(2352)
    if mode_size == 2352 or raw[:12] == b"\0" + b"\xff" * 10 + b"\0":
        off = 24 if raw[15:16] == b"\x02" else 16
        return raw[off:off + 2048]
    return raw[:2048]


def _cd_sheet_files(path, text):
    """(descriptor kind, [track file names], data track (file, sector size)) from a .gdi or .cue sheet's text."""
    import shlex
    d = os.path.dirname(path)
    files, data = [], None
    if path.lower().endswith(".gdi"):
        for ln in text.splitlines()[1:]:
            try:
                p = shlex.split(ln)
            except ValueError:
                continue
            if len(p) >= 6:
                files.append(p[4])
                if p[2] == "4" and (data is None or int(p[1]) >= 45000):
                    data = (p[4], int(p[3]))
        return files, data
    cur, mode = None, 0
    for ln in text.splitlines():
        p = ln.strip()
        if p.upper().startswith("FILE"):
            try:
                cur = shlex.split(p)[1]
            except (ValueError, IndexError):
                cur = None
            if cur and cur not in files:
                files.append(cur)
        elif p.upper().startswith("TRACK") and cur and data is None and "AUDIO" not in p.upper():
            mode = 2048 if p.upper().endswith("2048") else 2352
            data = (cur, mode)
    return files, data


def _identify_cdimage(path, base):
    """A Dreamcast .gdi, a Saturn / Mega-CD / other .cue, or a .chd. Reads the disc's own header for its title; a .chd is named by file only."""
    low = path.lower()
    d = os.path.dirname(path)
    if low.endswith(".chd"):
        with open(path, "rb") as f:
            if f.read(8) != b"MComprHD":
                return dict(base, kind="unknown", id="", label="Not a valid CHD file")
        stem = os.path.splitext(os.path.basename(path))[0]
        return dict(base, kind="cdimage", system="chd", title=re.sub(r"[^A-Za-z0-9 ]+", " ", stem).upper(), region="", id="chd:" + stem.lower(),
                    files=[path], label="CHD image: %s (named by its file name only, the contents are not checked)" % stem)
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read(65536)
    except OSError:
        return None
    names, data = _cd_sheet_files(path, text)
    files = [path] + [os.path.join(d, n) for n in names]
    if not names or not all(os.path.isfile(x) for x in files[1:]):
        return dict(base, kind="unknown", id="", label="This disc sheet points at track files that are not next to it")
    total = sum(os.path.getsize(x) for x in files)
    system, title, region, serial = "", "", "", ""
    if data:
        try:
            sec = _cd_read_sector(os.path.join(d, data[0]), 0, data[1])
        except OSError:
            sec = b""
        if sec[:15] == b"SEGA SEGAKATANA":
            system, region, serial = "dreamcast", sec[0x30:0x38].decode("ascii", "replace").strip(), sec[0x40:0x4A].decode("ascii", "replace").strip()
            title = sec[0x80:0x100].decode("ascii", "replace").strip()
        elif sec[:15] == b"SEGA SEGASATURN":
            system, region, serial = "saturn", sec[0x40:0x4A].decode("ascii", "replace").strip(), sec[0x20:0x2A].decode("ascii", "replace").strip()
            title = sec[0x60:0xD0].decode("ascii", "replace").strip()
    if not system and data:  # an ordinary PC CD: no console header, so name it by the disc's volume label plus the sheet's file name
        try:
            sec = _cd_read_sector(os.path.join(d, data[0]), 16 * (2352 if data[1] == 2352 else 2048), data[1])
        except OSError:
            sec = b""
        if sec[1:6] == b"CD001":
            system, serial = "cd", sec[40:72].decode("ascii", "replace").strip()
            title = serial + " " + os.path.splitext(os.path.basename(path))[0]
    if not system:
        return dict(base, kind="unknown", id="", label="Not a disc I recognise (Dreamcast, Saturn or a data CD)")
    title = re.sub(r"\s+", " ", title).upper()
    return dict(base, kind="cdimage", system=system, title=title, region=region, id=system + ":" + serial, files=files, size=total,
                label=("CD: %s (named by its volume label and file name)" % title.title()) if system == "cd" else "%s disc: %s" % (system.capitalize(), title.title() or serial))


def _identify_switch(path, base):
    """A Switch .nsp (read for its ticket's title id) or .xci / .nsz (title not readable without keys)."""
    low = path.lower()
    tid = ""
    if low.endswith(".nsp"):
        try:
            with open(path, "rb") as f:
                h = f.read(16)
                if h[:4] != b"PFS0":
                    return dict(base, kind="unknown", id="", label="Not a valid NSP file")
                n, st = struct.unpack_from("<II", h, 4)
                ents = f.read(24 * n)
                strs = f.read(st)
            for i in range(min(n, 64)):
                so = struct.unpack_from("<I", ents, i * 24 + 16)[0]
                name = strs[so:strs.index(b"\0", so)].decode("ascii", "replace")
                m = re.fullmatch(r"([0-9a-fA-F]{16})[0-9a-fA-F]{16}\.tik", name)
                if m:
                    tid = m.group(1).upper()
                    break
        except (OSError, ValueError, struct.error):
            pass
    ext = os.path.splitext(low)[1].lstrip(".")
    return dict(base, kind="switch", id=tid, ext=ext, label=("Switch %s: %s" % (ext.upper(), KNOWN_SWITCH.get(tid, tid or "title not readable (stripped or XCI)"))))


KNOWN_SWITCH = {}


def _identify(path):
    """-> dict(kind, id, label, size) or dict(kind="unknown"). kind: xbox360, xbox (original), gamecube, ps2."""
    if os.path.isdir(path):
        return _identify_folder(path, {"path": path, "size": 0, "name": os.path.basename(path.rstrip("/\\"))})
    size = os.path.getsize(path)
    base = {"path": path, "size": size, "name": os.path.basename(path)}
    if path.lower().endswith(FILE_EXT) or os.path.basename(path).lower() in FILE_NAMES:
        return dict(base, kind="file", id=os.path.basename(path).lower(), label=os.path.basename(path))
    import fnmatch
    glob = max((g for g in FILE_GLOBS if fnmatch.fnmatch(os.path.basename(path).lower(), g)), key=len, default="")
    if glob:
        return dict(base, kind="file", id=glob, label=os.path.basename(path))
    if path.lower().endswith((".nsp", ".xci", ".nsz", ".xcz", ".nup")):
        return _identify_switch(path, base)
    if path.lower().endswith(CD_EXT):
        return _identify_cdimage(path, base) or dict(base, kind="unknown", id="", label="Not a readable disc sheet")
    if path.lower().endswith(APK_EXT + (".ipa", ".jar")):
        return _identify_mobile(path, base)
    if path.lower().endswith((".sfc", ".smc")):
        return _identify_snes(path, base) or dict(base, kind="unknown", id="", label="Not a recognised SNES ROM")
    if path.lower().endswith((".z64", ".v64", ".n64")):
        r = _identify_n64(path, base)
        return r or dict(base, kind="unknown", id="", label="Not a recognised N64 ROM")
    try:
        if path.lower().endswith(".gba"):
            return _identify_gba(path, base) or dict(base, kind="unknown", id="", label="Not a recognised Game Boy Advance ROM")
        if path.lower().endswith((".3ds", ".cci")):
            return _identify_3ds(path, base) or dict(base, kind="unknown", id="", label="Not a recognised 3DS image")
        if "." not in os.path.basename(path):
            r = _identify_stfs(path, base)
            if r:
                return r
    except OSError:
        pass
    try:
        h = _wii_header(path)
    except OSError:
        h = None
    if h and h["system"] == "wii":
        head = h["head"]
        gid = head[:6].decode("ascii", "replace")
        return dict(base, kind="wii", id=gid, rev=head[7], discno=head[6], label=KNOWN_WII.get(gid, "Wii disc (%s)" % gid))
    if h and h["system"] == "gc" and path.lower().endswith((".rvz", ".wia", ".ciso")):
        head = h["head"]
        gid = head[:6].decode("ascii", "replace")
        return dict(base, kind="gamecube", id=gid, rev=head[7], discno=head[6], label=KNOWN_GC.get(gid, "GameCube disc (%s)" % gid))
    try:
        with XIso(path) as x:
            tid = x.title_id()
            if not tid and x.find("default.xbe"):
                info = _xbe_info(x)
                if info:
                    return dict(base, kind="xbox", id=info[0], sha1=info[1], label=KNOWN_XBOX.get(info[0], "Original Xbox disc (%s)" % info[0]))
                return dict(base, kind="xbox", id="", label="Original Xbox disc")
            extra = {} if tid in KNOWN_X360 else {"sha256": _xex_sha256(x)}
            return dict(base, kind="xbox360", id=tid or "", label=KNOWN_X360.get(tid or "", "Xbox 360 disc" + (" (%s)" % tid if tid else "")), **extra)
    except (XisoError, OSError, struct.error):
        pass
    try:
        with open(path, "rb") as f:
            head = f.read(0x40)
            if len(head) >= 0x20 and struct.unpack(">I", head[0x1C:0x20])[0] == 0xC2339F3D:
                gid = head[:6].decode("ascii", "replace")
                rev, discno = head[7], head[6]
                return dict(base, kind="gamecube", id=gid, rev=rev, discno=discno, label=KNOWN_GC.get(gid, "GameCube disc (%s)" % gid) + (" rev %d" % rev if gid in ("GALE01", "GMSE01") else ""))
            f.seek(0x8000)
            if f.read(6)[1:] == b"CD001":
                tid3 = _ps3_title_id(f)
                if tid3:
                    return dict(base, kind="ps3", id=tid3, label=KNOWN_PS3.get(tid3, "PS3 disc (%s)" % tid3))
                pid = _psp_disc_id(f)
                if pid:
                    return dict(base, kind="psp", id=pid, label=KNOWN_PSP.get(pid, "PSP disc (%s)" % pid))
                serial = _ps2_serial(f)
                if serial:
                    return dict(base, kind="ps2", id=serial, label=KNOWN_SERIALS.get(serial, "PS2 disc (%s)" % serial))
    except (OSError, struct.error):
        pass
    try:
        serial = _ps1_serial(path)
        if serial:
            return dict(base, kind="ps1", id=serial, label=KNOWN_PS1.get(serial, "PlayStation disc (%s)" % serial))
    except (OSError, struct.error):
        pass
    return dict(base, kind="unknown", id="", label="Not a recognised disc image")


def _ps2_serial(f):
    f.seek(16 * 2048)
    pvd = f.read(2048)
    lba, dsize = struct.unpack_from("<II", pvd, 156 + 2)[0], struct.unpack_from("<I", pvd, 156 + 10)[0]
    f.seek(lba * 2048)
    data = f.read(min(dsize, 1 << 20))
    pos = 0
    while pos < len(data):
        n = data[pos]
        if n == 0:
            pos = (pos // 2048 + 1) * 2048
            continue
        rec = data[pos:pos + n]
        nm = rec[33:33 + rec[32]].decode("latin-1")
        if nm.upper().startswith("SYSTEM.CNF"):
            elba, esize = struct.unpack_from("<II", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
            f.seek(elba * 2048)
            txt = f.read(min(esize, 4096)).decode("latin-1", "replace")
            m = re.search(r"cdrom0:\\+([A-Z]{4})_(\d{3})\.(\d{2})", txt)
            if m:
                return "%s-%s%s" % (m.group(1), m.group(2), m.group(3))
        pos += n
    return ""


def _iso_entries(f, lba, size):
    """The records of one ISO 9660 directory: [(name, lba, size, is_dir)]."""
    f.seek(lba * 2048)
    data = f.read(min(size, 1 << 20))
    out, pos = [], 0
    while pos < len(data):
        n = data[pos]
        if n == 0:
            pos = (pos // 2048 + 1) * 2048
            continue
        rec = data[pos:pos + n]
        nm = rec[33:33 + rec[32]].decode("latin-1").split(";")[0]
        if nm not in ("\x00", "\x01"):
            out.append((nm, struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0], bool(rec[25] & 2)))
        pos += n
    return out


def _iso_find(f, parts):
    """(lba, size) of a file inside an ISO 9660 image, by path parts, or None."""
    f.seek(16 * 2048)
    pvd = f.read(2048)
    lba, size = struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0]
    for i, want in enumerate(parts):
        hit = next((e for e in _iso_entries(f, lba, size) if e[0].upper() == want.upper()), None)
        if not hit or (hit[3] != (i < len(parts) - 1)):
            return None
        lba, size = hit[1], hit[2]
    return lba, size


def _sfo_value(f, parts, key):
    """One text value (like TITLE_ID) from a PARAM.SFO file inside an ISO 9660 image, or ''."""
    hit = _iso_find(f, parts)
    if not hit:
        return ""
    f.seek(hit[0] * 2048)
    d = f.read(min(hit[1], 65536))
    if d[:4] != b"\0PSF":
        return ""
    kt, dt, n = struct.unpack_from("<III", d, 8)
    for i in range(n):
        ko, fmt, ln, mx, do = struct.unpack_from("<HHIII", d, 20 + i * 16)
        if d[kt + ko:d.index(b"\0", kt + ko)] == key.encode():
            return d[dt + do:dt + do + ln].split(b"\0")[0].decode("latin-1")
    return ""


def _ps3_title_id(f):
    """The title id (like BCUS98119) from PS3_GAME/PARAM.SFO of a PS3 disc image, or ''."""
    return _sfo_value(f, ["PS3_GAME", "PARAM.SFO"], "TITLE_ID")


def _psp_disc_id(f):
    """The disc id (like ULUS10391) from PSP_GAME/PARAM.SFO of a PSP disc image, or ''."""
    return _sfo_value(f, ["PSP_GAME", "PARAM.SFO"], "DISC_ID")


KNOWN_PSP = {"ULUS10391": "Monster Hunter Freedom Unite (USA)", "ULES01213": "Monster Hunter Freedom Unite (Europe)", "ULUS10567": "The 3rd Birthday (USA)"}
KNOWN_GBA = {"AFXE": "Final Fantasy Tactics Advance (USA)", "AFXP": "Final Fantasy Tactics Advance (Europe)", "AFXJ": "Final Fantasy Tactics Advance (Japan)"}
KNOWN_3DS = {"0004000000030100": "Kid Icarus: Uprising (USA)"}


def _identify_gba(path, base):
    """A Game Boy Advance ROM: the 4-letter game code at 0xAC, checked by the fixed byte 0x96 at 0xB2."""
    with open(path, "rb") as f:
        h = f.read(0xC0)
    if len(h) < 0xC0 or h[0xB2] != 0x96 or not re.fullmatch(rb"[A-Z0-9]{4}", h[0xAC:0xB0]):
        return None
    code = h[0xAC:0xB0].decode("ascii")
    return dict(base, kind="gba", id=code, label=KNOWN_GBA.get(code, "GBA game (%s, %s)" % (code, h[0xA0:0xAC].rstrip(b"\0").decode("latin-1"))))


def _identify_3ds(path, base):
    """A Nintendo 3DS cartridge image (.3ds / .cci): its 8-byte title id, and whether it is decrypted."""
    with open(path, "rb") as f:
        h = f.read(0x130)
        if len(h) < 0x130 or h[0x100:0x104] != b"NCSD":
            return None
        tid = "%016X" % struct.unpack_from("<Q", h, 0x108)[0]
        off = struct.unpack_from("<I", h, 0x120)[0] * 0x200
        f.seek(off + 0x188)
        flags = f.read(8)
    dec = len(flags) == 8 and bool(flags[7] & 4)
    return dict(base, kind="3ds", id=tid, decrypted=dec, label=KNOWN_3DS.get(tid, "3DS game (%s)" % tid) + ("" if dec else " (encrypted)"))


def _identify_stfs(path, base):
    """An Xbox 360 package (Xbox Live Arcade game, title update, DLC): the title id at 0x360, and for add-ons the name inside."""
    with open(path, "rb") as f:
        h = f.read(0x2000)
    if len(h) < 0x364 or h[:4] not in (b"LIVE", b"PIRS", b"CON "):
        return None
    tid = "%08X" % struct.unpack_from(">I", h, 0x360)[0]
    ctype = struct.unpack_from(">I", h, 0x344)[0]
    nm = lambda off: h[off:off + 0x80].decode("utf-16-be", "ignore").strip("\0 ")
    display, title = nm(0x411), nm(0x1691)
    label = "Xbox 360 package (title %s)" % tid
    if ctype == 0x2 and display:  # marketplace content: an add-on or episode
        label = "%s (add-on for %s)" % (display, title or KNOWN_X360.get(tid, tid))
    return dict(base, kind="xbox360pkg", id=tid, label=label, display=display if ctype == 0x2 else "", title_name=title)


def _ps1_serial(path):
    """The serial (like SLPS-00215) of a PlayStation disc image: a .bin (raw 2352-byte sectors) or a plain 2048-byte .iso, or ''."""
    with open(path, "rb") as f:
        head = f.read(16)
        raw = head[:12] == b"\x00" + b"\xff" * 10 + b"\x00"
        ss, off = (2352, 24) if raw else (2048, 0)

        def sec(n):
            f.seek(n * ss + off)
            return f.read(2048)
        pvd = sec(16)
        if pvd[1:6] != b"CD001":
            return ""
        lba, size = struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0]
        data = b"".join(sec(lba + i) for i in range(min((size + 2047) // 2048, 16)))
        pos = 0
        while pos < len(data):
            n = data[pos]
            if n == 0:
                pos = (pos // 2048 + 1) * 2048
                continue
            rec = data[pos:pos + n]
            if rec[33:33 + rec[32]].decode("latin-1").upper().startswith("SYSTEM.CNF"):
                txt = sec(struct.unpack_from("<I", rec, 2)[0]).decode("latin-1", "replace")
                m = re.search(r"cdrom:\\?([A-Z]{4})_(\d{3})\.(\d{2})", txt, re.I)
                return "%s-%s%s" % (m.group(1).upper(), m.group(2), m.group(3)) if m else ""
            pos += n
    return ""


def p_is_pkg(path):
    """True for a file with no extension, between 1 MB and 4 GB, that starts like an Xbox 360 package."""
    try:
        if not (1 << 20) < os.path.getsize(path) < (4 << 30):
            return False
        with open(path, "rb") as f:
            return f.read(4) in (b"LIVE", b"PIRS", b"CON ")
    except OSError:
        return False


def scan_for_isos(folders, limit=60):
    """Find likely disc images (>100 MB, .iso/.img) in a few folders, two levels deep, and identify them."""
    seen, out = set(), []
    for root in folders:
        if not os.path.isdir(root):
            continue
        base_depth = root.rstrip("/\\").count(os.sep)
        for dirpath, dirs, files in os.walk(root):
            if dirpath.count(os.sep) - base_depth >= 3:
                dirs[:] = []
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            if MARKERS and dirpath not in seen and MARKERS & {f.lower() for f in files}:  # an installed game folder
                seen.add(dirpath)
                out.append(identify(dirpath))
                dirs[:] = []
                continue
            for fn in files:
                if "." not in fn and p_is_pkg(os.path.join(dirpath, fn)):
                    p = os.path.join(dirpath, fn)
                    if p not in seen:
                        seen.add(p)
                        out.append(identify(p))
                    continue
                if fn.lower().endswith((".nsp", ".xci", ".nsz", ".xcz", ".nup", ".obb", ".pkg", ".glb")) or fn.lower() == "prod.keys":
                    p = os.path.join(dirpath, fn)
                    if p not in seen:
                        seen.add(p)
                        out.append(identify(p))
                    continue
                if fn.lower().endswith((".gdi", ".chd")) or (fn.lower().endswith(".cue") and fn.lower() not in FILE_NAMES):
                    p = os.path.join(dirpath, fn)
                    if p not in seen:
                        seen.add(p)
                        r = identify(p)
                        if r["kind"] != "unknown" or fn.lower().endswith((".gdi", ".chd")):
                            out.append(r)
                    continue
                if fn.lower().endswith((".iso", ".img", ".bin", ".rvz", ".wia", ".wbfs", ".ciso", ".gcm", ".gba", ".3ds", ".cci", ".mpq", ".pak", ".pk3", ".wad", ".o2r", ".apk", ".xapk", ".apks", ".apkm", ".ipa", ".jar", ".z64", ".v64", ".n64", ".sfc", ".smc", ".zip", ".cue")):
                    p = os.path.join(dirpath, fn)
                    try:
                        if fn.lower().endswith(".zip"):
                            if p in seen or not (100 << 10) < os.path.getsize(p) < (400 << 20):
                                continue
                            seen.add(p)
                            r = identify(p)
                            if r["kind"] == "file":
                                out.append(r)
                            elif r.get("zip") and not any(o.get("id") and o["id"] == r["id"] and o["kind"] == r["kind"] for o in out):
                                out.append(r)
                            continue
                        if p in seen or os.path.getsize(p) < (0 if fn.lower().endswith(".cue") else 256 << 10 if fn.lower().endswith((".sfc", ".smc")) else 4 << 20 if fn.lower().endswith((".z64", ".v64", ".n64")) else 1 << 20 if fn.lower().endswith((".gba", ".mpq", ".pak", ".pk3", ".wad", ".o2r", ".apk", ".xapk", ".apks", ".apkm", ".ipa", ".jar")) else 100 << 20):
                            continue
                    except OSError:
                        continue
                    seen.add(p)
                    out.append(identify(p))
                    if len(out) >= limit:
                        return out
    covered = {x for r in out for x in r.get("files", [])[1:]}
    return [r for r in out if r["path"] not in covered]


def find_extras(folders, pattern):
    """Files whose name starts with pattern (title updates have no extension), searched shallowly."""
    out = []
    for root in folders:
        if not os.path.isdir(root):
            continue
        base_depth = root.rstrip("/\\").count(os.sep)
        for dirpath, dirs, files in os.walk(root):
            if dirpath.count(os.sep) - base_depth >= 3:
                dirs[:] = []
            for fn in files:
                if fn.upper().startswith(pattern.upper()):
                    out.append(os.path.join(dirpath, fn))
    return out
