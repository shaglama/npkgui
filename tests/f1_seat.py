#!/usr/bin/env python3
"""WP-F1I-12, WP-F1I-13 (AT-F1I-16): the console host with its devices from a logind that is played here. It asks for its session, its control and its devices in this order; when another session comes to the front it says that it has stopped only after it
has; and every end is a clean one. With a real kernel, a real screen and real keyboards it is tests/vm_console.py."""

import os
import select
import subprocess
import time

import suite
from bus_side import Variant, dbus, player as bus_player, services

program = suite.Program(suite.ROOT / "tests/seat_player.npk")
LOGIN, SESSION = services.LOGIN, services.SESSION
FACE = LOGIN + ".Session"
CARD = (1, 3)                                                   # /dev/null for a screen: only its number counts here


class SystemBus(bus_player.Bus):
    socket = None                                               # until somebody comes

    def write(self, data, files=[]):
        """Who has gone doesn't hear an answer, and that is nobody's mistake"""
        try:
            super().write(data, files)
        except BrokenPipeError:
            self.socket.setblocking(False)


class Login(services.Desktop):
    """The system bus with logind, and a console program"""

    def __init__(self, there=True, seat="seat0", refused={}, silent=(), env={}):
        self.calls, self.refused, self.held, self.hold, self.devices, self.number, self.handles, self.own_handles = [], dict(refused), [], set(silent), [], 100, [], False
        self.system, self.session, self.seat, self.unanswered = SystemBus(), None, seat, []
        self.system.names = {LOGIN: ":1.1"} if there else {}
        self.p = subprocess.Popen([f"{program.prefix}.O2", "1"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env={k: v for k, v in os.environ.items() if k != "XDG_SESSION_ID"} | {
            "DBUS_SYSTEM_BUS_ADDRESS": self.system.address, "DBUS_SESSION_BUS_ADDRESS": "unix:path=/nowhere", "AT_SPI_BUS_ADDRESS": "", "NPKGUI_SEAT": "logind", "NPKGUI_SCREEN": "/dev/null", "NPKGUI_DATA_DIR": str(suite.ROOT / "assets")} | env)
        os.set_blocking(self.p.stdout.fileno(), False)
        self.text = b""
        self.first = self.said()

    def serve(self, bus, m) -> bool:
        if m.interface == "org.freedesktop.DBus.Properties" and not self.seat:
            bus.answer(m, "a{sv}", {"Id": Variant("s", "c1"), "Seat": Variant("(so)", ("", "/")), "Active": Variant("b", False), "VTNr": Variant("u", 0)}, sender=":1.1")
            self.calls.append(m)
            return True
        return super().serve(bus, m)

    def said(self, seconds: float = 20) -> list[str]:
        """What it says until its next dot, or its end"""
        end = time.monotonic() + seconds
        while b".\n" not in self.text and self.p.poll() is None:
            self.pump(self.system)
            select.select([self.p.stdout], [], [], 0.002)
            self.text += self.p.stdout.read() or b""
            assert time.monotonic() < end, (self.text, self.calls[-3:])
        self.text += self.p.stdout.read() or b""
        one, _, self.text = self.text.partition(b".\n")
        return one.decode().splitlines()

    def does(self, what: str) -> list[str]:
        self.p.stdin.write(what.encode() + b"\n")
        self.p.stdin.flush()
        said = self.said()
        for _ in range(3):
            self.pump(self.system)
        return said

    def asked(self, *names: str) -> list[tuple]:
        """Which of these were called since the last time, and with what"""
        out = [(m.member, *m.body) for m in self.calls if not names or m.member in names]
        self.calls.clear()
        return out

    def signal(self, member: str, signature: str, *body, files=()) -> None:
        self.system.send(dbus.SIGNAL, signature, list(body), list(files), ":1.1", path=SESSION, interface=FACE, member=member)

    def end(self) -> None:
        self.p.stdin.close()
        assert self.p.wait(10) == 0, self.p.returncode
        if self.system.socket:
            self.system.socket.close()
        self.system.close()
        for f in self.devices:
            os.close(f)


def away_and_back():
    d = Login()
    assert d.first == [f"screen {CARD[0]}:{CARD[1]}".replace("1:", "226:") + " path 0", "awake"], d.first
    calls = d.asked("GetSessionByPID", "Activate", "TakeControl", "TakeDevice")
    assert [c[0] for c in calls[:3]] == ["GetSessionByPID", "Activate", "TakeControl"] and calls[2][1] is False and ("TakeDevice", 226, CARD[1]) in calls and all(c[0] == "TakeDevice" for c in calls[3:]), calls
    assert len(set(calls)) == len(calls) and {c[1] for c in calls[3:]} <= {226, 13}, calls
    for _ in range(3):
        d.signal("PauseDevice", "uus", 226, CARD[1], "pause")
        # It is told at once; the other session may come when nothing is drawn any more
        assert d.does("turn") == ["asleep"] and d.asked("PauseDeviceComplete") == []
        assert d.does("draw") == [] and d.asked("PauseDeviceComplete") == [("PauseDeviceComplete", 226, CARD[1])]
        assert d.does("draw") == [] and d.asked("PauseDeviceComplete") == []
        d.signal("ResumeDevice", "uuh", 226, CARD[1], 0, files=[d.file(b"again")])
        assert d.does("turn") == ["awake"]
    # Somebody has taken it without asking: there is nothing to answer
    d.signal("PauseDevice", "uus", 226, CARD[1], "force")
    assert d.does("turn") == ["asleep"] and d.does("draw") == [] and d.asked("PauseDeviceComplete") == []
    d.signal("ResumeDevice", "uuh", 226, CARD[1], 0, files=[d.file(b"again")])
    assert d.does("turn") == ["awake"]
    # Devices that aren't ours are nobody's business
    d.signal("PauseDevice", "uus", 226, 77, "pause")
    d.signal("PauseDevice", "uus", 13, 9999, "force")
    assert d.does("turn") == [] and d.does("draw") == [] and d.asked("PauseDeviceComplete") == []
    assert d.does("switch 4") == [] and d.asked("SwitchTo") == [("SwitchTo", 4)]
    d.does("end")
    assert [c for c in d.asked("ReleaseDevice", "ReleaseControl") if c[1:2] != (13,)] == [("ReleaseDevice", 226, CARD[1]), ("ReleaseControl",)]
    d.end()


def no_seat():
    """Each of these says why, and none of them waits for long"""
    for why, how in (("there is no system bus", {"env": {"DBUS_SYSTEM_BUS_ADDRESS": "unix:path=/nowhere"}}), ("this program is in no session", {"refused": {"GetSessionByPID": LOGIN + ".NoSessionForPID", "GetSession": LOGIN + ".NoSuchSession"}}),
                     ("another program has the screen", {"refused": {"TakeControl": "org.freedesktop.DBus.Error.AccessDenied"}}), ("this session has no screen", {"seat": ""}),
                     ("logind has no screen", {"refused": {"TakeDevice": "org.freedesktop.DBus.Error.AccessDenied"}}), ("this program is in no session", {"there": False}), ("logind doesn't answer", {"silent": ["TakeControl"]})):
        began = time.monotonic()
        d = Login(**how)
        assert len(d.first) == 1 and d.first[0].startswith(f"no seat: {why}"), (why, d.first)
        assert time.monotonic() - began < 15, why
        d.end()


def gone():
    """Logind ends, or the session does: the program hears of it once"""
    for how in "session", "bus":
        d = Login()
        if how == "bus":
            d.system.socket.close()
            d.pump = lambda bus: 0
        else:
            d.system.signal(":1.1", "/org/freedesktop/login1", LOGIN + ".Manager", "SessionRemoved", "so", "39", SESSION)
        assert d.does("turn") == ["lost"] and d.does("turn") == [] and d.does("draw") == [] and d.does("end") == [], how
        d.end()


if __name__ == "__main__":
    away_and_back()
    no_seat()
    gone()
    print("WP-F1I-13 PASS: a console program without rights of its own gets its screen from logind, makes room for other sessions in time, and says why when it gets none")
