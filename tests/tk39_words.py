#!/usr/bin/env python3
"""WP-TK-39 (AT-TK-29): texts in other languages. Catalogues of gettext say here what Python's own reader makes of them, with the plural rules of fifty languages and some that nobody has; broken files are empty or say less, and never fail; and
the words that come with the library are whole."""

import gettext
import io
import random
import struct
import subprocess
import sys

import suite

sys.path.insert(0, str(suite.ROOT / "tools"))
import make_words  # noqa: E402

program = suite.Program(suite.ROOT / "tests/words_player.npk")
# Those of GNU gettext's manual and of CLDR, as catalogues have them
RULES = """nplurals=1; plural=0;
nplurals=2; plural=(n != 1);
nplurals=2; plural=n>1;
nplurals=2; plural=n != 1;
nplurals=3; plural=n%10==1 && n%100!=11 ? 0 : n != 0 ? 1 : 2;
nplurals=3; plural=n==1 ? 0 : n==2 ? 1 : 2;
nplurals=3; plural=n==1 ? 0 : (n==0 || (n%100 > 0 && n%100 < 20)) ? 1 : 2;
nplurals=3; plural=n%10==1 && n%100!=11 ? 0 : n%10>=2 && (n%100<10 || n%100>=20) ? 1 : 2;
nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);
nplurals=3; plural=(n==1) ? 0 : (n>=2 && n<=4) ? 1 : 2;
nplurals=3; plural=(n==1 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);
nplurals=4; plural=n%100==1 ? 0 : n%100==2 ? 1 : n%100==3 || n%100==4 ? 2 : 3;
nplurals=6; plural=n==0 ? 0 : n==1 ? 1 : n==2 ? 2 : n%100>=3 && n%100<=10 ? 3 : n%100>=11 ? 4 : 5;
nplurals=5; plural=n==1 ? 0 : n==2 ? 1 : (n>2 && n<7) ? 2 :(n>6 && n<11) ? 3 : 4;
nplurals=4; plural=(n==1 || n==11) ? 0 : (n==2 || n==12) ? 1 : (n > 2 && n < 20) ? 2 : 3;
nplurals=2; plural=(n%10!=1 || n%100==11);
nplurals=4; plural=(n==1) ? 0 : (n==2) ? 1 : (n != 8 && n != 11) ? 2 : 3;
nplurals=4; plural=(n==1 ? 0 : n==0 || ( n%100>1 && n%100<11) ? 1 : (n%100>10 && n%100<20 ) ? 2 : 3);
nplurals=2; plural=!(n == 1 || n == 2);
nplurals=3; plural=(n-1)/3*3 == n-1 ? 0 : n+1 > 12 ? 1 : 2;""".splitlines()


def product(a: int, b: int) -> int:
    if max(abs(a), abs(b)) > 2 * 10**9:
        raise OverflowError                             # no rule of any language comes near, and ours gives up there
    return a * b


OPERATORS = {"||": (1, lambda a, b: int(bool(a or b))), "&&": (2, lambda a, b: int(bool(a and b))), "==": (3, lambda a, b: int(a == b)), "!=": (3, lambda a, b: int(a != b)), "<": (4, lambda a, b: int(a < b)), "<=": (4, lambda a, b: int(a <= b)),
             ">": (4, lambda a, b: int(a > b)), ">=": (4, lambda a, b: int(a >= b)), "+": (5, lambda a, b: a + b), "-": (5, lambda a, b: a - b), "*": (6, product), "/": (6, lambda a, b: a // b if a >= 0 else -(-a // b)), "%": (6, lambda a, b: a % b if a >= 0 else -(-a % b))}


def expression(rng: random.Random, deep: int = 0):
    """One of C: its text, how strongly it holds together, and what it is for a number. Python's gettext isn't asked about these: to it || is an `or` that gives back one of its sides, and ! is a `not` that is weaker than everything else"""
    what = rng.random()
    if deep > 4 or what < 0.2:
        v = rng.randrange(0, 120)
        return ("n", 8, lambda n: n) if rng.random() < 0.6 else (str(v), 8, lambda n: v)
    within = lambda e, least: e[0] if e[1] >= least else f"({e[0]})"
    space = rng.choice(["", " "])
    if what < 0.3:
        e = expression(rng, deep + 1)
        return f"!{within(e, 7)}", 7, lambda n: int(not e[2](n))
    if what < 0.42:
        c, x, y = (expression(rng, deep + 1) for _ in range(3))
        return f"{within(c, 1)}{space}?{space}{x[0]}{space}:{space}{y[0]}", 0, lambda n: x[2](n) if c[2](n) else y[2](n)
    sign = rng.choice(list(OPERATORS))
    holds, does = OPERATORS[sign]
    x, y = expression(rng, deep + 1), expression(rng, deep + 1)
    if sign in "/%":
        d = rng.randrange(1, 120)
        y = str(d), 8, lambda n: d
    return f"{within(x, holds)}{space}{sign}{space}{within(y, holds + 1)}", holds, lambda n: does(x[2](n), y[2](n))


def random_catalog(rng: random.Random, rule: str) -> dict:
    forms = int(rule.split("nplurals=")[1].split(";")[0])
    letters = "abc äöü % ßяЖ日本 \U0001f600"
    text = lambda: "".join(rng.choice(letters) for _ in range(rng.randrange(1, 12))).strip() or "x"
    words = {text(): (None, [text()]) for _ in range(rng.randrange(0, 40))}
    words |= {text() + "%d": (text() + "%ds", [f"{text()}{i}" for i in range(forms)]) for _ in range(rng.randrange(1, 10))}
    words[""] = None, [f"Project-Id-Version: x\nContent-Type: text/plain; charset=UTF-8\nPlural-Forms: {rule}\nLanguage: x\n"]
    return words


def swapped(mo: bytes) -> bytes:
    """The same from a machine that has the other end first"""
    head = struct.unpack("<7I", mo[:28])
    tables = struct.unpack(f"<{4 * head[2]}I", mo[28:28 + 16 * head[2]])
    return struct.pack(">7I", *head) + struct.pack(f">{len(tables)}I", *tables) + mo[28 + 16 * head[2]:]


def ask(jobs: list[tuple[bytes, list[tuple[int, str]]]]) -> list[tuple[str, list]]:
    data = b"".join(f"catalog {len(mo)}\n".encode() + mo + b"".join(f"{n} {t}\n".encode() for n, t in asked) for mo, asked in jobs)
    path = program.folder / "asked"
    path.write_bytes(data)
    lines = program.both(path).decode(errors="replace").split("\n")
    out, at = [], 0
    for _, asked in jobs:
        out.append((lines[at], [l[:-1] if l[-1] == "+" else None for l in lines[at + 1:at + 1 + len(asked)]]))
        at += 1 + len(asked)
    return out


def main() -> None:
    rng = random.Random(1)
    numbers = [*range(130), 1000, 1000001]
    rules = [(rule, None) for rule in RULES * 3]
    while len(rules) < 600:
        text, _, value = expression(rng)
        try:
            values = [value(n) for n in numbers]
        except OverflowError:
            continue
        if all(0 <= v < 10 for v in values):
            rules.append((f"nplurals={max(values) + 1}; plural={text};", value))
    jobs, want = [], []
    for rule, value in rules:
        words = random_catalog(rng, rule)
        mo = make_words.to_mo(words)
        theirs = gettext.GNUTranslations(io.BytesIO(mo)) if value is None else None
        asked = [(-1, t) for t, (more, _) in words.items() if t and more is None] + [(n, t) for t, (more, _) in words.items() if more for n in numbers] + [(-1, "not there"), (3, "nor this")]
        asked = [(n, t) for n, t in asked if t and "\n" not in t]
        jobs.append((rng.choice([mo, swapped(mo)]), asked))
        want.append([(theirs.gettext(t) if theirs else words[t][1][0]) if n < 0 and t in words else None if t not in words else theirs.ngettext(t, t, n) if value is None else words[t][1][value(n)] for n, t in asked])
    got = ask(jobs)
    for (rule, _), (head, said), w, (_, asked) in zip(rules, got, want, jobs):
        bad = [(a, g, x) for a, g, x in zip(asked, said, w) if g != x]
        assert not bad, (rule, head, bad[:3])
    print(f"{len(rules)} catalogues say what they should, {sum(len(a) for _, a in jobs)} times")

    # Broken ones: what they say isn't checked, only that they say something and end
    broken = []
    for _ in range(suite.count(4000)):
        mo = bytearray(make_words.to_mo(random_catalog(rng, rng.choice(rules)[0])))
        for _ in range(rng.randrange(1, 6)):
            at = rng.randrange(len(mo)) if rng.random() < 0.4 else rng.randrange(min(len(mo), 28 + 64))
            mo[at] = rng.choice([0, 255, rng.randrange(256)])
        if rng.random() < 0.3:
            mo = mo[:rng.randrange(len(mo))]
        broken.append((bytes(mo), [(-1, "a"), (2, "x%d")]))
    ask(broken)
    deep = "(" * 5000 + "n" + ")" * 5000
    for rule in (f"nplurals=2; plural={deep[:900]};", "nplurals=2; plural=n/0;", "nplurals=2; plural=n%(n-n);", "nplurals=2; plural=", "nplurals=99; plural=n;", "nplurals=2; plural=7;", "nplurals=2; plural=n n;", "nplurals=2; plural=" + "n*" * 400 + "n;"):
        (_, said), = ask([(make_words.to_mo({"": (None, [f"Plural-Forms: {rule}\n"]), "%d": ("%ds", ["one", "more"])}), [(1, "%d"), (5, "%d")])])
        assert said == ["one", "more"], (rule[:60], said)
    print(f"{len(broken)} broken ones do no harm, and with a rule that makes no sense it is as in English")

    lists = {("", "de_AT.UTF-8@euro"): "de_AT@euro de_AT de", ("fr:pt_BR:nl", "de_DE.UTF-8"): "fr pt_BR pt nl de_DE de", ("fr", "C"): "", ("fr", "C.UTF-8"): "", ("fr", ""): "", ("", "POSIX"): "", ("../x:de", "../../etc"): "de", ("", "sr@latin"): "sr@latin sr"}
    path = program.folder / "languages"
    path.write_text("".join(f"languages {a} {b}\n" for a, b in lists))
    got = [l.strip() for l in program.both(path).decode().split("\n")[:-1]]
    assert got == list(lists.values()), got
    assert not subprocess.run([sys.executable, "-B", suite.ROOT / "tools/make_words.py", "--check"]).returncode
    print("WP-TK-39 PASS: texts in other languages")


if __name__ == "__main__":
    main()
