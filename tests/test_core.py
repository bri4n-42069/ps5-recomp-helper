import io, os, struct, sys, tempfile, threading, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ps5helper import disc, engine, games
from ps5helper.xiso import XIso, SECTOR


def dirent(left, right, start, size, attr, name):
    b = struct.pack("<HHIIBB", left, right, start, size, attr, len(name)) + name.encode()
    return b + b"\xff" * ((-len(b)) % 4)


def build_xiso(title_id, extra_size=3000):
    """A tiny valid XISO: default.xex (with an XEX2 header holding title_id) + folder 'data' containing 'a.bin'."""
    xex = bytearray(b"\x00" * 0x400)
    xex[0:4] = b"XEX2"
    struct.pack_into(">I", xex, 0x14, 1)
    struct.pack_into(">II", xex, 0x18, 0x00040006, 0x100)
    struct.pack_into(">I", xex, 0x100 + 12, int(title_id, 16))
    a = os.urandom(extra_size)
    # directory tree: root has entries default.xex, data(dir)
    root_sec, data_sec, xex_sec, a_sec = 33, 34, 35, 36
    e_xex = dirent(0, 0, xex_sec, len(xex), 0x20, "default.xex")
    e_data = dirent(0, 0, data_sec, SECTOR, 0x10, "data")
    # root: first entry 'default.xex' with right -> 'data'
    off_data = len(e_xex) // 4
    e_xex = dirent(0, off_data, xex_sec, len(xex), 0x20, "default.xex")
    root = (e_xex + e_data).ljust(SECTOR, b"\xff")
    sub = dirent(0, 0, a_sec, len(a), 0x20, "a.bin").ljust(SECTOR, b"\xff")
    img = bytearray(37 * SECTOR + 4 * SECTOR)
    img[0x10000:0x10000 + 20] = b"MICROSOFT*XBOX*MEDIA"
    struct.pack_into("<II", img, 0x10014, root_sec, len(root))
    img[root_sec * SECTOR:root_sec * SECTOR + SECTOR] = root
    img[data_sec * SECTOR:data_sec * SECTOR + SECTOR] = sub
    img[xex_sec * SECTOR:xex_sec * SECTOR + len(xex)] = xex
    img[a_sec * SECTOR:a_sec * SECTOR + len(a)] = a
    return bytes(img), a


class FakeConsole:
    def __init__(self):
        self.files, self.dirs = {}, {"/data/homebrew/PPSA99214", "/data/homebrew/PPSA54107"}

    def exists(self, p): return p in self.dirs
    def find_app(self, t):
        from ps5helper.ps5 import HOMEBREW_ROOTS
        return next((r + "/" + t for r in HOMEBREW_ROOTS if r + "/" + t in self.dirs), None)
    def makedirs(self, p):
        cur = ""
        for part in [x for x in p.split("/") if x]:
            cur += "/" + part; self.dirs.add(cur)
    def upload(self, fp, remote, size, progress=None, cancel=None):
        data = fp.read(); self.files[remote] = data
        if progress: progress(len(data), size)
        return "sent"
    def close(self): pass


class Core(unittest.TestCase):
    def test_xiso_identify_walk_extract(self):
        img, a = build_xiso("4D5307F1")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "g.iso"); open(p, "wb").write(img)
            info = disc.identify(p)
            self.assertEqual((info["kind"], info["id"]), ("xbox360", "4D5307F1"))
            self.assertEqual(info["label"], "Fable II")
            with XIso(p) as x:
                paths = sorted(e.path for e in x.walk())
                self.assertEqual(paths, ["data", "data/a.bin", "default.xex"])
                self.assertEqual(x.open_entry(x.find("data/a.bin")).read(), a)
            g = games.BY_ID["fable2"]
            self.assertTrue(games.match_disc(g, info))
            self.assertFalse(games.match_disc(games.BY_ID["saintsrow"], info))

    def test_extract_job_streams_files(self):
        img, a = build_xiso("4D5307F1")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "g.iso"); open(p, "wb").write(img)
            info = disc.identify(p); con = FakeConsole(); job = engine.Job()
            engine._extract(job, dict(games.BY_ID["fable2"], target="/data/homebrew/PPSA99214"), info, [], con)
            self.assertEqual(con.files["/data/homebrew/PPSA99214/data/a.bin"], a)
            self.assertIn("/data/homebrew/PPSA99214/default.xex", con.files)
            self.assertIn("/data/homebrew/PPSA99214/data", con.dirs)

    def test_extract_skips_folders_and_puts_update_in_app_folder(self):
        img, _ = build_xiso("54510866")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "w.iso"); open(p, "wb").write(img)
            tu = os.path.join(d, "tu00000005_00000000"); open(tu, "wb").write(b"tu2")
            info = disc.identify(p); con = FakeConsole(); job = engine.Job()
            game = dict(games.BY_ID["wweallstars"], target="/h/PPSA92111/Assets", app_dir="/h/PPSA92111", skip=["data"])  # 'data' stands in for $SystemUpdate
            engine._extract(job, game, info, [tu], con)
            self.assertIn("/h/PPSA92111/Assets/default.xex", con.files)
            self.assertNotIn("/h/PPSA92111/Assets/data/a.bin", con.files)             # the skipped folder is not sent
            self.assertEqual(con.files["/h/PPSA92111/tu00000005_00000000"], b"tu2")  # the update goes beside the app, not in Assets

    def test_ps3_disc_title_id(self):
        def rec(name, lba, size, isdir):
            nb = name.encode(); n = 33 + len(nb); n += n % 2
            r = bytearray(n); r[0] = n; struct.pack_into("<I", r, 2, lba); struct.pack_into("<I", r, 10, size); r[25] = 2 if isdir else 0; r[32] = len(nb); r[33:33 + len(nb)] = nb
            return bytes(r)
        sfo = bytearray(b"\0PSF" + struct.pack("<IIII", 0x101, 0x24, 0x2D, 1)); sfo += struct.pack("<HHIII", 0, 0x204, 10, 16, 0); sfo += b"TITLE_ID\0" + b"BCUS98125\0"
        img = bytearray(60 * 2048)
        img[0x8000:0x8006] = b"\x01CD001"; img[0x8000 + 158:0x8000 + 162] = struct.pack("<I", 20); img[0x8000 + 166:0x8000 + 170] = struct.pack("<I", 2048)
        img[20 * 2048:21 * 2048] = rec("PS3_GAME", 21, 2048, True).ljust(2048, b"\0")
        img[21 * 2048:22 * 2048] = rec("PARAM.SFO;1", 22, len(sfo), False).ljust(2048, b"\0")
        img[22 * 2048:22 * 2048 + len(sfo)] = sfo
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "if2.iso"); open(p, "wb").write(img)
            info = disc.identify(p)
            self.assertEqual((info["kind"], info["id"]), ("ps3", "BCUS98125"))
            self.assertTrue(games.match_disc(games.BY_ID["infamous"], info))
            self.assertFalse(games.match_disc(games.BY_ID["saintsrow"], info))

    def test_ps1_bin_serial(self):
        def rec(name, lba, size):
            nb = name.encode(); n = 33 + len(nb); n += n % 2
            r = bytearray(n); r[0] = n; struct.pack_into("<I", r, 2, lba); struct.pack_into("<I", r, 10, size); r[32] = len(nb); r[33:33 + len(nb)] = nb
            return bytes(r)
        cnf = b"BOOT = cdrom:\\SCUS_942.54;1\r\n"
        img = bytearray(30 * 2352)
        for i in range(30):
            img[i * 2352:i * 2352 + 12] = b"\x00" + b"\xff" * 10 + b"\x00"
        def put(n, data): img[n * 2352 + 24:n * 2352 + 24 + len(data)] = data
        pvd = bytearray(2048); pvd[0] = 1; pvd[1:6] = b"CD001"; struct.pack_into("<I", pvd, 158, 20); struct.pack_into("<I", pvd, 166, 2048)
        put(16, bytes(pvd)); put(20, rec("SYSTEM.CNF;1", 21, len(cnf)).ljust(2048, b"\0")); put(21, cnf)
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "l.bin"); open(p, "wb").write(img)
            info = disc.identify(p)
            self.assertEqual((info["kind"], info["id"]), ("ps1", "SCUS-94254"))
            self.assertTrue(games.match_disc(games.BY_ID["legaia"], info))
            self.assertFalse(games.match_disc(games.BY_ID["policenauts"], info))

    def test_copy_job_renames_and_adds_extras(self):
        img, _ = build_xiso("545107D1")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "sr1.iso"); open(p, "wb").write(img)
            tu = os.path.join(d, "TU_1A521UH_0000000000000"); open(tu, "wb").write(b"tu")
            info = disc.identify(p); con = FakeConsole(); job = engine.Job()
            engine._copy(job, dict(games.BY_ID["saintsrow"], target="/data/homebrew/PPSA54107/install"), info, [tu], con)
            t = "/data/homebrew/PPSA54107/install/"
            self.assertEqual(con.files[t + "sr1.iso"], img); self.assertEqual(con.files[t + "TU_1A521UH_0000000000000"], b"tu")

    def test_gc_and_unknown(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "mk.iso"); b = bytearray(0x100); b[:6] = b"GM4E01"; struct.pack_into(">I", b, 0x1C, 0xC2339F3D); open(p, "wb").write(b)
            self.assertEqual(disc.identify(p)["id"], "GM4E01")
            q = os.path.join(d, "x.iso"); open(q, "wb").write(b"\0" * 5000)
            self.assertEqual(disc.identify(q)["kind"], "unknown")

    def test_find_app_on_second_drive(self):
        con = FakeConsole(); con.dirs.add("/mnt/ext1/homebrew/PPSA54107")
        self.assertEqual(con.find_app("PPSA54107"), "/data/homebrew/PPSA54107")
        con.dirs.discard("/data/homebrew/PPSA54107")
        self.assertEqual(con.find_app("PPSA54107"), "/mnt/ext1/homebrew/PPSA54107")

    def test_queue_runs_in_order_and_cancels(self):
        import time
        order = []
        def runner(job):
            order.append(job.id); time.sleep(0.15)
            if job.game_id == "gta4":
                job.error = {"message": "boom", "kind": "error"}
        q = engine.Queue(runner=runner, limit=1)
        disc_a, disc_b, disc_c = ({"path": "/x/%s.iso" % n, "label": n} for n in "abc")
        a = q.add("saintsrow", disc_a, [], {}); b = q.add("gta4", disc_b, [], {}); c = q.add("fable2", disc_c, [], {})
        self.assertIsNone(q.add("saintsrow", disc_a, [], {}))          # duplicate refused
        q.cancel(c.id)                                                   # cancelled while still queued
        deadline = time.time() + 5
        while time.time() < deadline and any(j.status in ("queued", "running") for j in q.jobs): time.sleep(0.05)
        self.assertEqual([j.status for j in q.jobs], ["done", "failed", "cancelled"])
        self.assertEqual(order, [a.id, b.id])

    def test_gta4_rejects_other_xbox_discs(self):
        img, _ = build_xiso("4D5307F1")  # a Fable II disc, padded to GTA IV's size class
        fable = {"kind": "xbox360", "id": "4D5307F1", "size": 7835492352}
        self.assertIsNone(games.match_disc(games.BY_ID["gta4"], fable))
        gta = {"kind": "xbox360", "id": "545407F2", "size": 7835492352}
        self.assertTrue(games.match_disc(games.BY_ID["gta4"], gta))

    def test_resume_only_if_prefix_matches(self):
        from ps5helper.ps5 import Console
        data = os.urandom(3 << 20)
        class C(Console):
            def __init__(self, remote): self.remote = remote; self.sent = None; self.ftp = self
            def remote_size(self, p): return len(self.remote) if p.endswith(".part") else 0
            def read_remote(self, p, off, n): return self.remote[off:off + n]
            def storbinary(self, cmd, fp, bs, cb, rest=None):
                self.sent = (rest or 0, fp.read()); self.remote = self.remote[:rest or 0] + self.sent[1]
            def rename(self, a, b): self.renamed = (a, b)
            def delete(self, p): pass
        good = C(data[:1 << 21]); good.upload(io.BytesIO(data), "/x", len(data))
        self.assertEqual(good.sent[0], 1 << 21)                      # matching partial: resumed
        self.assertEqual(good.renamed, ("/x.part", "/x"))            # and only renamed into place once complete
        bad = C(os.urandom(1 << 21)); bad.upload(io.BytesIO(data), "/x", len(data))
        self.assertEqual((bad.sent[0], len(bad.sent[1])), (0, len(data)))   # different partial: restarted

    def test_n64_formats_convert_and_identify(self):
        rom = b"\x80\x37\x12\x40" + os.urandom((1 << 20) + 4)
        v64 = bytearray(len(rom)); v64[0::2], v64[1::2] = rom[1::2], rom[0::2]
        n64 = bytearray(len(rom)); n64[0::4], n64[1::4], n64[2::4], n64[3::4] = rom[3::4], rom[2::4], rom[1::4], rom[0::4]
        self.assertEqual(disc.to_z64(bytes(v64), "v64"), rom); self.assertEqual(disc.to_z64(bytes(n64), "n64"), rom)
        with tempfile.TemporaryDirectory() as d:
            for name, data, fmt in (("a.z64", rom, "z64"), ("b.v64", bytes(v64), "v64")):
                p = os.path.join(d, name); open(p, "wb").write(data)
                info = disc.identify(p); self.assertEqual((info["kind"], info["format"]), ("n64", fmt))
            import hashlib
            self.assertEqual(disc.identify(os.path.join(d, "b.v64"))["id"], hashlib.sha1(rom).hexdigest())

    def test_zip_with_one_rom_is_unpacked_safely(self):
        import zipfile
        rom = b"\x80\x37\x12\x40" + os.urandom((1 << 20) + 8)
        with tempfile.TemporaryDirectory() as d:
            ok = os.path.join(d, "a.zip"); z = zipfile.ZipFile(ok, "w"); z.writestr("../../evil/Game.z64", rom); z.writestr("notes.txt", "x"); z.close()
            two = os.path.join(d, "b.zip"); z = zipfile.ZipFile(two, "w"); z.writestr("a.z64", rom); z.writestr("b.z64", rom); z.close()
            out = disc.unzip_rom(ok)
            self.assertTrue(out and os.path.exists(out) and ".." not in out and open(out, "rb").read() == rom)  # name inside the zip never becomes a path
            self.assertIsNone(disc.unzip_rom(two))                                                            # two ROMs: ambiguous, refused
            self.assertEqual(disc.identify(ok)["kind"], "n64")

    def test_extras_lookup(self):
        info = {"kind": "xbox360", "id": "545107D1", "size": 1}
        ex = games.extras_for(games.BY_ID["saintsrow"], info)
        self.assertEqual(ex[0]["pattern"], "TU_1A521UH")



class WiiDiscTest(unittest.TestCase):
    def test_wii_plain_and_rvz(self):
        import struct, tempfile, os
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        head = bytearray(0x80); head[:6] = b"RWLE01"; head[0x18:0x1C] = struct.pack(">I", 0x5D1C9EA3)
        open(d + "/a.iso", "wb").write(bytes(head) + b"\0" * 64)
        r = bytearray(0x200); r[:4] = b"RVZ\x01"; r[0x58:0xD8] = bytes(head).replace(b"RWLE01", b"SB4E01")
        open(d + "/b.rvz", "wb").write(bytes(r))
        a, b = disc.identify(d + "/a.iso"), disc.identify(d + "/b.rvz")
        self.assertEqual((a["kind"], a["id"]), ("wii", "RWLE01"))
        self.assertEqual((b["kind"], b["id"]), ("wii", "SB4E01"))
        self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, b)], ["smg2faceship"])
        open(d + "/c.iso", "wb").write(open(d + "/a.iso", "rb").read().replace(b"RWLE01", b"SB4E01"))
        self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, disc.identify(d + "/c.iso"))], [])


class LogNotesTest(unittest.TestCase):
    def test_log_notes(self):
        from ps5helper import status
        text = "2026-12-30 01:02:03 booting\n2026-12-30 01:02:04 found a title update, but not the Title Update 6 this build is made for\n2026-12-30 01:02:05 loading default.xex\n"
        self.assertEqual(status.log_notes(text), ["found a title update, but not the Title Update 6 this build is made for"])


class RecipeShapeTest(unittest.TestCase):
    def test_every_recipe_is_well_formed(self):
        import re
        from ps5helper import games
        seen = set()
        for g in games.GAMES:
            gid = g["id"]
            self.assertNotIn(gid, seen, "duplicate recipe " + gid)
            seen.add(gid)
            self.assertTrue(re.fullmatch(r"[A-Za-z0-9._-]{3,20}", g["title"]), gid)
            self.assertTrue(g.get("discs") or g.get("method") == "guide", gid)
            for d in g["discs"]:
                self.assertIn("kind", d, gid)
                self.assertTrue(d.get("label"), gid)
            for rule_holder in g.get("check") or []:
                self.assertTrue(rule_holder.get("label"), gid)
                self.assertTrue(rule_holder.get("installed"), gid)
            for lst in (g.get("extras") or {}).values():
                for e in lst:
                    self.assertTrue(e.get("label"), gid)
                    self.assertIn("pattern", e, gid)
            self.assertTrue(g.get("after"), gid)


class CueTest(unittest.TestCase):
    def test_make_cue(self):
        from ps5helper import engine
        c = engine.make_cue("Disc 1.bin", 2352 * 1000)
        self.assertIn('FILE "Disc 1.bin" BINARY', c)
        self.assertIn("MODE2/2352", c)
        self.assertIn("MODE1/2048", engine.make_cue("a.iso", 2048 * 1000))


class NewKindsTest(unittest.TestCase):
    def test_gba_3ds_stfs_psp(self):
        import struct, tempfile, os
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        g = bytearray(0x200); g[0xA0:0xAC] = b"FFTA\0\0\0\0\0\0\0\0"; g[0xAC:0xB0] = b"AFXE"; g[0xB2] = 0x96
        open(d + "/a.gba", "wb").write(bytes(g))
        r = disc.identify(d + "/a.gba"); self.assertEqual((r["kind"], r["id"]), ("gba", "AFXE"))
        self.assertEqual([x["id"] for x in games.GAMES if games.match_disc(x, r)], ["ffta"])
        c = bytearray(0x1000); c[0x100:0x104] = b"NCSD"; struct.pack_into("<Q", c, 0x108, 0x0004000000030100); struct.pack_into("<I", c, 0x120, 1); c[0x200 + 0x188 + 7] = 4
        open(d + "/k.3ds", "wb").write(bytes(c))
        r = disc.identify(d + "/k.3ds"); self.assertEqual((r["kind"], r["id"], r["decrypted"]), ("3ds", "0004000000030100", True))
        self.assertEqual([x["id"] for x in games.GAMES if games.match_disc(x, r)], ["kidicarus"])
        c[0x200 + 0x188 + 7] = 0
        open(d + "/e.3ds", "wb").write(bytes(c))
        self.assertEqual([x["id"] for x in games.GAMES if games.match_disc(x, disc.identify(d + "/e.3ds"))], [])
        p = bytearray(0x400); p[:4] = b"LIVE"; struct.pack_into(">I", p, 0x360, 0x584108FF)
        open(d + "/PKG0123456789ABCDEF", "wb").write(bytes(p))
        r = disc.identify(d + "/PKG0123456789ABCDEF"); self.assertEqual((r["kind"], r["id"]), ("xbox360pkg", "584108FF"))
        self.assertEqual([x["id"] for x in games.GAMES if games.match_disc(x, r)], ["geometrywars2"])


class FolderRecipeTest(unittest.TestCase):
    def test_folder_identified_and_sent_marker_last(self):
        import os, tempfile, threading
        from ps5helper import disc, games, engine
        d = tempfile.mkdtemp()
        g = os.path.join(d, "Blur"); os.makedirs(g + "/data/sub")
        for n, b in (("Blur.exe", b"x" * 10), ("data/a.bin", b"a" * 5), ("data/sub/b.bin", b"b" * 7)):
            open(os.path.join(g, n), "wb").write(b)
        r = disc.identify(g)
        self.assertEqual((r["kind"], r["size"]), ("folder", 22))
        ids = sorted(x["id"] for x in games.GAMES if games.match_disc(x, r))
        self.assertEqual(ids, ["blur5", "blursahin"])
        sent, made = [], []

        class Con:
            def makedirs(self, p): made.append(p)

        class Job:
            cancel = threading.Event()
            def step(self, *a): pass
            def say(self, *a): pass
            def set_progress(self, *a): pass
        real = engine._upload_files
        engine._upload_files = lambda job, con, items: sent.extend(i[1] for i in items)
        game = dict(games.BY_ID["blur5"], target=games.BY_ID["blur5"]["target_abs"])
        try:
            engine._copy_folder(Job(), game, r, Con())
        finally:
            engine._upload_files = real
        self.assertEqual(sent[-1], "/data/Blur5/base/Blur.exe")
        self.assertIn("/data/Blur5/base/data/sub/b.bin", sent)
        self.assertIn("/data/Blur5/base/data/sub", made)

    def test_file_kind(self):
        import os, tempfile
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        open(d + "/DIABDAT.MPQ", "wb").write(b"z" * 10)
        r = disc.identify(d + "/DIABDAT.MPQ")
        self.assertEqual([x["id"] for x in games.GAMES if games.match_disc(x, r)], ["diablo"])


class MobileKindTest(unittest.TestCase):
    def test_apk_matching(self):
        import tempfile, zipfile
        from ps5helper import disc, games
        d = tempfile.mkdtemp()

        def apk(name, pkg):
            with zipfile.ZipFile(d + "/" + name, "w") as z:
                z.writestr("AndroidManifest.xml", b"\x03\x00" + pkg.encode("utf-16-le") + b"\x00" * 8)
                z.writestr("classes.dex", b"x" * 200000)
            return disc.identify(d + "/" + name)
        ids = lambda r: sorted(g["id"] for g in games.GAMES if games.match_disc(g, r))
        r = apk("a.apk", "com.kiloo.subwaysurf")
        self.assertEqual((r["kind"], r["id"]), ("apk", "com.kiloo.subwaysurf"))
        self.assertIn("subway", ids(r)); self.assertNotIn("crossyroad", ids(r)); self.assertIn("sonicboom", ids(r))
        r2 = apk("b.apk", "com.example.unknown")
        self.assertEqual(r2["id"], "")
        self.assertIn("subway", ids(r2))


class SelfMatchTest(unittest.TestCase):
    def test_every_disc_entry_accepts_a_disc_built_from_it(self):
        from ps5helper import games
        for g in games.GAMES:
            for d in g["discs"]:
                disc = {"kind": d["kind"], "id": (d.get("ids") or [d.get("id_prefix", "") + ("00000" if d.get("id_prefix") else "")])[0], "size": d.get("size", 5 << 30), "name": "x" + (d.get("exts") or [".iso"])[0],
                        "rev": d.get("rev", 0), "discno": d.get("discno", 0), "title": (d.get("titles") or [""])[0], "region": (d.get("regions") or [""])[0], "system": "chd", "entries": list(d.get("markers", [])), "decrypted": True}
                for k in ("sha1", "sha256", "md5", "n64code", "crc32"):
                    pl = d.get(k + "s")
                    if pl:
                        disc[k] = pl[0]
                m = games.match_disc(g, disc)
                self.assertTrue(m, "%s: %s does not accept a disc built from it" % (g["id"], d["label"]))


class ArcadeZipTest(unittest.TestCase):
    def test_zip_by_name(self):
        import tempfile
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        open(d + "/daytona.zip", "wb").write(b"PK" + b"0" * 5000)
        r = disc.identify(d + "/daytona.zip")
        self.assertEqual((r["kind"], r["id"]), ("file", "daytona.zip"))
        self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, r)], ["daytonausa"])


class Ps3FolderAndTestedTest(unittest.TestCase):
    def test_ps3_folder(self):
        import os, struct, tempfile
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        os.makedirs(d + "/PS3_GAME/USRDIR")
        open(d + "/PS3_DISC.SFB", "wb").write(b".SFB" + b"0" * 20)
        key, val = b"TITLE_ID\0", b"BCUS98119\0"
        hdr = b"\0PSF" + struct.pack("<I", 0x101) + struct.pack("<III", 20 + 16, 20 + 16 + len(key), 1)
        ent = struct.pack("<HHIII", 0, 0x204, len(val), len(val), 0)
        open(d + "/PS3_GAME/PARAM.SFO", "wb").write(hdr + ent + key + val)
        r = disc.identify(d)
        self.assertEqual((r["kind"], r["id"], r.get("dir")), ("ps3", "BCUS98119", True))
        self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, r)], ["infamous"])

    def test_tested_roundtrip(self):
        import tempfile
        from ps5helper import tested
        tested.FILE = tempfile.mkdtemp() + "/t.json"
        tested.record("smw", "setup", "x"); e = tested.record("smw", "sent")
        self.assertEqual(tested.load()["smw"]["how"], "sent")
        self.assertEqual(e["first"][:4], e["last"][:4])


class CompatReportTest(unittest.TestCase):
    def test_report_has_no_personal_data_and_community_counts(self):
        import json, os, tempfile
        from ps5helper import tested
        d = tempfile.mkdtemp()
        tested.FILE = d + "/t.json"
        tested.record("infamous", "sent", "x", {"name": "My Secret Folder Name", "kind": "ps3", "id": "BCUS98119", "size": 7381270861})
        tested.set_result("infamous", "plays", "works")
        r = tested.report("infamous", "PPSA95463", "0.1.0")
        txt = json.dumps(r)
        self.assertNotIn("Secret", txt)
        self.assertEqual((r["result"], r["file"]["id"], r["file"]["size_gb"]), ("plays", "BCUS98119", 7.4))
        os.makedirs(d + "/reports")
        json.dump(r, open(d + "/reports/a.json", "w"))
        c = tested.community(d + "/reports")["infamous"]
        self.assertEqual((c["count"], c["plays"]), (1, 1))


class FormatHintTest(unittest.TestCase):
    def test_wrong_format_is_explained(self):
        from ps5helper import games
        g = games.BY_ID["dusklight"]
        disc = {"kind": "gamecube", "id": g["discs"][0]["ids"][0], "size": 1459978240, "name": "x.rvz", "rev": 0, "discno": 0}
        self.assertIsNone(games.match_disc(g, disc))
        self.assertEqual(games.format_problem(g, disc), [".iso", ".ciso"])
        self.assertTrue(games.match_disc(g, dict(disc, name="x.ciso")))


class SnesCrcTest(unittest.TestCase):
    def test_crc32_ignores_copier_header(self):
        import tempfile, zlib
        from ps5helper import disc
        d = tempfile.mkdtemp()
        body = bytes(range(256)) * 4096
        open(d + "/a.sfc", "wb").write(body)
        open(d + "/b.smc", "wb").write(b"\0" * 512 + body)
        a, b = disc.identify(d + "/a.sfc"), disc.identify(d + "/b.smc")
        self.assertEqual(a["crc32"], b["crc32"])
        self.assertEqual(a["crc32"], "%08x" % (zlib.crc32(body) & 0xFFFFFFFF))


class SliceAndFolderIncludeTest(unittest.TestCase):
    def test_slice_reads_and_resumes(self):
        import tempfile
        from ps5helper.engine import _Slice
        d = tempfile.mkdtemp()
        open(d + "/x", "wb").write(b"0123456789" * 10)
        s = _Slice(d + "/x", 5, 20)
        self.assertEqual(s.read(8), b"56789012")
        s.seek(15)
        self.assertEqual(s.read(100), b"01234")
        self.assertEqual(s.read(5), b"")

    def test_folder_include_sends_only_listed_top_level(self):
        import os, tempfile, threading
        from ps5helper import games, engine
        d = tempfile.mkdtemp()
        for n in ("hl2/a.vpk", "platform/b.vpk", "bin/c.dll", "hl2.exe"):
            os.makedirs(os.path.dirname(os.path.join(d, n)), exist_ok=True)
            open(os.path.join(d, n), "wb").write(b"x")
        sent = []

        class C:
            def makedirs(self, p): pass

        class J:
            cancel = threading.Event()
            def step(self, *a): pass
            def say(self, *a): pass
            def set_progress(self, *a): pass
        real = engine._upload_files
        engine._upload_files = lambda job, con, items: sent.extend(i[1] for i in items)
        try:
            g = dict(games.BY_ID["hl2"], target="/t")
            engine._copy_folder(J(), g, {"path": d}, C())
        finally:
            engine._upload_files = real
        self.assertEqual(sorted(sent), ["/t/hl2/a.vpk", "/t/platform/b.vpk"])


class CdImageTest(unittest.TestCase):
    def _gdi(self, d, title, region, raw=True):
        import os
        ip = b"SEGA SEGAKATANA " + b" " * 32 + region.ljust(8).encode() + b" " * 8 + b"T-1234    " + b" " * 54 + title.ljust(128).encode()
        sec = (b"\0" + b"\xff" * 10 + b"\0" + b"\0\0\0\1" + ip.ljust(2048, b" ")) if raw else ip.ljust(2048, b" ")
        open(os.path.join(d, "track01.bin"), "wb").write(b"\0" * 4704)
        open(os.path.join(d, "track03.bin"), "wb").write(sec + b"\0" * 4704)
        open(os.path.join(d, "game.gdi"), "w").write('3\n1 0 4 2352 "track01.bin" 0\n2 450 0 2352 "track02.raw" 0\n3 45000 4 %d "track03.bin" 0\n' % (2352 if raw else 2048))
        open(os.path.join(d, "track02.raw"), "wb").write(b"\0" * 4704)

    def test_dreamcast_gdi_raw_and_cooked(self):
        import tempfile
        from ps5helper import disc, games
        for raw in (True, False):
            d = tempfile.mkdtemp()
            self._gdi(d, "ECCO THE DOLPHIN - DEFENDER OF THE FUTURE", "E", raw)
            r = disc.identify(d + "/game.gdi")
            self.assertEqual((r["kind"], r["system"]), ("cdimage", "dreamcast"), r)
            self.assertEqual(len(r["files"]), 4)
            self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, r)], ["ecco"])
            d2 = tempfile.mkdtemp()
            self._gdi(d2, "ECCO THE DOLPHIN - DEFENDER OF THE FUTURE", "JU", raw)
            self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, disc.identify(d2 + "/game.gdi"))], [])

    def test_chd_is_named_by_file(self):
        import tempfile
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        open(d + "/Shining Force III (Scenario 1).chd", "wb").write(b"MComprHD" + b"\0" * 100)
        r = disc.identify(d + "/Shining Force III (Scenario 1).chd")
        self.assertEqual([g["id"] for g in games.GAMES if games.match_disc(g, r)], ["sf3"])


class SwitchTest(unittest.TestCase):
    def _nsp(self, path, tid):
        import struct
        name = (tid + "0" * 16 + ".tik").encode() + b"\0"
        hdr = b"PFS0" + struct.pack("<III", 1, len(name), 0) + struct.pack("<QQII", 0, 4, 0, 0) + name
        open(path, "wb").write(hdr + b"abcd")

    def test_nsp_title_id_and_recipe(self):
        import tempfile
        from ps5helper import disc, games
        d = tempfile.mkdtemp()
        self._nsp(d + "/base.nsp", "010093801237C000")
        self._nsp(d + "/upd.nsp", "010093801237C800")
        self._nsp(d + "/other.nsp", "0100000000010000")
        open(d + "/prod.keys", "w").write("master_key_00 = 00\n")
        ids = lambda f: [(x["label"]) for g in games.GAMES if g["id"] == "metroiddread" for dd in g["discs"] if games.disc_matches(dd, disc.identify(d + "/" + f)) for x in [dd]]
        self.assertEqual(ids("base.nsp"), ["Metroid Dread (base game)"])
        self.assertEqual(ids("upd.nsp"), ["Metroid Dread 2.1.0 update"])
        self.assertEqual(ids("other.nsp"), [])
        self.assertEqual(ids("prod.keys"), ["Your Switch keys (prod.keys)"])

if __name__ == "__main__":
    unittest.main()
