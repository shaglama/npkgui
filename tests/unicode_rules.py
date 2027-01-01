"""Where text can be cut, by the rules of Unicode 18.0.0 (UAX #14 and UAX #29), written as regular expressions. Slow and plain: src/text/segmenter.npk is compared with it, and tests/layout_model.py uses it."""

import functools
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gen_text_tables as tables

# They are regular expressions over names of classes, which look from each place at all that is before it and behind it
RECORDS = tables.records()
G = {i: name for i, name in enumerate(tables.GRAPHEME)}
W = {i: name for i, name in enumerate(tables.WORD)}


def tokens(t: str, kind: str) -> str:
    """Each character as one letter of a private alphabet, which the patterns below are spelled with"""
    return "".join(ALPHABET[kind][RECORDS[ord(c)] & MASK[kind]] for c in t)


MASK = {"grapheme": 127, "word": 31 << 7 | 64, "line": 63 << 12 | 3 << 18}
ALPHABET = {kind: {v: chr(0xE000 + i) for i, v in enumerate(sorted({r & mask for r in RECORDS}))} for kind, mask in MASK.items()}


def those(kind: str, test) -> str:
    return "[" + "".join(letter for v, letter in ALPHABET[kind].items() if test(v)) + "]"


def spelled(kind: str, rules: str, names) -> list[tuple[re.Pattern, re.Pattern, bool]]:
    """Rules like `A B* × C`, each part a name or a group in which names stand"""
    out = []
    for line in rules.strip().splitlines():
        sign = "÷" if "÷" in line else "×"
        before, after = (re.sub(r"[A-Za-z_]\w*", lambda m: f"(?:{names(m[0])})", part).replace(" ", "") for part in line.split(sign))
        out.append((re.compile(f"(?:{before})$" if before else ""), re.compile(after or ""), sign == "×"))
    return out


def places(kind: str, rules: list, t: str) -> list[bool]:
    """Where a boundary is, by the first rule that fits"""
    s, out = tokens(t, kind), [True]
    for i in range(1, len(s)):
        out.append(next((not joined for before, after, joined in rules if before.search(s[:i]) and after.match(s[i:])), True))
    return [*out, True]


g = lambda *names: those("grapheme", lambda v: G[v & 15] in names)
GRAPHEMES = {"CR": g("CR"), "LF": g("LF"), "Hard": g("CR", "LF", "Control"), "L": g("L"), "VT": g("V", "T"), "V": g("LV", "V"), "T": g("LVT", "T"), "JT": g("T"), "Any_L": g("L", "V", "LV", "LVT"),
             "Join": g("Extend", "ZWJ", "SpacingMark"), "Prepend": g("Prepend"), "ZWJ": g("ZWJ"), "Ext": g("Extend"), "RI": g("Regional_Indicator"), "No": g(*(set(G.values()) - {"Regional_Indicator"})),
             "Linker": those("grapheme", lambda v: v >> 4 & 3 == 2), "CExt": those("grapheme", lambda v: v >> 4 & 3 == 3), "Con": those("grapheme", lambda v: v >> 4 & 3 == 1), "Pict": those("grapheme", lambda v: v & 64)}
GRAPHEMES = spelled("grapheme", """
CR × LF
Hard ÷
÷ Hard
L × Any_L
V × VT
T × JT
× Join
Prepend ×
Linker CExt* × Con
Pict Ext* ZWJ × Pict
(^|No) (RI RI)* RI × RI
""", GRAPHEMES.__getitem__)

w = lambda *names: those("word", lambda v: W[v >> 7] in names)
skip = w("Extend", "Format", "ZWJ") + "*"
WORDS = {"CR": w("CR"), "LF": w("LF"), "Hard": w("CR", "LF", "Newline"), "ZWJ": w("ZWJ"), "Pict": those("word", lambda v: v & 64), "Sp": w("WSegSpace"), "Skip": w("Extend", "Format", "ZWJ"), "Soft": w(*(set(W.values()) - {"CR", "LF", "Newline"})),
         "AH": w("ALetter", "Hebrew_Letter") + skip, "Mid": w("MidLetter", "MidNumLet", "Single_Quote") + skip, "Num": w("Numeric") + skip, "MidN": w("MidNum", "MidNumLet", "Single_Quote") + skip, "HL": w("Hebrew_Letter") + skip,
         "SQ": w("Single_Quote") + skip, "DQ": w("Double_Quote") + skip, "Kata": w("Katakana") + skip, "ENL": w("ExtendNumLet") + skip, "RI": w("Regional_Indicator") + skip, "No": w(*(set(W.values()) - {"Regional_Indicator", "Extend", "Format", "ZWJ"})) + skip}
WORDS = spelled("word", """
CR × LF
Hard ÷
÷ Hard
ZWJ × Pict
Sp × Sp
Soft × Skip
AH × AH
AH × Mid AH
AH Mid × AH
HL × SQ
HL × DQ HL
HL DQ × HL
Num × Num
AH × Num
Num × AH
Num MidN × Num
Num × MidN Num
Kata × Kata
(AH|Num|Kata|ENL) × ENL
ENL × (AH|Num|Kata)
(^ Skip*|No) (RI RI)* RI × RI
""", WORDS.__getitem__)


# Names of classes of lines stand for a character with its combining marks
LINE_OF = lambda v: tables.LINE[v >> 12 & 63]
WIDE, RESERVED = 1 << 18, 1 << 19
marks_ = those("line", lambda v: LINE_OF(v) in ("CM", "ZWJ")) + "*"
HARD = {"BK", "CR", "LF", "NL", "SP", "ZW"}
start = those("line", lambda v: LINE_OF(v) in HARD)
LINES = {}
for name in tables.LINE:
    alone = those("line", lambda v: LINE_OF(v) == name)
    LINES[name] = alone if name in HARD | {"CM", "ZWJ"} else alone + marks_
# LB10: marks that belong to nothing are a letter
lonely = f"(?:(?:^|(?<={start})){those('line', lambda v: LINE_OF(v) in ('CM', 'ZWJ'))}{marks_})"
LINES["AL"] = f"(?:{those('line', lambda v: LINE_OF(v) in ('AL', 'DC'))}{marks_}|{lonely})"
LINES |= {"Mark": those("line", lambda v: LINE_OF(v) in ("CM", "ZWJ")), "Base": those("line", lambda v: LINE_OF(v) not in HARD), "Q": f"(?:{LINES['QU']}|{LINES['QI']}|{LINES['QF']})",
          "Wide": those("line", lambda v: v & WIDE and LINE_OF(v) not in ("CM", "ZWJ")) + marks_, "Narrow": f"(?:{those('line', lambda v: not v & WIDE and LINE_OF(v) not in ('CM', 'ZWJ'))}{marks_}|{lonely})",
          "OPn": those("line", lambda v: LINE_OF(v) == "OP" and not v & WIDE) + marks_, "CPn": those("line", lambda v: LINE_OF(v) == "CP" and not v & WIDE) + marks_, "Res": those("line", lambda v: v & RESERVED) + marks_,
          "Any": f"(?:{those('line', lambda v: LINE_OF(v) not in ('CM', 'ZWJ'))}{marks_}|{lonely})"}
but = lambda *names: f"(?:{those('line', lambda v: LINE_OF(v) not in names and LINE_OF(v) not in ('CM', 'ZWJ'))}{marks_}|{lonely})"
LINES |= {"NotGlue": but("SP", "HY", "HH"), "NotHL": but("HL"), "NotRI": but("RI")}
RULES = spelled("line", """
BK ÷
CR × LF
(CR|LF|NL) ÷
× (BK|CR|LF|NL)
× (SP|ZW)
ZW SP* ÷
ZWJ ×
Base × Mark
× WJ
WJ ×
GL ×
NotGlue × GL
× (CL|CP|EX|SY)
OP SP* ×
(^|BK|CR|LF|NL|OP|Q|GL|SP|ZW) QI SP* ×
× QF (SP|GL|WJ|CL|Q|CP|EX|IS|SY|BK|CR|LF|NL|ZW|$)
SP ÷ IS NU
× IS
(CL|CP) SP* × NS
B2 SP* × B2
SP ÷
× (QU|QF)
(QU|QI) ×
Narrow × Q
× Q (Narrow|$)
Q × Narrow
(^|Narrow) Q ×
÷ CB
CB ÷
(^|BK|CR|LF|NL|SP|ZW|CB|GL) (HY|HH) × (AL|HL)
× (BA|HH|HY|NS)
BB ×
HL (HY|HH) × NotHL
SY × HL
× IN
(AL|HL) × NU
NU × (AL|HL)
PR × (ID|EB|EM)
(ID|EB|EM) × PO
(PR|PO) × (AL|HL)
(AL|HL) × (PR|PO)
NU (SY|IS)* (CL|CP)? × (PO|PR)
(PO|PR) × OP IS? NU
(PO|PR|HY|IS) × NU
NU (SY|IS)* × NU
JL × (JL|JV|H2|H3)
(JV|H2) × (JV|JT)
(JT|H3) × JT
(JL|JV|JT|H2|H3) × PO
PR × (JL|JV|JT|H2|H3)
(AL|HL) × (AL|HL)
AP × (AK|DC|AS)
(AK|DC|AS) × (VF|VI)
(AK|DC|AS) VI × (AK|DC)
(AK|DC|AS) × (AK|DC|AS) VF
IS × (AL|HL)
(AL|HL|NU) × OPn
CPn × (AL|HL|NU)
(^|NotRI) (RI RI)* RI × RI
(EB|Res) × EM
""", LINES.__getitem__)


@functools.lru_cache(4096)
def cuts(t: str) -> tuple[list[bool], list[bool], list[bool]]:
    """In front of each character, and at the end: whether a grapheme begins, whether a line may end, and whether it has to"""
    may = places("line", RULES, t)
    classes = [LINE_OF(RECORDS[ord(c)] & MASK["line"]) for c in t]
    must = [False] + [may[i] and classes[i - 1] in ("BK", "CR", "LF", "NL") for i in range(1, len(t) + 1)]
    return places("grapheme", GRAPHEMES, t), may, must
