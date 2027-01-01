#!/usr/bin/env python3
"""WP-TK-17, WP-TK-33 (AT-TK-19): every colour that is read stands out from everything that it can stand on, 4.5 : 1 and 7 : 1 in the theme with high contrast, by the formula of WCAG 2.2 in floating point; also with 700 accent colours; and
what moves is where the formulas of its ease and its spring say."""

import math
import random
import struct

import suite

program = suite.Program(suite.ROOT / "tests/tk_numbers.npk")
NAMES = "page panel raised sunken hover press chosen mark text soft faint line_strong accent accent_hover accent_press on_accent accent_text good warn bad bad_fill".split()


def numbers(data: bytes) -> tuple:
    return struct.unpack(f"<{len(data) // 8}q", data)


def pack(values) -> bytes:
    values = list(values)
    return struct.pack(f"<{len(values)}q", *values)


def light(c: int) -> float:
    def one(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * one(c >> 16 & 255) + 0.7152 * one(c >> 8 & 255) + 0.0722 * one(c & 255)


def contrast(a: int, b: int) -> float:
    a, b = sorted((light(a), light(b)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def audit(t: dict, least: float, what: str) -> int:
    pairs = [(f, b, least) for f in ("text", "soft", "faint", "accent_text", "good", "warn", "bad") for b in ("page", "panel", "raised", "sunken", "hover", "press", "chosen")]
    pairs += [("text", "mark", least)] + [("on_accent", b, least) for b in ("accent", "accent_hover", "accent_press")] + [("line_strong", b, 3) for b in ("page", "panel", "raised", "sunken")]
    pairs += [(f"code{i}", b, least) for i in range(12) for b in ("page", "sunken", "panel")]
    for f, b, least in pairs:
        assert contrast(t[f], t[b]) >= least - 0.02, f"{what}: {f} on {b} is {contrast(t[f], t[b]):.2f} : 1"
    return len(pairs)


if __name__ == "__main__":
    rng = random.Random("theme")
    count = 0
    accents = [0] + [0xFF000000 | rng.choice([rng.getrandbits(24), rng.choice([0, 255]) << 16 | rng.choice([0, 255]) << 8 | rng.choice([0, 255])]) for _ in range(700)]
    for kind, name in enumerate(["dark", "light", "contrast"]):
        for accent, (*_, data) in zip(accents, program.batch([], [(1, kind, a, b"") for a in accents], both=True)):
            values = numbers(data)
            t = dict(zip(NAMES, values)) | {f"code{i}": v for i, v in enumerate(values[len(NAMES):])}
            if accent:          # only what depends on it
                least = 7 if kind == 2 else 4.5
                for f, b in [("accent_text", b) for b in ("page", "panel", "raised", "chosen", "press")] + [("on_accent", b) for b in ("accent", "accent_hover", "accent_press")]:
                    assert contrast(t[f], t[b]) >= least - 0.03, f"{name} with {accent:08x}: {f} on {b} is {contrast(t[f], t[b]):.2f} : 1"
                    count += 1
            else:
                count += audit(t, 7 if kind == 2 else 4.5, name)
    pairs = [rng.getrandbits(24) for _ in range(20000)]
    for (a, b), got in zip(zip(pairs[::2], pairs[1::2]), numbers(program.batch([], [(2, pack(pairs))], both=True)[0][-1])):
        assert abs(got / 1000 - contrast(a, b)) < 0.002 + contrast(a, b) * 0.002, (hex(a), hex(b), got)
    print(f"WP-TK-33 PASS: {count} pairs of colours can be read, and 10,000 contrasts are right")

    worst = 0.0
    cases, wanted = [], []
    for _ in range(300):
        spring, start, goal, time = rng.random() < 0.7, rng.randint(-10**6, 10**6), rng.randint(-10**6, 10**6), rng.randint(20, 900) * 10**6
        speed = rng.randint(-5 * 10**6, 5 * 10**6) if spring else 0
        moments = sorted(rng.randint(0, time + time // 10) for _ in range(50))
        cases.append((3, int(spring), start, goal, speed, time, pack(moments)))
        want = []
        for at in moments:
            t, far = at / 1e9, start - goal
            if at >= time:
                want.append((goal, 0))
            elif spring:
                w = 9.23 / (time / 1e9)
                want.append((goal + (far + (speed + w * far) * t) * math.exp(-w * t), (speed - w * t * (speed + w * far)) * math.exp(-w * t)))
            else:
                left = 1 - at / time
                want.append((goal + far * left ** 3, 3 * -far * left ** 2 / (time / 1e9)))
        wanted.append(want)
    for case, want, (*_, data) in zip(cases, wanted, program.batch([], cases, both=True)):
        got = numbers(data)
        for i, (value, speed) in enumerate(want):
            far = max(abs(got[2 * i] - value), abs(got[2 * i + 1] - speed) * 1e-3)
            assert far < 3 + 1e-6 * (abs(case[2]) + abs(case[3]) + abs(case[4])), (case[:6], i, got[2 * i:2 * i + 2], value, speed)
            worst = max(worst, far)
    print(f"WP-TK-17 PASS: 15,000 places of what moves, at most {worst:.1f} of two million off")
