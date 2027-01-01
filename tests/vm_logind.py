#!/usr/bin/env python3
"""WP-F1I-12, 13 on a real kernel with the real systemd (AT-F1I-16): a virtual machine in which an ordinary user has logged in at the first terminal and starts the gallery. Nobody may open the keyboards but logind, which hands them and the
screen out, takes them away while another terminal is in front, and puts the terminal in order even when the gallery is killed. This machine's /usr is in there, to read only; of its settings and its files nothing is.

    NPKGUI_KERNEL=vmlinuz python3 tests/vm_logind.py

What it needs is what tests/vm_console.py needs, and busybox and systemd. Without them there is nothing to run, and it says so."""

from compression import zstd
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

from vm_console import H, KERNEL, Machine, W, becomes, far_from, program, same, suite, without_window

NEEDED = ["/usr/lib/systemd/systemd", "/usr/lib/systemd/systemd-logind", "/usr/lib/systemd/systemd-udevd", "/usr/bin/dbus-daemon"]
PAM = next(Path("/usr/lib").glob("*/security/pam_systemd.so"), None)
missing = [n for n in NEEDED if not os.access(n, os.X_OK)] + ["busybox"] * (not shutil.which("busybox")) + ["pam_systemd.so"] * (PAM is None)
missing += ["9p in QEMU"] * (b"virtio-9p-pci" not in subprocess.run(["qemu-system-x86_64", "-device", "help"], capture_output=True).stdout)
if missing:
    print(f"VM with logind skipped: {', '.join(missing)} not found")
    sys.exit()

# The first program: it loads the drivers, and makes a root of what is here and of the /usr of the machine outside
INIT = """#!/bin/busybox sh
b=/bin/busybox
$b mkdir -p /proc /sys /dev /new
$b mount -t proc proc /proc; $b mount -t sysfs sys /sys; $b mount -t devtmpfs dev /dev
for m in /drivers/*; do $b insmod $m || echo "no $m"; done
$b mount -t tmpfs -o mode=755 root /new
$b cp -a /root/. /new/
$b mkdir -p /new/usr /new/var /new/run /new/tmp /new/proc /new/sys /new/dev /new/home/somebody
$b chmod 1777 /new/tmp
$b chown 1000:1000 /new/home/somebody
$b mount -t 9p -o trans=virtio,version=9p2000.L,ro,msize=262144,cache=loose usr /new/usr || echo "no /usr"
for d in bin sbin lib lib64; do [ -e /new/usr/$d ] && $b ln -s usr/$d /new/$d; done
exec $b switch_root /new /usr/lib/systemd/systemd
"""
ETC = {
    "passwd": "root:x:0:0::/:/bin/sh\nmessagebus:x:101:101::/:/bin/false\npolkitd:x:102:102::/:/bin/false\nsomebody:x:1000:1000::/home/somebody:/bin/sh\n",
    "group": "root:x:0:\nmessagebus:x:101:\npolkitd:x:102:\nsomebody:x:1000:\ntty:x:5:\n" + "".join(f"{n}:x:{200 + i}:{'somebody' if n == 'dialout' else ''}\n" for i, n in enumerate(
        "dialout video input render kvm disk lp cdrom audio sgx tape floppy kmem clock plugdev netdev adm systemd-journal utmp".split())),
    "nsswitch.conf": "passwd: files\ngroup: files\n", "machine-id": "0123456789abcdef0123456789abcdef\n", "hostname": "machine\n", "fstab": "",
    "pam.d/seat": f"auth required pam_permit.so\naccount required pam_permit.so\nsession required pam_systemd.so class=user-light\n",
    "pam.d/systemd-user": "auth required pam_permit.so\naccount required pam_permit.so\nsession required pam_permit.so\n",
    "systemd/logind.conf": "[Login]\nNAutoVTs=0\nReserveVT=0\n",
    "systemd/system/seat.target": "[Unit]\nRequires=basic.target\nWants=systemd-logind.service seat.service\nAfter=basic.target\nAllowIsolate=yes\n",
    "systemd/system/seat.service": """[Unit]
After=systemd-logind.service systemd-udev-trigger.service
Wants=systemd-logind.service
[Service]
User=somebody
PAMName=seat
TTYPath=/dev/tty1
StandardInput=tty
StandardOutput=file:/dev/ttyS0
StandardError=file:/dev/ttyS1
Environment=NPKGUI_DATA_DIR=/npk/assets
ExecStart=/bin/sh /npk/life
""",
}
# The first gallery is killed when the test says so, the second one ends by itself
LIFE = """echo
udevadm settle
/npk/vm_console session &
read x < /dev/ttyS0
kill -9 $!
wait $! 2> /dev/null
echo KILLED
read x < /dev/ttyS0
/npk/vm_console session
echo LEFT $?
"""


class LoggedIn(Machine):
    """A machine that systemd starts, with somebody at its first terminal"""
    append = "loglevel=5 panic=1 systemd.unit=seat.target systemd.show_status=0 systemd.log_target=console systemd.firstboot=no systemd.mask=systemd-sysusers.service systemd.condition_needs_update=0"
    devices = ["-virtfs", "local,path=/usr,mount_tag=usr,security_model=none,readonly=on,multidevs=remap"]

    def fill(self, root: Path) -> None:
        drivers, seen = root / "drivers", []
        drivers.mkdir()
        for name in "9p", "9pnet_virtio", "virtio-gpu", "virtio_input":
            for line in subprocess.run(["/usr/sbin/modprobe", "--show-depends", name], capture_output=True, text=True, check=True).stdout.splitlines():
                if line.startswith("insmod") and (path := Path(line.split()[1])) not in seen:
                    seen.append(path)
                    data = path.read_bytes()
                    (drivers / f"{len(seen):02}{path.name.split('.')[0]}.ko").write_bytes(zstd.decompress(data) if path.suffix == ".zst" else data)
        (root / "bin").mkdir()
        shutil.copy(shutil.which("busybox"), root / "bin/busybox")
        (root / "init").write_text(INIT)
        (root / "init").chmod(0o755)
        for name, text in ETC.items():
            f = root / "root/etc" / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        (root / "root/npk").mkdir()
        (root / "root/npk/life").write_text(LIFE)
        shutil.copy(f"{program.prefix}.O2", root / "root/npk/vm_console")
        shutil.copytree(suite.ROOT / "assets", root / "root/npk/assets")


def starts(m: Machine) -> None:
    """The gallery has its devices from logind, although it may open none of them"""
    m.until("devices", 120)
    _, seated, _, screens, _, user = m.until("seat").split()[:6]
    assert (seated, user) == ("1", "1000") and int(screens) >= 1, (seated, screens, user)
    found = {}
    while (line := m.until("")) != "READY":
        if line.startswith("device "):
            found[int(line.split()[3])] = line.split()[4]
    assert {1, 2, 4} <= set(found), found


def main():
    with tempfile.TemporaryDirectory(prefix="npkvm-") as folder:
        m = LoggedIn(folder)
        try:
            began = time.monotonic()
            starts(m)
            began = time.monotonic() - began
            first = without_window("full", W, H)
            gallery = lambda got: got[:2] == (W, H) and got[2][:30] == first[2][:30]
            text, _ = becomes(m, gallery, "the gallery doesn't come"), None
            # To another terminal and back, more than once: nothing is stuck, and what is typed in between isn't heard
            m.touch([(300, 433)])
            m.touch([(300, 477)])
            strip = lambda p: [r[3 * 232:3 * 478] for r in p[2][468:486]]
            words = lambda t: strip(without_window(f"full\nclick 300 477\ntype {t}", W, H))
            m.key("a")
            for turn, typed in enumerate(("a", "ab", "abb")):
                want = words(typed)
                becomes(m, lambda got: strip(got) == want, f"the field doesn't have {typed}")
                m.key("ctrl", "alt", "f2")
                becomes(m, lambda got: far_from(got[2], first[2]) > 5, "nobody has gone to another terminal")
                m.key("x")
                m.key("ctrl", "alt", "f1")
                becomes(m, gallery, "nobody has come back")
                if turn < 2:
                    m.key("b")
            # A keyboard that comes later is logind's to give, too
            m.tell("device_add", driver="virtio-tablet-pci", id="late", bus="slot1")
            was = m.screen()
            dark = lambda rows: sum(sum(r[3 * 896:3 * 920]) for r in rows[696:724])

            def heard(now):
                m.send({"type": "abs", "data": {"axis": "x", "value": 32767 * 900 // W}}, {"type": "abs", "data": {"axis": "y", "value": 32767 * 700 // H}})
                return dark(now[2]) != dark(was[2])
            becomes(m, heard, "the new device is not heard")
            # Killed: the terminal has text again, and the keys go there
            m.line.sendall(b"x\n")
            m.until("KILLED")
            becomes(m, lambda now: far_from(now[2], first[2]) > 5, "the terminal has no text after the gallery was killed")
            m.key("ctrl", "alt", "f2")
            time.sleep(0.5)
            m.key("ctrl", "alt", "f1")
            time.sleep(0.5)
            # Somebody else may have it all now, and ends as it should
            m.line.sendall(b"x\n")
            starts(m)
            becomes(m, gallery, "the gallery doesn't come again")
            m.key("ctrl", "q")
            ended = m.until("ENDED").split()
            assert ended[3] == "0" and int(ended[1]) > 0, ended
            becomes(m, lambda now: far_from(now[2], first[2]) > 5, "the terminal has no text")
            m.line.sendall(b"x\n")
            assert m.until("LEFT") == "LEFT 0"
            log = (m.folder / "log").read_text(errors="replace")
            bad = [l for l in log.splitlines() if re.search(r"WARNING:|BUG:|Oops|Call Trace|\*ERROR\*", l)]
            assert not bad, bad
            print(f"WP-F1I-13 PASS: on Linux {platform.release()} with systemd, somebody without rights has the screen and the keys from logind {began:.0f} s after the start of the machine; three times to another terminal and back, a device that comes later, a gallery that is killed and another one, and the kernel has nothing to complain of")
        except AssertionError:
            if to := os.environ.get("NPKGUI_PICTURES"):
                shutil.copy(m.folder / "picture", to) if (m.folder / "picture").exists() else None
                shutil.copy(m.folder / "log", to)
            raise
        finally:
            m.vm.kill()
            m.vm.wait()


if __name__ == "__main__":
    main()
