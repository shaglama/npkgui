"""The desktop that npkbus's own tests play, for a whole program of ours: portal, notifications, input methods, and both buses of assistive technologies. Every call is held against the types that the real ones have. npkbus has a
`suite` of its own, so its modules are brought in under it, and this repository's comes back afterwards."""

import json
import sys
import time

import suite

FOLDER = suite.ROOT.parent / "npkbus/tests"


def bring(*names: str) -> list:
    here = {n: m for n, m in sys.modules.items() if getattr(m, "__file__", None) and str(m.__file__).startswith(f"{suite.ROOT}/tests/") and n != "__main__"}
    for n in here:
        del sys.modules[n]
    sys.path.insert(0, str(FOLDER))
    try:
        theirs = __import__("suite")
        theirs.Program = lambda source: None            # what they test isn't built for us
        return [__import__(n) for n in names]
    finally:
        sys.path.remove(str(FOLDER))
        sys.modules.update(here)


services, atspi, dbus, player, desktop = bring("wp15_services", "wp12_atspi", "dbus", "player", "desktop")
Variant = dbus.Variant
PORTAL, NOTES, IBUS, FCITX, WHO, CONTEXT, LOOK, P = services.PORTAL, services.NOTES, services.IBUS, services.FCITX, services.WHO, services.CONTEXT, services.LOOK, services.P
ROLES, STATES = desktop.ROLES, desktop.STATES
ROOT = desktop.ROOT


class Played(services.Desktop):
    """A session bus with whoever is in `there`, and with `reader` the bus of assistive technologies"""

    def __init__(self, *there: str, reader: bool = False):
        self.settings = {LOOK: {"color-scheme": Variant("u", 1), "contrast": Variant("u", 0)}}
        self.version, self.early, self.result, self.own_handles = 2, False, None, False
        self.handles, self.abilities, self.calls, self.refused, self.held, self.hold, self.devices, self.number = [], ["body", "actions"], [], {}, [], set(), [], 100
        self.session, self.system, self.bus = player.Bus(), None, player.Bus()
        self.session.names = {n: WHO[n] for n in there} | ({"org.a11y.Bus": ":1.2"} if reader else {})
        self.bus.names = {"org.a11y.atspi.Registry": atspi.REGISTRY}
        self.enabled, self.reader, self.known, self.events, self.unembedded = reader, False, True, ["object:", "window:"], 0
        self.buses, self.unanswered, self.signals, self.answers = [self.session, self.bus], [], [], []
        self.wants_keys = True                                  # an input method that writes something else for each key
        self.met = False                                        # the program has said to the bus of assistive technologies that it is there

    def serve(self, bus, m) -> bool:
        if m.member == "ProcessKeyEvent" and not self.wants_keys and m.member not in self.hold:
            self.calls.append(m)
            bus.answer(m, "b", False, sender=m.destination)
            return True
        if m.interface == P + "Settings" and m.member == "Read" and bus is self.session:
            # Every portal has it, and packs the value twice; who doesn't know yet whether there is ReadOne asks like this
            space, name = m.body
            if name in self.settings.get(space, {}):
                bus.answer(m, "v", Variant("v", self.settings[space][name]), sender=WHO[PORTAL])
            else:
                bus.refuse(m, "org.freedesktop.portal.Error.NotFound", "no such setting", sender=WHO[PORTAL])
            return True
        self.met = self.met or m.member == "Embed"
        return atspi.Room.serve(self, bus, m) or (bus is self.session and super().serve(bus, m))

    status = atspi.Room.status

    def turn(self) -> int:
        return sum(self.pump(b) for b in self.buses)

    def until(self, what, why: str = "", seconds: float = 15):
        """Everybody goes on until it is so. What it was is the answer"""
        end = time.monotonic() + seconds
        while True:
            self.turn()
            if got := what():
                return got
            assert time.monotonic() < end, f"waited in vain {why}; not answered: {self.unanswered[-3:]}; calls: {[(m.member, m.body) for m in self.calls[-4:]]}"
            time.sleep(0.002)

    def rest(self, seconds: float = 0.3) -> None:
        """Until nobody has said anything for so long"""
        last = time.monotonic()
        while time.monotonic() - last < seconds:
            if self.turn():
                last = time.monotonic()
            time.sleep(0.002)

    def called(self, member: str):
        """The first call of this name, once"""
        def find():
            for m in self.calls:
                if m.member == member:
                    self.calls.remove(m)
                    return m
        return self.until(find, f"for {member}")

    def ask(self, id, interface: str, member: str, signature: str = "", *values):
        """What the program answers to somebody who can't see, or the name of its error"""
        self.until(lambda: self.met, "for the program on the bus of assistive technologies")
        path = id if isinstance(id, str) else desktop.path_of(id)
        serial = self.bus.send(dbus.CALL, signature, list(values), sender=atspi.AT, path=path, interface=interface if "." in interface else desktop.A + interface, member=member)
        a, = self.until(lambda: [m for m in self.answers if m.reply_serial == serial], f"for {member} of {path}")
        self.answers.remove(a)
        return a.error_name.removeprefix(atspi.E) if a.type == dbus.ERROR else a.body

    def get(self, id, interface: str, name: str):
        v = self.ask(id, desktop.PROPERTIES, "Get", "ss", desktop.A + interface, name)
        return v if isinstance(v, str) else v[0].value

    def close(self) -> None:
        for b in self.buses:
            b.close()
            if hasattr(b, "socket"):
                b.socket.close()
