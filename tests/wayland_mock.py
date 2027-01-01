"""A compositor for the tests. It checks every request against the protocol, and answers as the test wants.

    with Mock(tmp) as w:
        p = w.start([...])
        w.until(lambda: w.windows)
"""

import mmap
import os
from pathlib import Path
import select
import socket
import struct
import subprocess
import tempfile
import time

from wayland_side import ENDS, Line, Objects, PROTOCOL, Wrong, packed

GLOBALS = {"wl_compositor": 6, "wl_shm": 1, "wl_seat": 9, "wl_output": 4, "xdg_wm_base": 6, "wl_data_device_manager": 3, "wp_viewporter": 1, "wp_fractional_scale_manager_v1": 1, "wp_cursor_shape_manager_v1": 1, "zxdg_decoration_manager_v1": 1,
           "xdg_activation_v1": 1, "zxdg_exporter_v2": 1, "zwp_text_input_manager_v3": 1, "zwp_primary_selection_device_manager_v1": 1}
MADE_BY_US = {"wl_data_offer", "zwp_primary_selection_offer_v1"}


class Surface:
    def __init__(self, number):
        self.number, self.role, self.shell, self.gone = number, None, None, False
        self.buffer = None              # what is shown
        self.next = {}                  # what the next commit changes
        self.frames = []                # callbacks that wait
        self.commits = 0                # with a picture
        self.width = self.height = self.scale = None
        self.damage = []
        self.state = {}
        self.configured = []            # serials with sizes that are not answered yet
        self.acked = None


class Mock:
    def __init__(self, without=(), versions=None, size=(0, 0), states=(), seat=3, auto=True, log=False, screens=1):
        self.folder = tempfile.mkdtemp(prefix="npkgui-wl-")
        os.chmod(self.folder, 0o700)
        self.globals = {i + 1: [n, v] for i, (n, v) in enumerate({**{n: v for n, v in GLOBALS.items() if n not in without}, **(versions or {})}.items())}
        for k in range(1, screens):
            self.globals[100 + k] = ["wl_output", 4]
        self.size, self.states, self.seat_bits, self.auto, self.log = size, states, seat, auto, log
        self.door = socket.socket(socket.AF_UNIX)
        self.door.bind(self.folder + "/wayland-7")
        self.door.listen()
        self.sock, self.player, self.lines, self.text = None, None, [], b""
        self.reset()

    def reset(self):
        self.objects, self.line = Objects(), Line()
        self.surfaces, self.windows, self.popups, self.pools, self.buffers = {}, [], [], {}, {}
        self.calls, self.serial, self.next_server, self.registry, self.screen_of = [], 100, 0xFF000000, None, {}
        self.positioners, self.planes = {}, {}
        self.tape, self.marks, self.files_sent = b"", [], []      # everything that was said, with the places of `mark`

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.player and self.player.poll() is None:
            self.player.kill()
        if self.player:
            self.player.wait()
            for f in (self.player.stdin, self.player.stdout):
                f.close()
        for f in (self.sock, self.door):
            if f:
                f.close()
        for f in self.line.files:
            os.close(f)
        for _, m in self.pools.values():
            m.close()
        os.unlink(self.folder + "/wayland-7")
        os.rmdir(self.folder)

    # --- The program
    def start(self, command, env=None):
        clean = {k: v for k, v in os.environ.items() if k not in ("WAYLAND_DISPLAY", "WAYLAND_SOCKET", "DISPLAY", "XDG_ACTIVATION_TOKEN")}
        self.player = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={**clean, "XDG_RUNTIME_DIR": self.folder, "WAYLAND_DISPLAY": "wayland-7", "XCOMPOSEFILE": "/nowhere", **(env or {})})
        os.set_blocking(self.player.stdout.fileno(), False)
        self.door.settimeout(10)
        self.sock, _ = self.door.accept()
        return self.player

    def say(self, line: str):
        self.player.stdin.write(line.encode() + b"\n")
        self.player.stdin.flush()

    def heard(self, kind=None):
        """The lines of the player since the last time, as [name, window, {...}]; only those of one kind, and the others stay."""
        out, rest = [], []
        for l in self.lines:
            (out if kind is None or l[0] == kind else rest).append(l)
        self.lines = rest
        return out

    def read_player(self):
        try:
            data = os.read(self.player.stdout.fileno(), 1 << 20)
        except BlockingIOError:
            return
        self.text += data
        *whole, self.text = self.text.split(b"\n")
        for l in whole:
            w = l.decode().split(" ")
            self.lines.append([w[0], int(w[1]) if len(w) > 1 and w[1].lstrip("-").isdigit() else None, {k: (v if k == "text" else int(v)) for k, _, v in (x.partition("=") for x in w[2:] if "=" in x)}])

    # --- Both together
    def until(self, done=None, seconds=5.0, what=""):
        """Takes what comes until `done` says so; without one for that long."""
        end = time.monotonic() + seconds
        while True:
            if done and done():
                return
            left = end - time.monotonic()
            if left <= 0:
                if done:
                    raise AssertionError(f"waited in vain {what}; the last requests: {self.calls[-5:]}, and lines: {self.lines[-5:]}")
                return
            files = [self.player.stdout] + ([self.sock] if self.sock else [])
            ready, _, _ = select.select(files, [], [], min(left, 0.25))
            if self.player.stdout in ready:
                self.read_player()
                if not self.sock and self.player.poll() is not None:
                    return
            if self.sock in ready:
                try:
                    more = self.line.take(self.sock)
                except ConnectionError:
                    more = False
                if not more:
                    self.sock.close()
                    self.sock = None
                    continue
                for target, number, body in self.line.messages():
                    kind = self.objects.all.get(target, ["?"])[0]
                    name, values = self.objects.parts(target, number, body, self.line.files, True)
                    self.take(kind, target, name, values)

    def settle(self):
        """Everything that is under way has arrived on both sides."""
        self.until(seconds=0.03)
        for _ in range(5):                              # but something may move all the time
            n = len(self.calls)
            self.until(seconds=0.02)
            if len(self.calls) == n:
                break

    def round(self):
        """Everything that was sent until now is known to the program, too."""
        self.pings = getattr(self, "pings", 0) + 1
        self.send(self.first("xdg_wm_base"), "ping", 500000 + self.pings)
        self.until(lambda: self.calls and [500000 + self.pings] in self.called("xdg_wm_base", "pong"), what="for the answer to a ping")

    def called(self, interface, name):
        return [c[3] for c in self.calls if c[0] == interface and c[2] == name]

    def first(self, interface):
        return next((n for n, k in self.objects.all.items() if k[0] == interface), None)

    # --- What we say
    def send(self, target, name, *values):
        interface, version = self.objects.all[target]
        for number, (n, since, shape) in enumerate(PROTOCOL[interface]["events"]):
            if n == name:
                if since > version:
                    return
                body, files = packed(shape, values)
                if self.log:
                    print("<-", interface, name, values)
                self.tape += struct.pack("<II", target, (8 + len(body)) << 16 | number) + body
                self.files_sent += [len(self.tape)] * len(files)
                try:
                    socket.send_fds(self.sock, [struct.pack("<II", target, (8 + len(body)) << 16 | number) + body], files)
                except ConnectionError:         # it has gone, and the next look at the socket says so
                    pass
                return
        raise AssertionError(name)

    def mark(self):
        self.marks.append(len(self.tape))

    def next(self):
        self.serial += 1
        return self.serial

    def gone(self, number):
        self.objects.dead.pop(number, None)
        self.send(1, "delete_id", number)

    def configure(self, s, width, height, states=()):
        if s.role[0] == "xdg_toplevel":
            self.send(s.role[1], "configure", width, height, b"".join(struct.pack("<I", x) for x in states))
        else:
            self.send(s.role[1], "configure", s.place[0], s.place[1], width, height)
        serial = self.next()
        s.configured.append((serial, width, height, tuple(states)))
        self.send(s.shell, "configure", serial)

    def show_frame(self, s):
        """The screen has shown it: the callbacks are called."""
        frames, s.frames = s.frames, []
        for f in frames:
            self.send(f, "done", int(time.monotonic() * 1000) & 0xFFFFFFFF)
            del self.objects.all[f]
            self.gone(f)

    def release(self, b):
        if b in self.objects.all and self.buffers[b]["busy"]:
            self.buffers[b]["busy"] = False
            self.send(b, "release")

    def offer(self, interface, device, kinds):
        """A new offer with these kinds: its number."""
        number, self.next_server = self.next_server, self.next_server + 1
        self.objects.all.pop(number, None)
        self.send(device, "data_offer", number)
        self.objects.all[number] = [interface, self.objects.all[device][1]]
        for k in kinds:
            self.send(number, "offer", k)
        return number

    def pixel(self, s, x, y):
        b = self.buffers[s.buffer]
        o = b["offset"] + y * b["stride"] + x * 4
        return b["memory"][o:o + 4]

    # --- What they ask
    def take(self, kind, target, name, v):
        self.calls.append((kind, target, name, v))
        if self.log:
            print("->", kind, target, name, v)
        o = self.objects.all
        if name in ENDS:
            self.objects.end(target)
            if kind not in MADE_BY_US:
                self.gone(target)
        if kind == "wl_display" and name == "sync":
            self.send(v[0], "done", self.serial)
            del o[v[0]]
            self.gone(v[0])
        elif name == "get_registry":
            self.registry = v[0]
            for n, (i, version) in self.globals.items():
                self.send(v[0], "global", n, i, version)
        elif name == "bind":
            i, version, number = v[1]
            if self.globals[v[0]][0] != i or version > self.globals[v[0]][1]:
                raise Wrong(f"bind {v}")
            if i == "wl_seat":
                self.seat = number
                self.send(number, "capabilities", self.seat_bits)
                self.send(number, "name", "seat0")
            elif i == "wl_output":
                self.screen_of[v[0]] = number
                self.send(number, "geometry", 0, 0, 300, 200, 0, "Mock", "Screen", 0)
                self.send(number, "mode", 1, 1280, 800, 60000)
                self.send(number, "scale", 1)
                self.send(number, "done")
            elif i == "zwp_linux_dmabuf_v1" and version < 4:
                for form in (0x34325241, 0x34325258):   # AR24 and XR24, in rows
                    self.send(number, "modifier", form, 0, 0)
            elif i == "wl_shm":
                self.send(number, "format", 0)
                self.send(number, "format", 1)
        elif name == "create_surface":
            self.surfaces[v[0]] = Surface(v[0])
        elif name == "create_pool":
            size = os.fstat(v[1]).st_size
            assert 0 < v[2] <= size, f"a pool of {v[2]} bytes in a file of {size}"
            self.pools[v[0]] = (v[1], mmap.mmap(v[1], v[2], prot=mmap.PROT_READ))
            os.close(v[1])
        elif name == "create_buffer":
            number, offset, width, height, stride, form = v
            memory = self.pools[target][1]
            assert form in (0, 1) and width > 0 and height > 0 and stride >= 4 * width and offset >= 0 and offset + stride * height <= len(memory), v
            self.buffers[number] = {"memory": memory, "offset": offset, "width": width, "height": height, "stride": stride, "busy": False}
        elif kind == "zwp_linux_buffer_params_v1" and name == "add":
            self.planes.setdefault(target, []).append(v)
        elif kind == "zwp_linux_buffer_params_v1" and name == "create_immed":
            number, width, height, form, flags = v
            (f, plane, offset, stride, high, low), = self.planes.pop(target)
            assert form in (0x34325241, 0x34325258) and plane == high == low == flags == 0, v
            size = os.lseek(f, 0, os.SEEK_END)
            memory = mmap.mmap(f, size, prot=mmap.PROT_READ)
            os.close(f)
            assert offset + stride * height <= size, v
            self.buffers[number] = {"memory": memory, "offset": offset, "width": width, "height": height, "stride": stride, "busy": False, "handed": True}
        elif kind == "wl_buffer" and name == "destroy":
            assert not self.buffers[target]["busy"], "a buffer that is still shown is destroyed"
        elif kind == "xdg_wm_base" and name == "get_xdg_surface":
            self.surfaces[v[1]].shell = v[0]
        elif kind == "xdg_wm_base" and name == "create_positioner":
            self.positioners[v[0]] = {}
        elif kind == "xdg_positioner":
            self.positioners[target][name] = v
        elif kind == "xdg_surface" and name == "get_toplevel":
            s = self.of_shell(target)
            s.role = ("xdg_toplevel", v[0])
            self.windows.append(s)
        elif kind == "xdg_surface" and name == "get_popup":
            s = self.of_shell(target)
            s.role, s.parent, s.positioner, s.place = ("xdg_popup", v[0]), self.of_shell(v[1]), dict(self.positioners[v[2]]), (0, 0)
            self.popups.append(s)
        elif kind == "xdg_surface" and name == "ack_configure":
            s = self.of_shell(target)
            known = [c for c in s.configured if c[0] == v[0]]
            assert known, f"ack of {v[0]}, which was not asked or is answered"
            s.configured = [c for c in s.configured if c[0] > v[0]]
            s.next["acked"] = known[0]
        elif kind == "xdg_surface" and name == "set_window_geometry":
            self.of_shell(target).next["geometry"] = tuple(v)
        elif kind == "wp_viewporter" and name == "get_viewport":
            self.surfaces[v[1]].viewport = v[0]
        elif kind == "wp_viewport" and name == "set_destination":
            next(s for s in self.surfaces.values() if getattr(s, "viewport", None) == target and not s.gone).next["destination"] = tuple(v)
        elif kind == "wp_fractional_scale_manager_v1" and name == "get_fractional_scale":
            self.surfaces[v[1]].fraction = v[0]
        elif kind == "zxdg_decoration_manager_v1" and name == "get_toplevel_decoration":
            next(s for s in self.windows if s.role[1] == v[1]).decoration = v[0]
        elif kind == "zxdg_exporter_v2":
            self.send(v[0], "handle", "handle-of-it")
        elif kind == "wl_surface":
            self.on_surface(self.surfaces[target], name, v)

    def of_shell(self, shell):
        return next(s for s in self.surfaces.values() if s.shell == shell and not s.gone)          # numbers are used again

    def on_surface(self, s, name, v):
        if name == "attach":
            s.next["buffer"] = v[0]
        elif name in ("damage", "damage_buffer"):
            s.next.setdefault("damage", []).append((name, *v))
        elif name == "frame":
            s.frames.append(v[0])
        elif name == "set_buffer_scale":
            s.next["scale"] = v[0]
        elif name == "destroy":
            s.buffer and self.buffers[s.buffer].update(busy=False)
            for f in s.frames:
                self.objects.all.pop(f, None)
                self.gone(f)
            s.frames = []
            s.gone = True
        elif name == "commit":
            new, s.next = s.next, {}
            if s.role is None and s.shell is None:      # a pointer
                s.state.update(new)
                return
            if "buffer" not in new and s.buffer is None:
                assert not getattr(s, "begun", False), "a second commit without a picture"
                s.begun = True
                if self.auto:
                    if s.role[0] == "xdg_toplevel":
                        self.configure(s, *self.size, self.states)
                    else:
                        size = s.positioner["set_size"]
                        self.configure(s, *size)
                return
            s.state.update(new)
            if "acked" in new:
                s.acked = new["acked"]
            if "buffer" in new:
                assert s.acked, "a picture before the first configure is answered"
                before, s.buffer = s.buffer, new["buffer"]
                b = self.buffers[s.buffer]
                assert not b["busy"] or s.buffer == before, "a picture that is still shown is used again"
                b["busy"] = True
                s.commits += 1
                if s.commits == 1 and len(self.marks) == 1:
                    self.mark()
                s.damage = new.get("damage", [])
                assert s.damage, "a picture without damage"
                if before and before != s.buffer:
                    self.release(before)
            _, w, h, states = s.acked
            b = self.buffers[s.buffer]
            d = s.state.get("destination") or (b["width"] // s.state.get("scale", 1), b["height"] // s.state.get("scale", 1))
            g = s.state["geometry"]
            assert g[0] >= 0 and g[1] >= 0 and g[0] + g[2] <= d[0] and g[1] + g[3] <= d[1], f"the window {g} isn't inside of its picture {d}"
            if 1 in states or 2 in states:              # maximized or full: the size is an order
                assert (g[2], g[3]) == (w, h), f"{g} for a window that has to have {w} x {h}"
            s.shown = d
            if self.auto:
                self.show_frame(s)
