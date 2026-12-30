"""Minimal Xbox 360 disc image (XISO / XGD) reader: identify the title and extract files. Standard library only."""
import os, struct

SECTOR = 2048
MAGIC = b"MICROSOFT*XBOX*MEDIA"
# where the game partition starts: raw XGD1, XGD2, XGD3, or already trimmed (0)
BASES = (0x0, 0xFD90000, 0x2080000, 0x18300000)


class XisoError(Exception):
    pass


class Entry:
    __slots__ = ("path", "is_dir", "sector", "size")

    def __init__(self, path, is_dir, sector, size):
        self.path, self.is_dir, self.sector, self.size = path, is_dir, sector, size


class XIso:
    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        self.total = os.fstat(self.f.fileno()).st_size
        self.base = None
        for b in BASES:
            self.f.seek(b + 0x10000)
            if self.f.read(len(MAGIC)) == MAGIC:
                self.base = b
                break
        if self.base is None:
            self.f.close()
            raise XisoError("not an Xbox 360 disc image")
        root, rsize = struct.unpack("<II", self.f.read(8))
        self.root = (root, rsize)

    def close(self):
        self.f.close()

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    def _read(self, sector, size):
        self.f.seek(self.base + sector * SECTOR)
        data = self.f.read(size)
        if len(data) != size:
            raise XisoError("the image is shorter than its directory says (incomplete copy?)")
        return data

    def _dir(self, sector, size):
        if size == 0 or size > 64 << 20:
            return []
        data = self._read(sector, size)
        out, stack, seen = [], [0], set()
        while stack:
            off = stack.pop()
            if off in seen or off + 14 > len(data):
                continue
            seen.add(off)
            left, right, start, fsize, attr, nlen = struct.unpack_from("<HHIIBB", data, off)
            if left == 0xFFFF and right == 0xFFFF and start == 0xFFFFFFFF:
                continue
            name = data[off + 14: off + 14 + nlen].decode("latin-1")
            out.append((name, bool(attr & 0x10), start, fsize))
            if left:
                stack.append(left * 4)
            if right:
                stack.append(right * 4)
        return out

    def walk(self):
        """Every file and folder as Entry(path, is_dir, sector, size), parents first."""
        todo = [("", self.root[0], self.root[1])]
        while todo:
            prefix, sector, size = todo.pop(0)
            for name, is_dir, start, fsize in sorted(self._dir(sector, size)):
                p = prefix + name
                yield Entry(p, is_dir, start, fsize)
                if is_dir:
                    todo.append((p + "/", start, fsize))

    def find(self, path):
        want = path.lower()
        for e in self.walk():
            if e.path.lower() == want:
                return e
        return None

    def open_entry(self, e):
        return EntryReader(self, e)

    def title_id(self):
        """The 8-hex-digit title ID from default.xex, or None."""
        e = self.find("default.xex")
        if not e or e.size < 0x100:
            return None
        data = self._read(e.sector, min(e.size, 0x4000))
        if data[:4] != b"XEX2":
            return None
        count = struct.unpack_from(">I", data, 0x14)[0]
        for i in range(min(count, 64)):
            hid, val = struct.unpack_from(">II", data, 0x18 + i * 8)
            if hid == 0x00040006 and val + 16 <= len(data):
                return "%08X" % struct.unpack_from(">I", data, val + 12)[0]
        return None


class EntryReader:
    """File-like reader over one file inside the image (for streaming it to the console)."""

    def __init__(self, iso, e):
        self.iso, self.e, self.pos = iso, e, 0

    def read(self, n=-1):
        left = self.e.size - self.pos
        n = left if n is None or n < 0 else min(n, left)
        if n <= 0:
            return b""
        self.iso.f.seek(self.iso.base + self.e.sector * SECTOR + self.pos)
        data = self.iso.f.read(n)
        self.pos += len(data)
        return data

    def seek(self, pos, whence=0):
        self.pos = pos if whence == 0 else self.pos + pos if whence == 1 else self.e.size + pos
        return self.pos

    def tell(self):
        return self.pos
