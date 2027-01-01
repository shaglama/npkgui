"""The layout of a paragraph once more, in Python: with HarfBuzz for the glyphs, npktext-bidi's transcription of UAX #9 for directions, and the rules of unicode_rules.py for cuts. Every line that could be is shaped as a whole, as if
nothing were known of it. Slow, and written to be read."""

from dataclasses import dataclass, field
import functools
from pathlib import Path
import sys

import suite                    # says where the modules are
import uharfbuzz as hb

from assets import asset
from suite import ROOT
from unicode_rules import cuts

sys.path.append(str(ROOT.parent / "npktext-bidi/tests"))
import uax9_reference as uax9

UCD = asset("ucd")
LATIN, COMMON = "Latn", "Zyyy"
JAPANESE = {"Hira": "Kana"}
WITH_HAN = {"Kana", "Hang", "Bopo"}
CURSIVE = {"Arab", "Syrc", "Mong", "Nkoo", "Mand", "Mani", "Phag", "Rohg", "Sogd", "Phlp"}
AUTO, LTR, RTL = range(3)
START, END, LEFT, RIGHT, CENTER, JUSTIFY = range(6)
WORDS, ANYWHERE, NONE = range(3)
SHOWN, AT_END, AT_START, IN_MIDDLE = range(4)
SPACES = {0x20, 0x1680, *range(0x2000, 0x200B), 0x205F, 0x3000} - {0x2007}


def table(name: str) -> list[tuple[range, str]]:
    out = []
    for line in (UCD / name).read_text().splitlines():
        cells = [c.strip() for c in line.partition("#")[0].split(";")]
        if len(cells) > 1:
            first, _, last = cells[0].partition("..")
            out.append((range(int(first, 16), int(last or first, 16) + 1), cells[1]))
    return out


@functools.cache
def scripts() -> tuple[dict[int, str], dict[int, list[str]]]:
    short = {}
    for line in (UCD / "PropertyValueAliases.txt").read_text().splitlines():
        cells = [c.strip() for c in line.partition("#")[0].split(";")]
        if cells[0] == "sc":
            short[cells[2]] = cells[1]
    own = {c: short[name] for cs, name in table("Scripts.txt") for c in cs}
    return own, {c: names.split() for cs, names in table("ScriptExtensions.txt") for c in cs}


@dataclass
class Style:
    families: tuple[str, ...]
    size: float = 16
    weight: int = 400
    slope: int = 0
    letter: float = 0
    word: float = 0
    language: str = ""
    features: str = ""


@dataclass
class Paragraph:
    """What is asked for"""
    text: str
    width: float
    styles: list[Style]
    spans: list[tuple[int, int]] = field(default_factory=lambda: [(0, 0)])      # from which character on which style holds
    direction: int = AUTO
    align: int = START
    wrap: int = WORDS
    overflow: int = SHOWN
    most_lines: int = 0
    tab: int = 8
    indent: float = 0


@dataclass
class Glyph:
    font: str
    glyph: int
    x: float
    y: float
    cluster: int


@dataclass
class Line:
    start: int
    stop: int
    shown: int                  # without spaces at the end
    width: float
    glyphs: list[Glyph]
    rtl: bool
    hidden: tuple[int, int] = (0, 0)


class Fonts:
    """Families by name, and one hb.Font for each style of them"""

    def __init__(self, files: dict[str, Path]):
        self.files = files
        self.faces = {}

    @functools.lru_cache(None)
    def face(self, family: str) -> hb.Face:
        return hb.Face(hb.Blob.from_file_path(str(self.files[family])))

    @functools.lru_cache(None)
    def characters(self, family: str) -> frozenset:
        return frozenset(self.face(family).unicodes)

    @functools.lru_cache(None)
    def font(self, family: str, weight: int, slope: int, size: float) -> hb.Font:
        face = self.face(family)
        font = hb.Font(face)
        axes = {a.tag: a for a in face.axis_infos}
        clamp = lambda a, v: max(a.min_value, min(a.max_value, v))
        font.set_variations({t: clamp(axes[t], v) for t, v in {"wght": weight, "wdth": 100, "opsz": int(size + 0.5), "slnt": -10 if slope else 0, "ital": float(bool(slope))}.items() if t in axes})
        return font

    def of(self, style: Style, grapheme: str) -> str | None:
        have = [f for f in style.families if all(ord(c) in self.characters(f) or ord(c) in (0x200D, 0x200C, 0xFE0E, 0xFE0F) for c in grapheme)]
        return have[0] if have else None


class Model:
    def __init__(self, fonts: Fonts, p: Paragraph):
        self.fonts, self.p = fonts, p
        self.text, self.codes = p.text, [ord(c) for c in p.text]
        self.graphemes, self.may, self.must = cuts(p.text) if p.text else ([True], [True], [False])
        self.starts = [i for i, g in enumerate(self.graphemes) if g]                # of graphemes, and the end
        self.advance = {}
        self.near = False                                                          # whether a line nearly was too wide
        self.segments = []
        at = 0
        for i in range(1, len(self.text) + 1):
            if self.must[i] or i == len(self.text):
                self.segments.append((at, i, uax9.analyze_codepoints(self.codes[at:i], {AUTO: "AutoLtr", LTR: "FixedLtr", RTL: "FixedRtl"}[p.direction])))
                at = i
        self.items = self.cut()

    def style(self, i: int) -> Style:
        return self.p.styles[[s for at, s in self.p.spans if at <= i or at == 0][-1]]

    def is_space(self, i: int) -> bool:
        return self.codes[i] in SPACES or self.codes[i] == 9 or self.is_break(i)

    def is_break(self, i: int) -> bool:
        return self.codes[i] in (10, 11, 12, 13, 0x85, 0x2028, 0x2029)

    def cut(self) -> list[dict]:
        """Items: what is shaped as one"""
        own, more = scripts()
        items = []
        for lo, hi, bidi in self.segments:
            first, current, brackets = len(items), None, []
            level = bidi.para_level
            for i, j in zip(self.starts, self.starts[1:]):
                if not lo <= i < hi:
                    continue
                t, style = self.text[i:j], self.style(i)
                level = bidi.resolved_levels[i - lo] if bidi.resolved_levels[i - lo] is not None else level
                kind = "tab" if t == "\t" else "break" if self.is_break(i) else "text"
                last = items[-1] if len(items) > first else None
                script = None
                if kind == "text":
                    for c in t:
                        v = own.get(ord(c), "Zzzz")
                        v = JAPANESE.get(v, v)
                        ext = [JAPANESE.get(e, e) for e in more.get(ord(c), [])]
                        if v in ("Zyyy", "Zinh", "Zzzz"):
                            if ext:
                                script = current if current in ext else ext[0] if v != "Zinh" else None
                        else:
                            script = current if current in ext or v == "Hani" and current in WITH_HAN else v
                        if script:
                            break
                    props = uax9.get_ucd_data()
                    c = self.codes[i]
                    if not script and c in props.brackets:
                        pair, which = props.brackets[c]
                        if which == "o":
                            brackets.append((pair, current))
                        elif any(b == c for b, _ in brackets):
                            while brackets[-1][0] != c:
                                brackets.pop()
                            script = brackets.pop()[1]
                    current = script or current
                    font = None
                    quiet = self.codes[i] in (0x20, 0xA0, 0xAD, 0x200B) or self.codes[i] in SPACES
                    if quiet and last and last["kind"] == "text" and last["level"] == level and last["style"] == style and self.codes[i] in self.fonts.characters(last["font"]):
                        font = last["font"]
                    font = font or self.fonts.of(style, t)
                    assert font, f"no font for {[hex(ord(c)) for c in t]}"
                    if last and last["kind"] == "text" and (last["level"], last["style"], last["font"]) == (level, style, font):
                        if not script or last["script"] in (None, script) or last["script"] == "Hani" and script in WITH_HAN:
                            last["script"] = script or last["script"]
                            last["stop"] = j
                            continue
                    items.append(dict(kind=kind, start=i, stop=j, level=level, script=script or current, style=style, font=font))
                else:
                    items.append(dict(kind=kind, start=i, stop=j, level=level, script=current, style=style, font=None))
            later = LATIN
            for item in reversed(items[first:]):
                later = item["script"] = item["script"] or later
        return items

    @functools.lru_cache(None)
    def shape(self, n: int, i: int, j: int) -> tuple[list[Glyph], float]:
        """A piece of an item, in its text: glyphs from left to right, and how wide it is"""
        item = self.items[n]
        style = item["style"]
        font = self.fonts.font(item["font"], style.weight, style.slope, style.size)
        b = hb.Buffer()
        b.add_codepoints(self.codes, i, j - i)
        b.direction, b.script = "rtl" if item["level"] & 1 else "ltr", item["script"]
        if style.language:
            b.language = style.language
        b.cluster_level = hb.BufferClusterLevel.MONOTONE_GRAPHEMES
        hb.shape(font, b, self.features(style))
        scale = style.size / font.face.upem
        out, pen = [], 0.0
        self.advance[n, i, j] = []
        infos, places = b.glyph_infos, b.glyph_positions
        for k, (info, place) in enumerate(zip(infos, places)):
            first = k == 0 or infos[k - 1].cluster != info.cluster
            last = k + 1 == len(infos) or infos[k + 1].cluster != info.cluster
            end = (infos[k + 1].cluster if k + 1 < len(infos) else j) if b.direction == "ltr" else (next((infos[m].cluster for m in range(k, -1, -1) if infos[m].cluster != info.cluster), j))
            added = self.added(item, info.cluster, end)
            if b.direction == "rtl" and first:
                pen += added
            out.append(Glyph(item["font"], info.codepoint, pen + place.x_offset * scale, -place.y_offset * scale, info.cluster))
            self.advance[n, i, j].append((info.cluster, place.x_advance))
            pen += place.x_advance * scale
            if b.direction == "ltr" and last:
                pen += added
        return out, pen

    def features(self, style: Style) -> dict[str, int]:
        """What the style asks for; letters with space between them are no ligatures"""
        features = {f.split()[0]: int(f.split()[1]) if " " in f.strip() else 1 for f in style.features.split(",") if f.strip()}
        return features | ({"liga": 0, "clig": 0} if style.letter else {})

    def advances(self, n: int, i: int, j: int) -> list[tuple[int, int]]:
        """The advance of each glyph of a piece, with its cluster, in units of the font"""
        self.shape(n, i, j)
        return self.advance[n, i, j]

    def added(self, item: dict, i: int, j: int) -> float:
        """Space that the style puts behind graphemes: those that end between i and j"""
        style = item["style"]
        return sum((style.letter if item["script"] not in CURSIVE else 0) + (style.word if self.codes[k] in (0x20, 0xA0) else 0) for k, end in zip(self.starts, self.starts[1:]) if i < end <= j)

    def tab(self) -> float:
        style = self.p.styles[self.p.spans[0][1]]
        font = self.fonts.font(style.families[0], style.weight, style.slope, style.size)
        b = hb.Buffer()
        b.add_str(" ")
        b.guess_segment_properties()
        hb.shape(font, b, self.features(style))
        return self.p.tab * (b.glyph_positions[0].x_advance * style.size / font.face.upem + style.letter + style.word)

    def pieces(self, i: int, j: int) -> list[tuple[int, int, int]]:
        return [(n, max(i, item["start"]), min(j, item["stop"])) for n, item in enumerate(self.items) if max(i, item["start"]) < min(j, item["stop"])]

    def widths(self, i: int, j: int) -> list[tuple[int, int, int, float]]:
        """The pieces of a line in the order of reading, each with its width"""
        x, out = 0.0, []
        for n, a, b in self.pieces(i, j):
            kind = self.items[n]["kind"]
            w = self.shape(n, a, b)[1] if kind == "text" else 0.0 if kind == "break" else ((x + 1 / 16) // self.tab() + 1) * self.tab() - x
            x += w
            out.append((n, a, b, w))
        return out

    def seen(self, i: int, j: int) -> float:
        """How wide a line from i to j is without the spaces at its end"""
        k = self.trimmed(i, j)
        if k == i:
            return 0.0
        total = 0.0
        for n, a, b, w in self.widths(i, j):
            if b <= k:
                total += w
            elif a < k:
                # The part of the piece in front of the spaces
                total += self.before(n, a, b, k)
        return total

    def before(self, n: int, a: int, b: int, k: int) -> float:
        """How wide the characters from a to k are in a piece that goes on to b"""
        glyphs, whole = self.shape(n, a, b)
        edges = [g.x for g in glyphs if g.cluster >= k] if self.items[n]["level"] & 1 == 0 else []
        if self.items[n]["level"] & 1:
            # From right to left the spaces are on the left, and the rest begins at the first glyph that isn't one
            return whole - min(self.pen(n, a, b)[g.cluster] for g in glyphs if g.cluster < k)
        return min(edges)

    def pen(self, n: int, a: int, b: int) -> dict[int, float]:
        """Where each cluster of a piece that goes from right to left begins on its left side, with the space that it has there"""
        item = self.items[n]
        style = item["style"]
        font = self.fonts.font(item["font"], style.weight, style.slope, style.size)
        glyphs, whole = self.shape(n, a, b)
        out, pen, scale = {}, 0.0, style.size / font.face.upem
        clusters = sorted({g.cluster for g in glyphs}, reverse=True)
        widths = {c: 0.0 for c in clusters}
        for c, w in self.advances(n, a, b):
            widths[c] += w
        for c, end in zip(clusters, [b, *clusters]):
            out[c] = pen
            pen += widths[c] * scale + self.added(item, c, end)
        return out

    def trimmed(self, i: int, j: int) -> int:
        while j > i and self.is_space(j - 1):
            j -= 1
        return j

    def fits(self, i: int, j: int, room: float) -> bool:
        w = self.seen(i, j)
        self.near |= abs(w - room) < 0.1
        return w <= room

    def line_end(self, i: int, room: float) -> int:
        n = len(self.text)
        if self.p.wrap == NONE:
            return next((j for j in range(i + 1, n) if self.must[j]), n)
        last = None
        for j in (s for s in self.starts if s > i):
            if self.may[j] or self.p.wrap == ANYWHERE and not (j < n and self.is_space(j)):
                if not self.fits(i, j, room):
                    break
                last = j
                if self.must[j]:
                    break
        if last:
            return last
        last = next(s for s in self.starts if s > i)
        for j in (s for s in self.starts if s > i):
            if self.may[j] and j < n:
                break
            if not self.fits(i, j, room):
                break
            last = j
        # Spaces behind it hang over the edge as everywhere
        while last < n and self.is_space(last) and not self.may[last]:
            last = next(s for s in self.starts if s > last)
        return last

    def visual(self, i: int, j: int) -> list[Glyph]:
        """The glyphs of a line from left to right"""
        lo, _, bidi = next(s for s in self.segments if s[0] <= i < s[1])
        levels, order = uax9.reorder_line_l1_l2(bidi.orig_types, bidi.resolved_levels, bidi.para_level, i - lo, j - lo)
        which = {c: n for n, a, b in self.pieces(i, j) for c in range(a, b)}
        level = {}
        now = bidi.para_level
        for c in range(i, j):
            now = levels[c - i] if levels[c - i] is not None else now
            level[c] = now
        # Runs of one item and one level, in the order of the first of their characters on the screen
        runs, seen = [], {}
        for c in (o + lo for o in order):
            a = c
            while a > i and which[a - 1] == which[c] and level[a - 1] == level[c]:
                a -= 1
            if a not in seen:
                b = c + 1
                while b < j and which[b] == which[c] and level[b] == level[c]:
                    b += 1
                seen[a] = True
                runs.append((which[c], a, b))
        width = {(n, a): w for n, a, b, w in self.widths(i, j)}
        out, pen = [], 0.0
        for n, a, b in runs:
            if self.items[n]["kind"] == "text":
                glyphs, w = self.shape(n, a, b)
                out += [Glyph(g.font, g.glyph, g.x + pen, g.y, g.cluster) for g in glyphs]
            else:
                w = width[n, a]
            pen += w
        return out

    def boxes(self, i: int, j: int) -> list[tuple[int, int, float, float, bool, bool]]:
        """The graphemes of a line from left to right: characters, left and right side, whether it goes from right to left, and whether it shares a glyph with others"""
        lo, _, bidi = next(s for s in self.segments if s[0] <= i < s[1])
        levels, _ = uax9.reorder_line_l1_l2(bidi.orig_types, bidi.resolved_levels, bidi.para_level, i - lo, j - lo)
        runs, now = [], bidi.para_level
        which = {c: n for n, a, b in self.pieces(i, j) for c in range(a, b)}
        for c in range(i, j):
            now = levels[c - i] if levels[c - i] is not None else now
            if runs and runs[-1][0] == which[c] and runs[-1][3] == now:
                runs[-1][2] = c + 1
            else:
                runs.append([which[c], c, c + 1, now])
        width = {(n, a): w for n, a, _, w in self.widths(i, j)}
        # Pieces in the order of the screen: the highest levels are turned first
        for level in range(max(r[3] for r in runs), 0, -1):
            k = 0
            while k < len(runs):
                m = k
                while m < len(runs) and runs[m][3] >= level:
                    m += 1
                runs[k:m] = runs[k:m][::-1]
                k = max(m, k + 1)
        out, pen = [], 0.0
        for n, a, b, level in runs:
            inside = [(s, e) for s, e in zip(self.starts, self.starts[1:]) if a <= s < b]
            if self.items[n]["kind"] != "text":
                w = width.get((n, a), 0.0)
                out.append((a, b, pen, pen + w, bool(level & 1), False))
                pen += w
                continue
            item = self.items[n]
            upem = self.fonts.face(item["font"]).upem
            sums, at = {}, sorted({c for c, _ in self.advances(n, a, b)})
            for c, w in self.advances(n, a, b):
                sums[c] = sums.get(c, 0) + w * item["style"].size / upem
            x, edges = 0.0, []
            # From where it begins to be read
            for s, e in inside:
                own = [c for c in at if s <= c < e]
                first = max((c for c in at if c <= s), default=s)
                sharing = [q for q, _ in inside if first <= q < next((c for c in at if c > first), b)]
                shared = len(sharing) > 1
                w = sum(sums[c] for c in own) if not shared else sums.get(first, 0) / len(sharing)
                w += self.added(item, s, e)
                edges.append((s, e, x, x + w, shared))
                x += w
            total = self.shape(n, a, b)[1]
            back = bool(level & 1)
            part = [(s, e, pen + total - x1, pen + total - x0, True, shared) if back else (s, e, pen + x0, pen + x1, False, shared) for s, e, x0, x1, shared in edges]
            out += part[::-1] if back else part
            pen += total
        return out

    def lines(self) -> list[Line]:
        out, i, n = [], 0, len(self.text)
        while True:
            first = i == 0 or self.must[i]
            room = self.p.width - (0 if first else self.p.indent)
            j = self.line_end(i, room) if i < n else n
            rtl = bool(next((s[2].para_level for s in self.segments if s[0] <= i < s[1]), self.segments[-1][2].para_level if self.segments and i == n and n else int(self.p.direction == RTL)) & 1)
            k = self.trimmed(i, j)
            glyphs = self.visual(i, j) if j > i else []
            width = self.seen(i, j) if j > i else 0.0
            # What hangs over the edge on the left, when it is read from right to left
            if rtl and j > i:
                hung = sum(w for *_, w in self.widths(i, j)) - width
                for g in glyphs:
                    g.x -= hung
            out.append(Line(i, j, k, width, glyphs, rtl))
            if j >= n and not (j > i and self.must[n]) or self.p.most_lines and len(out) == self.p.most_lines:
                return out
            i = j
