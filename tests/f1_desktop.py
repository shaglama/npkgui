#!/usr/bin/env python3
"""WP-F1I-09, WP-F1I-10, WP-F1I-11 (AT-F1I-12 to AT-F1I-15): the gallery in a window of X on a desktop that speaks D-Bus. Its colours, its fonts, its dialogs and its links come from the portal, a screen reader hears of everything in the window and uses it, and an
input method gets the keys first. Each of them may be missing, may come later, and may go: the window goes on."""

import os
from pathlib import Path
import shutil
import subprocess
import time

import suite
import tk05_x11
from bus_side import FCITX, IBUS, CONTEXT, LOOK, P, PORTAL, ROLES, ROOT, STATES, WHO, Played, Variant

program = suite.Program(suite.ROOT / "tests/bus_player.npk")
path = Path(f"{program.prefix}.O2")
DARK, LIGHT = 1, 2


class Window:
    """The gallery in a server of its own, on a desktop where `there` are"""

    def __init__(self, server, *there: str, reader=False, address=None, settings=None, **env):
        self.s, self.d = server, Played(*there, reader=reader)
        self.d.settings |= settings or {}
        self.home = server.folder
        self.p = subprocess.Popen([path, "on"], env={**server.env, "NPKGUI_DATA_DIR": str(suite.ROOT / "assets"), "DBUS_SESSION_BUS_ADDRESS": self.d.session.address if address is None else address, "AT_SPI_BUS_ADDRESS": "",
                                                     "XMODIFIERS": "", **env})
        server.others.append(self.p)
        self.w = self.d.until(lambda: server.x.find("npkgui gallery"), "for the window", 30)
        self.d.rest(0.5)
        assert self.p.poll() is None, f"it has ended with {self.p.returncode}"
        server.tool("windowfocus", "--sync", self.w)
        self.d.rest()

    def key(self, *keys: str) -> None:
        self.s.tool("key", *keys)

    def at(self, x: int, y: int) -> tuple:
        b, g, r, _ = self.s.x.pixels(self.w, x, y, 1, 1)
        return r, g, b

    def ends(self) -> None:
        """It was there all the time, and goes when its window is closed"""
        assert self.p.poll() is None, self.p.returncode
        self.s.x.tell(self.w, "WM_PROTOCOLS", self.s.x.atom("WM_DELETE_WINDOW"), 0)
        end = time.monotonic() + 20
        while self.p.poll() is None and time.monotonic() < end:
            self.d.turn()
            time.sleep(0.005)
        assert self.p.returncode == 0, self.p.returncode
        self.d.close()


class Seen:
    """What a screen reader finds, by walking from the top"""

    def __init__(self, d: Played, top: str = ROOT):
        self.d, self.all = d, {}
        self.walk(top)

    def walk(self, place: str) -> None:
        d = self.d
        states = d.ask(place, "Accessible", "GetState")
        if isinstance(states, str):
            return                                              # gone in between
        bits = states[0][0] | states[0][1] << 32
        self.all[place] = {"name": d.get(place, "Accessible", "Name"), "role": d.ask(place, "Accessible", "GetRoleName")[0], "states": {s for i, s in enumerate(STATES) if bits >> i & 1},
                           "faces": [f.rsplit(".", 1)[1] for f in d.ask(place, "Accessible", "GetInterfaces")[0]], "children": [c[1] for c in d.ask(place, "Accessible", "GetChildren")[0]]}
        for c in self.all[place]["children"]:
            self.walk(c)

    def find(self, name: str, role: str | None = None) -> str:
        return next(p for p, n in self.all.items() if n["name"] == name and role in (None, n["role"]))

    def names(self, role: str) -> list[str]:
        return [n["name"] for n in self.all.values() if n["role"] == role]


LINE = 3                                                        # of AtspiTextGranularity


def tree_states(d: Played, place: str) -> set:
    return Seen(d, place).all[place]["states"]


def looks() -> str:
    """Colours, a strong contrast, and nothing that moves by itself: at the start and when somebody changes them"""
    with tk05_x11.Server() as s:
        w = Window(s, PORTAL)
        page = lambda: w.at(880, 600)
        w.d.until(lambda: max(page()) < 60, "for the dark page")

        def change(key, value):
            w.d.settings[LOOK][key] = value
            w.d.session.signal(WHO[PORTAL], services_path, P + "Settings", "SettingChanged", "ssv", LOOK, key, value)
        services_path = "/org/freedesktop/portal/desktop"
        change("color-scheme", Variant("u", LIGHT))
        w.d.until(lambda: min(page()) > 200, "for the light page")
        change("contrast", Variant("u", 1))
        w.d.until(lambda: page() == (255, 255, 255), "for white")
        change("contrast", Variant("u", 0))
        change("color-scheme", Variant("u", DARK))
        w.d.until(lambda: max(page()) < 60, "for the dark page again")
        w.ends()
    return "the desktop's colours are there at the start, and as soon as they change"


GNOME, KDE = "org.gnome.desktop.interface", "org.kde.kdeglobals.General"


def fonts() -> str:
    """Texts are in the font that somebody has chosen for everything, however the desktop writes it, and as always when that isn't there"""
    def title(**settings) -> tuple:
        with tk05_x11.Server() as s:
            w = Window(s, PORTAL, settings={{"gnome": GNOME, "kde": KDE}[k]: {name: Variant("s", v) for name, v in rows.items()} for k, rows in settings.items()})
            w.d.rest(0.3)
            seen = tuple(w.at(x, y) for y in range(8, 28) for x in range(8, 140))
            w.ends()
        return seen
    usual = title()
    chosen = title(gnome={"font-name": "JetBrains Mono 11"})
    assert chosen != usual
    # The window was there before the desktop had answered: its title has as much room now as its wider letters need, and isn't cut off
    assert any(min(chosen[132 * y + x]) > 120 for y in range(20) for x in range(110, 132)), "the title is cut off"
    for same in ({"gnome": {"font-name": "JetBrains Mono, 11", "monospace-font-name": "Nowhere Mono 11"}}, {"gnome": {"font-name": "JetBrains Mono Semi-Bold Italic 10.5 @wght=600"}}, {"kde": {"font": "JetBrains Mono,10,-1,5,50,0,0,0,0,0", "fixed": "Inter,10,-1,5,50,0,0,0,0,0"}}):
        assert title(**same) == chosen, same
    for none in ({"gnome": {"font-name": "Nowhere Sans 11"}}, {"gnome": {"font-name": "11"}}, {"gnome": {"monospace-font-name": "JetBrains Mono 11"}}):
        assert title(**none) == usual, none
    return "texts are in the font that somebody has chosen in GNOME or KDE"


def dialogs() -> str:
    """Files and links by the portal; what can't be had from it, the window does itself"""
    with tk05_x11.Server() as s:
        w = Window(s, PORTAL, reader=True)
        d = w.d
        (w.home / "Größe und mehr.npk").write_text("// one line\n// and another\n")
        bytes_of = lambda p: [*str(p).encode(), 0]
        s.settle(0.2)
        # Given up, then chosen
        for answer in (1, {}), (0, {"uris": Variant("as", [(w.home / "Größe und mehr.npk").as_uri()])}):
            w.key("ctrl+o")
            m = d.called("OpenFile")
            parent, title, options = m.body
            assert (parent, title) == (f"x11:{w.w:x}", "Open a file") and options["current_folder"].value == bytes_of(w.home) and not options["directory"].value and not options["multiple"].value, m.body
            d.respond(d.handles[-1][0], *answer)
            d.rest()
        d.until(lambda: any(n.startswith("Größe") for n in Seen(d).names("text")), "for the file")
        # Somewhere else, under another name
        w.key("ctrl+shift+s")
        m = d.called("SaveFile")
        assert m.body[1] == "Save as" and m.body[2]["current_name"].value == "Größe und mehr.npk" and m.body[2]["current_folder"].value == bytes_of(w.home), m.body
        d.respond(d.handles[-1][0], 0, {"uris": Variant("as", [(w.home / "neu.npk").as_uri()])})
        d.until(lambda: (w.home / "neu.npk").exists() and (w.home / "neu.npk").read_text() == "// one line\n// and another\n", "for the other file")
        # A link
        w.key("67")                                             # F1, by its number: by its name xdotool presses Alt as well
        link = d.until(lambda: next((p for p, n in Seen(d).all.items() if n["name"] == "npkgui on GitHub"), None), "for the link")
        assert d.ask(link, "Action", "DoAction", "i", 0) == [True]
        m = d.called("OpenURI")
        assert m.body[:2] == [f"x11:{w.w:x}", "https://github.com/shaglama/npkgui"], m.body
        d.respond(d.handles[-1][0], 0, {})
        d.rest()
        w.key("Escape")
        # The portal has no dialogs, and later it is gone: then it is our own
        for gone in False, True:
            if gone:
                d.session.give(PORTAL, "")
                d.rest()
            else:
                d.refused["OpenFile"] = "org.freedesktop.DBus.Error.UnknownMethod"
            w.key("ctrl+o")
            if not gone:
                d.called("OpenFile")
            d.until(lambda: "Open a file" in Seen(d).names("dialog"), "for a dialog of our own")
            w.key("Escape")
            d.until(lambda: not Seen(d).names("dialog"), "until it is closed")
        assert not [m for m in d.calls if m.member == "OpenFile"]
        w.ends()
    return "files are chosen in the desktop's dialogs, over the right window, and in our own where there are none; links are opened by the desktop"


def reader() -> str:
    """A screen reader: it comes when the window is there, finds everything, hears of what changes and uses what it finds"""
    with tk05_x11.Server() as s:
        w = Window(s, PORTAL, reader=True)
        d = w.d
        tree = Seen(d)
        top, = tree.all[ROOT]["children"]
        assert tree.all[ROOT]["name"] == "npkgui gallery" and tree.all[ROOT]["role"] == "application" and tree.all[top]["role"] == "frame" and tree.all[top]["name"] == "npkgui gallery" and "active" in tree.all[top]["states"], tree.all[top]
        for name, role in ("Save changes", "button"), ("Volume", "slider"), ("Mail", "entry"), ("Password", "password text"), ("Wrap long lines", "check box"), ("File", "menu"), ("Controls", "page tab"):
            assert tree.find(name, role), name
        nameless = [n for n in tree.all.values() if "focusable" in n["states"] and not n["name"]]
        assert not nameless, nameless
        button, volume, mail, check = (tree.find(n) for n in ("Save changes", "Volume", "Mail", "Wrap long lines"))
        # What it does
        d.signals.clear()
        assert d.ask(button, "Action", "DoAction", "i", 0) == [True]
        d.until(lambda: any(n["name"] == "Pressed 1 times" for n in Seen(d).all.values()), "for the button")
        assert d.ask(volume, "org.freedesktop.DBus.Properties", "Set", "ssv", "org.a11y.atspi.Value", "CurrentValue", Variant("d", 77.0)) == []
        d.until(lambda: d.get(volume, "Value", "CurrentValue") == 77.0, "for the volume")
        was = "checked" in tree.all[check]["states"]
        d.ask(check, "Action", "DoAction", "i", 0)
        d.until(lambda: ("checked" in Seen(d).all[check]["states"]) != was, "for the check box")
        d.ask(mail, "EditableText", "SetTextContents", "s", "ada@example.org")
        d.until(lambda: d.ask(mail, "Text", "GetText", "ii", 0, -1) == ["ada@example.org"], "for the text")
        d.signals.clear()
        assert d.ask(mail, "Component", "GrabFocus") == [True]
        d.until(lambda: any(m.path == mail and m.member == "StateChanged" and m.body[:2] == ["focused", 1] for m in d.signals), "for the focus")
        # Two deeds at once are done one after the other. Places count characters, and the text has bytes
        d.ask(mail, "EditableText", "InsertText", "isi", 0, "Anna ", 5)
        d.ask(mail, "EditableText", "DeleteText", "ii", 0, 2)
        d.until(lambda: d.ask(mail, "Text", "GetText", "ii", 0, -1) == ["na ada@example.org"], "for both")
        d.ask(mail, "EditableText", "InsertText", "isi", 1, "ü", 2)
        d.until(lambda: d.ask(mail, "Text", "GetText", "ii", 0, -1) == ["nüa ada@example.org"], "for the letter of two bytes")
        d.ask(mail, "EditableText", "DeleteText", "ii", 1, 3)
        d.until(lambda: d.ask(mail, "Text", "GetText", "ii", 0, -1) == ["n ada@example.org"], "until it is gone")
        # What somebody types is told, and no secret is
        d.signals.clear()
        w.key("End", "x")
        d.until(lambda: any(m.path == mail and m.member == "TextChanged" and m.body[0].startswith("insert") and m.body[3].value == "x" for m in d.signals), "for the letter")
        secret = tree.find("Password")
        said = d.ask(secret, "Text", "GetText", "ii", 0, -1)
        assert "sesame" not in str(said), said
        # Another page: everything of the first one is gone, and a click on what isn't there does nothing
        other = tree.find("Lists", "page tab")
        box, = d.ask(other, "Component", "GetExtents", "u", 1)
        assert box[2] > 50 and box[3] > 15, box
        d.ask(other, "Action", "DoAction", "i", 0)
        d.until(lambda: d.ask(button, "Accessible", "GetRole") == "UnknownObject", "until the first page is gone")
        # The code editor: its lines, and where they and the caret are
        d.ask(Seen(d).find("Code", "page tab"), "Action", "DoAction", "i", 0)
        code = d.until(lambda: next((p for p, n in Seen(d).all.items() if n["role"] == "text"), None), "for the code")
        d.ask(code, "Component", "GrabFocus")
        whole, = d.ask(code, "Text", "GetText", "ii", 0, -1)
        rows = whole.split("\n")
        assert rows[0] == "mod:scales;" and "multi-line" in tree_states(d, code), (rows[:3], tree_states(d, code))
        d.ask(code, "Text", "SetCaretOffset", "i", len("\n".join(rows[:3])) + 1 + 4)
        d.until(lambda: d.get(code, "Text", "CaretOffset") == len("\n".join(rows[:3])) + 5, "for the caret")
        said = d.ask(code, "Text", "GetStringAtOffset", "iu", d.get(code, "Text", "CaretOffset"), LINE)
        assert said[0].rstrip("\n") == rows[3], (said, rows[3])
        page, = d.ask(code, "Component", "GetExtents", "u", 1)
        places = [d.ask(code, "Text", "GetCharacterExtents", "iu", len("\n".join(rows[:n])) + 1, 1) for n in (3, 4)]
        assert places[1][1] - places[0][1] == places[0][3] > 12 and page[1] <= places[0][1] < page[1] + page[3] and page[0] < places[0][0], (page, places)
        # The line that somebody points at
        at, = d.ask(code, "Text", "GetOffsetAtPoint", "iiu", places[1][0] + 2, places[1][1] + 5, 1)
        assert len("\n".join(rows[:4])) + 1 <= at <= len("\n".join(rows[:5])), at
        # Nobody listens any more, and somebody comes again
        d.enabled = False
        d.session.signal(":1.2", "/org/a11y/bus", "org.freedesktop.DBus.Properties", "PropertiesChanged", "sa{sv}as", "org.a11y.Status", d.status(), [])
        d.rest()
        w.ends()
    return "a screen reader finds everything with its name, hears what changes, and uses all of it"


def typing(engine: str) -> str:
    """An input method: it gets the keys of a text first, in their order, and says what is written"""
    with tk05_x11.Server() as s:
        w = Window(s, engine, reader=True)
        d = w.d
        fcitx = engine == FCITX
        text = lambda t: Variant("(sa{sv}sv)", ("IBusText", {}, t, Variant("(sa{sv}av)", ("IBusAttrList", {}, []))))
        place, face = CONTEXT[engine]
        say = lambda member, signature, *values: d.session.signal(WHO[engine], place, face, member, signature, *values, to=":1.7")
        commit = lambda t: say("CommitString", "s", t) if fcitx else say("CommitText", "v", text(t))
        mail = Seen(d).find("Mail")
        written = lambda: d.ask(mail, "Text", "GetText", "ii", 0, -1)[0]
        d.calls.clear()
        # Nobody types: keys aren't asked for
        w.key("Shift_L")
        d.rest()
        assert not [m for m in d.calls if m.member == "ProcessKeyEvent"]
        d.ask(mail, "Component", "GrabFocus")
        d.called("FocusIn")
        left, top, *_ = s.x.place(w.w)

        def caret_is_told():
            """The page scrolls until the text can be seen, and the caret with it"""
            box, = d.ask(mail, "Component", "GetExtents", "u", 1)
            x, y, _, h = ([m.body for m in d.calls if m.member == ("SetCursorRect" if fcitx else "SetCursorLocation")] or [(-1, -1, 0, 0)])[-1]
            return h > 10 and left + box[0] <= x <= left + box[0] + 20 and top + box[1] <= y and y + h <= top + box[1] + box[3]
        d.until(caret_is_told, "for the caret's place")
        d.rest()
        d.calls.clear()
        time.sleep(0.5)
        d.rest()
        assert not d.calls, d.calls                             # as long as nothing is different
        assert all(m.body[3] > 0 for m in d.calls if m.member in ("SetCursorRect", "SetCursorLocation"))
        # Three keys: two are wanted, and the one between comes out as it is, in its place
        d.hold = {"ProcessKeyEvent"}
        w.key("n", "1", "i")
        d.until(lambda: len([m for m in d.held if not (m.body[3] if fcitx else m.body[2] >> 30 & 1)]) == 3, "for three keys")
        assert written() == ""
        want = {ord("n"): True, ord("1"): False, ord("i"): True}
        for m in d.held:
            d.session.answer(m, "b", want[m.body[0]], sender=WHO[engine])
        d.held.clear()
        d.until(lambda: written() == "1", "for the key that nobody wanted")
        d.hold = set()
        # What is being written is seen and isn't in the text; then it is
        if fcitx:
            say("UpdateFormattedPreedit", "a(si)i", [("nǐ", 8)], 3)
        else:
            say("UpdatePreeditText", "vub", text("nǐ"), 2, True)
        d.rest()
        commit("你好")
        d.until(lambda: written() == "1你好", "for what was written")
        if fcitx:
            say("UpdateFormattedPreedit", "a(si)i", [], -1)
        # Two characters before the caret go: the input method counts characters, and the text has bytes
        say("DeleteSurroundingText", "iu", -2, 2)
        d.until(lambda: written() == "1", "until they are gone")
        # A key of its own, and one that is pressed
        say("ForwardKey", "uub", 0xFF08, 0, False) if fcitx else say("ForwardKeyEvent", "uuu", 0xFF08, 14, 0)
        d.until(lambda: written() == "", "for the key backwards")
        # Nothing overtakes a key that the input method still has: neither a click, which puts the caret in front of both, nor what is typed then
        box, = d.ask(mail, "Component", "GetExtents", "u", 1)
        d.hold = {"ProcessKeyEvent"}
        w.key("a", "b")
        s.tool("mousemove", "--window", w.w, box[0] + 3, box[1] + box[3] // 2, "click", 1)
        w.key("c")
        d.until(lambda: len(d.held) == 6, "for three keys, down and up")
        for m in d.held:
            d.session.answer(m, "b", False, sender=WHO[engine])
        d.held.clear()
        d.until(lambda: len(written()) == 3, "for all three")
        assert written() == "cab", written()
        d.hold, d.wants_keys = set(), False
        w.key("BackSpace", "Delete", "Delete")
        d.until(lambda: written() == "", "until it is empty again")
        d.wants_keys = True
        # A password is nobody's business
        d.calls.clear()
        d.ask(Seen(d).find("Password"), "Component", "GrabFocus")
        d.called("FocusOut")
        w.key("x")
        d.rest()
        assert not [m for m in d.calls if m.member in ("ProcessKeyEvent", "SetSurroundingText")], d.calls
        # It goes while it has a key: that one isn't lost, and the next ones are the window's
        d.ask(mail, "Component", "GrabFocus")
        d.called("FocusIn")
        d.hold = {"ProcessKeyEvent"}
        w.key("a")
        d.until(lambda: d.held, "for the last key")
        d.session.give(engine, "")
        d.until(lambda: written() == "a", "for the key that it had")
        w.key("b")
        d.until(lambda: written() == "ab", "for the next one")
        w.ends()
    return f"{'Fcitx' if fcitx else 'IBus'} gets the keys first, knows where the caret is, and no key is lost or comes too early; nor does anything else overtake one"


def without() -> str:
    """No bus at all, one that is gone in the middle, and one that says nothing"""
    with tk05_x11.Server() as s:
        w = Window(s, address="unix:path=/nowhere/at/all")
        w.key("ctrl+o")
        time.sleep(0.5)
        w.ends()
    with tk05_x11.Server() as s:
        w = Window(s, PORTAL, IBUS, reader=True)
        w.d.ask(Seen(w.d).find("Lists", "page tab"), "Action", "DoAction", "i", 0)          # where nothing moves by itself
        w.d.rest(1)
        for b in w.d.buses:
            b.socket.close()
            b.there = False
        w.d.buses = []
        before = w.at(880, 600)
        time.sleep(0.3)
        ticks = lambda: sum(map(int, Path(f"/proc/{w.p.pid}/stat").read_text().rsplit(")")[-1].split()[11:13]))
        work = ticks()
        time.sleep(1)
        assert ticks() - work <= 3, ticks() - work
        assert w.at(880, 600) == before
        w.ends()
    return "without a bus, and after it has gone, the window goes on and costs nothing"


PARTS = looks, fonts, dialogs, reader, lambda: typing(IBUS), lambda: typing(FCITX), without


def main() -> None:
    for said in suite.spread(lambda i: PARTS[i](), list(range(len(PARTS))), jobs=3):
        print(said)
    print("WP-F1I-11 PASS: dialogs, colours, fonts, links, a screen reader and input methods of the desktop")


if __name__ == "__main__":
    main()
