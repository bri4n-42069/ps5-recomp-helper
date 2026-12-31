"""Find the PS5 on the network and talk to its FTP server (resumable uploads, streaming from file-like objects)."""
import ftplib
import os, json, re, socket, threading
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.join(os.path.expanduser("~"), ".ps5-recomp-helper")
CFG = os.path.join(HOME, "config.json")
FTP_PORTS = (2121, 1337, 21)      # ftpsrv, etaHEN, plain
LOADER_PORT = 9021


def load_config():
    try:
        with open(CFG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    os.makedirs(HOME, exist_ok=True)
    tmp = CFG + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
    os.replace(tmp, CFG)
    os.chmod(CFG, 0o600)  # may hold the FTP password


def port_open(ip, port, timeout=0.6):
    try:
        with socket.create_connection((ip, port), timeout):
            return True
    except OSError:
        return False


_VPN_DEV = ("tun", "tap", "wg", "ppp", "utun", "cscotun", "tailscale", "zt", "vpn", "nordlynx", "proton")


def route_device(ip):
    """The network device this computer would use to reach ip, or ''."""
    import subprocess
    try:
        out = subprocess.run(["ip", "-o", "route", "get", ip], capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return ""
    m = re.search(r"\bdev (\S+)", out)
    return m.group(1) if m else ""


def vpn_hint(ip):
    """A sentence to add to a connection error when traffic to ip would go through a VPN instead of the home network."""
    dev = route_device(ip)
    if dev and dev.lower().startswith(_VPN_DEV):
        return (" This computer sends traffic for %s through a VPN (%s), so it never reaches your PS5. "
                "Disconnect the VPN, or turn on its option to allow local network access." % (ip, dev))
    return ""


def local_subnet():
    import subprocess
    try:  # prefer a real LAN interface over a VPN tunnel that has taken the default route
        out = subprocess.run(["ip", "-4", "-o", "addr", "show", "scope", "global"], capture_output=True, text=True, timeout=3).stdout
        for line in out.splitlines():
            parts = line.split()
            dev, cidr = parts[1], parts[3]
            if not dev.lower().startswith(_VPN_DEV) and cidr.endswith("/24"):
                return cidr.rsplit(".", 1)[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        pass
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 9))  # picks the outgoing interface, sends nothing
        ip = s.getsockname()[0]
    except OSError:
        return None
    finally:
        s.close()
    return ip.rsplit(".", 1)[0]


def probe(ip):
    """What answers at ip: {'ftp': port|None, 'loader': bool}."""
    ftp = next((p for p in FTP_PORTS if port_open(ip, p)), None)
    return {"ip": ip, "ftp": ftp, "loader": port_open(ip, LOADER_PORT)}


def discover(hints=(), progress=None):
    """Try remembered addresses first, then sweep the local /24 for a console (FTP or the ELF loader open)."""
    for ip in hints:
        if ip:
            r = probe(ip)
            if r["ftp"] or r["loader"]:
                return r
    net = local_subnet()
    if not net:
        return None
    found = []

    def one(i):
        ip = "%s.%d" % (net, i)
        if port_open(ip, LOADER_PORT, 0.4) or port_open(ip, 2121, 0.4):
            found.append(probe(ip))

    with ThreadPoolExecutor(64) as ex:
        list(ex.map(one, range(1, 255)))
    return found[0] if found else None


HOMEBREW_ROOTS = ["/data/homebrew", "/mnt/ext1/homebrew", "/mnt/ext0/homebrew"] + ["/mnt/usb%d/homebrew" % i for i in range(8)]  # the folders RecompStore scans


def root_label(root):
    if root.startswith("/data"):
        return "Internal storage"
    if "/ext" in root:
        return "Extended storage (M.2)"
    m = re.search(r"usb(\d+)", root)
    return "USB drive %d" % (int(m.group(1)) + 1) if m else root


class FTPError(Exception):
    pass


class Console:
    def __init__(self, ip, port, user="anonymous", password="anonymous@"):
        self.ip, self.port, self.user, self.password = ip, port, user, password
        self.ftp = None

    def connect(self):
        try:
            f = ftplib.FTP()
            f.connect(self.ip, self.port, timeout=15)
            f.login(self.user, self.password)
            f.voidcmd("TYPE I")
        except ftplib.error_perm as e:
            raise FTPError("The console's FTP server refused the login (%s). Enter the FTP user name and password." % e)
        except (OSError, EOFError, ftplib.Error) as e:
            raise FTPError("Could not reach the console's FTP server at %s:%s (%s)." % (self.ip, self.port, e) + vpn_hint(self.ip))
        self.ftp = f
        return self

    def close(self):
        try:
            self.ftp.quit()
        except Exception:
            pass

    def exists(self, path):
        try:
            self.ftp.cwd(path)
            return True
        except ftplib.error_perm:
            return False

    def storage_devices(self):
        """The drives the store can install to: [{root, label, apps}], only the ones that are actually there."""
        out = []
        for root in HOMEBREW_ROOTS:
            base = root.rsplit("/", 1)[0] if root.startswith("/mnt/") else root
            if root.startswith("/mnt/") and not self.listdir(base):
                continue  # nothing mounted there
            apps = [n for n in self.listdir(root) if n.rstrip("/").rsplit("/", 1)[-1].startswith("PPSA")]
            if root.startswith("/mnt/") and not self.exists(root):
                continue
            out.append({"root": root, "label": root_label(root), "apps": len(apps)})
        return out

    def find_app(self, title):
        """The folder of an installed app (by title ID) on any drive the store installs to, or None."""
        for root in HOMEBREW_ROOTS:
            if self.exists(root + "/" + title):
                return root + "/" + title
        return None

    def makedirs(self, path):
        cur = ""
        for part in [p for p in path.split("/") if p]:
            cur += "/" + part
            if not self.exists(cur):
                try:
                    self.ftp.mkd(cur)
                except ftplib.error_perm as e:
                    raise FTPError("Cannot create %s on the console (%s)" % (cur, e))

    def remote_size(self, path):
        try:
            return self.ftp.size(path) or 0
        except (ftplib.error_perm, ftplib.error_reply, ValueError):
            return 0

    def listdir(self, path):
        try:
            return self.ftp.nlst(path)
        except ftplib.error_perm:
            return []

    def read_remote(self, remote, offset, length):
        """A few bytes from a file on the console, over a separate connection (so this one stays usable)."""
        f = ftplib.FTP()
        got = bytearray()

        class Enough(Exception):
            pass

        def cb(chunk):
            got.extend(chunk)
            if len(got) >= length:
                raise Enough()
        try:
            f.connect(self.ip, self.port, timeout=15)
            f.login(self.user, self.password)
            f.voidcmd("TYPE I")
            f.retrbinary("RETR " + remote, cb, rest=offset or None)
        except Enough:
            pass
        except (OSError, ftplib.Error):
            return b""
        finally:
            try:
                f.close()
            except Exception:
                pass
        return bytes(got[:length])

    def _prefix_matches(self, fp, remote, have):
        """Only resume if what is already on the console is really the start of this file (first and last megabyte)."""
        n = min(1 << 20, have)
        for off in (0, have - n):
            fp.seek(off)
            mine = fp.read(n)
            theirs = self.read_remote(remote, off, n)
            if mine != theirs:
                return False
        return True

    def upload(self, fp, remote, size, progress=None, cancel=None):
        """Stream fp (file-like with read/seek) to remote. The file is written as remote + '.part' and renamed only when complete,
        so an interrupted copy can never look like a finished one. Resumes a partial file (after checking it matches), skips a finished one."""
        final = self.remote_size(remote)
        if size and final == size:
            if progress:
                progress(size, size)
            return "skipped"
        part = remote + ".part"
        if not self.remote_size(part) and 0 < final < size:  # a partial file left by an older version: carry on from it
            try:
                self.ftp.rename(remote, part)
            except ftplib.all_errors:
                pass
        have = self.remote_size(part)
        start = have if 0 < have < size else 0
        if start and not self._prefix_matches(fp, part, have):
            start = 0  # a different or damaged partial file: send it all again, overwriting
        if size and have == size:  # everything arrived earlier but was never renamed: just finish the job
            if progress:
                progress(size, size)
            start = None
        else:
            fp.seek(start)
        sent = [start or 0]

        def cb(chunk):
            sent[0] += len(chunk)
            if progress:
                progress(sent[0], size)
            if cancel and cancel.is_set():
                raise FTPError("Cancelled")

        try:
            if start is not None:
                self.ftp.storbinary("STOR " + part, fp, 1 << 20, cb, rest=start or None)
        except ftplib.error_perm as e:
            if start:  # the server may not support resuming: start the file over
                fp.seek(0)
                sent[0] = 0
                self.ftp.storbinary("STOR " + part, fp, 1 << 20, cb)
            else:
                raise FTPError("The console refused the upload of %s (%s)" % (remote, e))
        if size and self.remote_size(part) != size:
            raise FTPError("%s did not arrive in full (%d of %d bytes). Run it again to continue." % (os.path.basename(remote), self.remote_size(part), size))
        if final:
            try:
                self.ftp.delete(remote)
            except ftplib.all_errors:
                pass
        self.ftp.rename(part, remote)
        return "finished" if start is None else "resumed" if start else "sent"
