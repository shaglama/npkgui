#!/usr/bin/env python3
"""WP-TK-06 on a real kernel (AT-TK-08): a virtual machine whose only program is the gallery on the bare console, with a keyboard, a mouse, a tablet and a touch screen by QEMU. Its screen is compared with pictures that the gallery makes
without a window; somebody types, clicks, touches, plugs a mouse in, goes to another terminal and comes back; and afterwards the terminal is as it was. Nothing of this machine's own screen and devices is used.

    NPKGUI_KERNEL=vmlinuz python3 tests/vm_console.py

The kernel has to be the one that runs here, whose modules are in /lib/modules. Distributions let only root read it in /boot; `apt-get download linux-image-$(uname -r)` and `dpkg-deb -x` give a copy. Without a kernel, QEMU or cpio there is
nothing to run, and it says so."""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import platform
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time

import suite

KERNEL = Path(os.environ.get("NPKGUI_KERNEL", f"/boot/vmlinuz-{platform.release()}"))
MODULES = Path("/lib/modules", platform.release(), "kernel")
DRIVERS = [next(MODULES.glob(f"{name}.ko*"), None) for name in ("drivers/virtio/virtio_dma_buf", "drivers/gpu/drm/virtio/virtio-gpu", "drivers/virtio/virtio_input")]
missing = [name for name in ("qemu-system-x86_64", "cpio") if not shutil.which(name)] + ["a kernel that can be read"] * (not os.access(KERNEL, os.R_OK)) + ["the kernel's modules"] * (None in DRIVERS)
if missing:
    print(f"VM skipped: {', '.join(missing)} not found")
    sys.exit()

from tk26_windows import far_from, without_window

program = suite.Program(Path(__file__).with_suffix(".npk"))
W, H = 1024, 768


class Machine:
    append = "quiet panic=1 NPKGUI_DATA_DIR=/assets"
    devices: list[str] = []

    def fill(self, root: Path) -> None:
        """What is in the machine: the gallery is its first program"""
        shutil.copy(f"{program.prefix}.O2", root / "init")
        shutil.copytree(suite.ROOT / "assets", root / "assets")
        for i, module in enumerate(DRIVERS):
            shutil.copy(module, root / f"driver{i}")

    def __init__(self, folder: str):
        self.folder = Path(folder)
        root = self.folder / "root"
        root.mkdir()
        self.fill(root)
        names = [str(p.relative_to(root)) for p in sorted(root.rglob("*"))]
        with open(self.folder / "initrd", "wb") as out:
            subprocess.run(["cpio", "-o", "-H", "newc", "--quiet"], cwd=root, input="\n".join(names).encode(), stdout=out, check=True)
        fast = ["-enable-kvm", "-cpu", "host"] if os.access("/dev/kvm", os.R_OK | os.W_OK) else []
        self.vm = subprocess.Popen(["qemu-system-x86_64", *fast, "-m", "1024", "-kernel", KERNEL.resolve(), "-initrd", "initrd", "-append", f"console=ttyS1 {self.append}", "-display", "none", "-no-reboot", "-net", "none",
                                    "-serial", "unix:line,server=on,wait=off", "-serial", "file:log", "-qmp", "unix:control,server=on,wait=off", "-vga", "none", "-device", f"virtio-gpu-pci,xres={W},yres={H}", "-device", "virtio-keyboard-pci", "-device", "virtio-mouse-pci,id=mouse",
                                    "-device", "virtio-multitouch-pci", "-device", "pcie-root-port,id=slot1", "-machine", "q35,i8042=off", *self.devices], cwd=folder, stdout=subprocess.DEVNULL, stderr=open(self.folder / "errors", "w"))
        for _ in range(200):
            if (self.folder / "line").exists() and (self.folder / "control").exists():
                break
            time.sleep(0.05)
        self.line, self.control = socket.socket(socket.AF_UNIX), socket.socket(socket.AF_UNIX)
        self.line.connect(str(self.folder / "line"))
        self.control.connect(str(self.folder / "control"))
        self.talk = self.control.makefile("rw")
        self.talk.readline()
        try:
            self.tell("qmp_capabilities")
        except OSError:
            self.vm.wait(10)
            raise AssertionError((self.folder / "errors").read_text())
        self.said = b""

    def tell(self, command: str, **arguments):
        self.talk.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
        self.talk.flush()
        while "return" not in (said := json.loads(self.talk.readline())):
            assert "error" not in said, said
        return said["return"]

    def until(self, what: str, seconds=60.0) -> str:
        self.line.settimeout(seconds)
        while True:
            lines = self.said.split(b"\n")
            for i, l in enumerate(lines[:-1]):
                if (line := l.decode(errors="replace").strip()) and line.startswith(what):
                    self.said = b"\n".join(lines[i + 1:])
                    return line
            try:
                more = self.line.recv(65536)
            except TimeoutError:
                more = b""
            assert more, f"no {what}: {self.said[-500:]} {(self.folder / 'log').read_text(errors='replace')[-1500:]}"
            self.said += more

    def send(self, *events):
        self.tell("input-send-event", events=list(events))

    def key(self, *names):
        for down in (True, False):
            for n in names if down else names[::-1]:
                self.send({"type": "key", "data": {"down": down, "key": {"type": "qcode", "data": n}}})
        time.sleep(0.02)

    def move(self, dx: int, dy: int):
        """By at most a hundred at once, as a hand would"""
        while dx or dy:
            a, b = max(-100, min(100, dx)), max(-100, min(100, dy))
            self.send({"type": "rel", "data": {"axis": "x", "value": a}}, {"type": "rel", "data": {"axis": "y", "value": b}})
            dx, dy = dx - a, dy - b
            time.sleep(0.01)

    def press(self, button="left"):
        for down in (True, False):
            self.send({"type": "btn", "data": {"down": down, "button": button}})
            time.sleep(0.05)

    def touch(self, way: list[tuple[int, int]]):
        """A finger goes along these places"""
        at = lambda x, y, kind: [{"type": "mtt", "data": {"type": kind, "slot": 0, "tracking-id": 1, "axis": a, "value": 32767 * v // n}} for a, v, n in (("x", x, W), ("y", y, H))]
        self.send({"type": "mtt", "data": {"type": "begin", "slot": 0, "tracking-id": 1, "axis": "x", "value": 0}}, *at(*way[0], "data"))
        for x, y in way[1:]:
            time.sleep(0.02)
            self.send(*at(x, y, "data"))
        time.sleep(0.05)
        self.send({"type": "mtt", "data": {"type": "end", "slot": 0, "tracking-id": -1, "axis": "x", "value": 0}})
        time.sleep(0.1)

    def screen(self) -> tuple[int, int, list[bytes]]:
        """As decoded() has it: rows of blue, green, red"""
        self.tell("screendump", filename=str(self.folder / "picture"))
        data = (self.folder / "picture").read_bytes()
        m = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data)
        w, h = int(m[1]), int(m[2])
        rows = [data[m.end() + y * 3 * w:m.end() + (y + 1) * 3 * w] for y in range(h)]
        return w, h, [b"".join(bytes((r[i + 2], r[i + 1], r[i])) for i in range(0, 3 * w, 3)) for r in rows]


def becomes(m: Machine, good, what: str, seconds=30.0):
    """Looks at the screen until it is as it should be"""
    end = time.monotonic() + seconds
    while True:
        got = m.screen()
        try:
            r = good(got)
            if r is not False:
                return got, r
        except AssertionError:
            if time.monotonic() > end:
                raise
        assert time.monotonic() < end, what
        time.sleep(0.2)


def same(got, want, but: tuple[int, int] | None, what: str):
    """Equal, apart from a square for the pointer"""
    assert got[:2] == want[:2], (what, got[:2], want[:2])
    for y, (a, b) in enumerate(zip(got[2], want[2])):
        if but and but[1] - 4 <= y < but[1] + 28:
            x0, x1 = 3 * max(but[0] - 6, 0), 3 * (but[0] + 28)
            a, b = a[:x0] + a[x1:], b[:x0] + b[x1:]
        assert a == b, f"{what}: row {y} is another one"


def main():
    with tempfile.TemporaryDirectory(prefix="npkvm-") as folder:
        m = Machine(folder)
        try:
            found = {}
            for _ in range(int(m.until("devices").split()[1])):
                _, number, _, has, span = m.until("device ").split()
                found[int(has)] = span
            assert {1, 2, 4} <= set(found) and found[4] == "0..32767", found
            m.until("READY")
            script = "full\nclick 60 158\nmove 900 700\nwait 600"
            want = without_window(script, W, H)
            first = without_window("full", W, H)
            becomes(m, lambda got: got[:2] == (W, H) and got[2][:30] == first[2][:30], "the gallery doesn't come")
            # The pointer begins in the middle. On a busy machine QEMU loses some of a mouse's way, so it may take more than one attempt from a corner
            m.move(60 - W // 2, 158 - H // 2)
            for turn in range(6):
                m.press()
                m.move(900 - 60, 700 - 158)
                try:
                    becomes(m, lambda got: same(got, want, (900, 700), "the page of colours"), "", seconds=5)
                    break
                except AssertionError:
                    if turn == 5:
                        raise
                    m.move(-2 * W, -2 * H)
                    m.move(60, 158)
            # Another terminal, where there is text, and back
            m.key("ctrl", "alt", "f2")
            becomes(m, lambda got: far_from(got[2], want[2]) > 5, "nobody has gone to another terminal")
            m.key("ctrl", "alt", "f1")
            becomes(m, lambda got: same(got, want, (900, 700), "back again"), "")
            # A finger on the screen, and typing: letters, capitals by Shift and by Caps Lock, and one that is held down
            m.touch([(60, 56)])
            m.touch([(300, 433)])
            m.touch([(300, 477)])
            for n in "h e l l o spc".split():
                m.key(n)
            m.key("shift", "w")
            m.key("caps_lock")
            m.key("x")
            m.key("caps_lock")
            m.send({"type": "key", "data": {"down": True, "key": {"type": "qcode", "data": "y"}}})
            time.sleep(1.0)
            m.send({"type": "key", "data": {"down": False, "key": {"type": "qcode", "data": "y"}}})
            m.key("ctrl", "a")
            m.key("ctrl", "c")
            m.key("end")
            m.key("ctrl", "v")
            m.key("home")
            # What was typed is read from the picture: it is the same as one of those with some number of y, for a held key comes as often as it does
            strip = lambda p: [r[3 * 232:3 * 478] for r in p[2][468:486]]
            with ThreadPoolExecutor(6) as pool:
                texts = list(pool.map(lambda n: strip(without_window(f"full\nclick 300 477\ntype {('hello WX' + 'y' * n) * 2}\nkey Home", W, H)), range(1, 60)))
            got, n = becomes(m, lambda got: strip(got) in texts and texts.index(strip(got)) + 1, "the field has something else")
            assert n > 5, n
            # A mouse that is plugged in later moves the pointer
            m.tell("device_add", driver="virtio-tablet-pci", id="late", bus="slot1")
            dark = lambda rows: sum(sum(r[3 * 896:3 * 920]) for r in rows[696:724])

            def heard(now):
                m.send({"type": "abs", "data": {"axis": "x", "value": 32767 * 900 // W}}, {"type": "abs", "data": {"axis": "y", "value": 32767 * 700 // H}})
                return dark(now[2]) != dark(got[2])
            becomes(m, heard, "the new mouse is not heard")
            m.tell("device_del", id="late")
            time.sleep(0.5)
            # Its end, and the terminal is one for text again, in which the keys arrive
            m.key("ctrl", "q")
            ended = m.until("ENDED").split()
            assert ended[3] == "0" and int(ended[1]) > 10, ended
            becomes(m, lambda now: far_from(now[2], got[2]) > 5, "the terminal has no text")
            m.line.sendall(b"x\n")
            m.vm.wait(30)
            print(f"WP-TK-06 PASS: the gallery on the screen of Linux {platform.release()}, with keys, a mouse, a finger, another terminal and a device that comes later; {ended[1]} pictures")
        except AssertionError:
            if folder := os.environ.get("NPKGUI_PICTURES"):
                shutil.copy(m.folder / "picture", folder)
                shutil.copy(m.folder / "log", folder)
            raise
        finally:
            m.vm.kill()
            m.vm.wait()


if __name__ == "__main__":
    main()
