"""Random trees of boxes, as numbers for tests/layout_trees.npk and as a page for a browser. `python3 tests/boxes_model.py --ask CHROME FIREFOX` lays them out in both and writes what they say to
tests/boxes.xz, which WP-TK-08 compares with: first what Chrome says, and then, for the trees where Firefox sees it otherwise, what that says."""

import http.server
import json
import lzma
from pathlib import Path
import random
import struct
import subprocess
import sys
import tempfile
import threading
import time

ANSWERS = Path(__file__).with_name("boxes.xz")
TREES = 3000
EACH = 64
AUTO, LEAST, MOST = 0, 4, 5
PLACES = ["start", "end", "center", "space-between", "space-around", "space-evenly", "stretch", "baseline", "auto"]


def px(n):
    return (round(n * 64) << 3) | 1


def length(v) -> int:
    """('px', 3), ('%', 20), ('fr', 1), 'auto', 'min-content', 'max-content' as the library has it"""
    if isinstance(v, str):
        return {"auto": AUTO, "min-content": LEAST, "max-content": MOST}[v]
    kind, n = v
    if kind == "px":
        return px(n)
    return ((n * 65536 // 100) << 3 | 2) if kind == "%" else (round(n * 65536) << 3 | 3)


def css(v) -> str:
    return v if isinstance(v, str) else f"{v[1]}{v[0]}"


class Box:
    """One box: `n` are its numbers, `s` is its style, `words` what is in it"""

    def __init__(self, parent: int, n: dict, style: list, words=None):
        self.parent, self.n, self.style, self.words, self.children = parent, n, style, words, []


def some_sides(r, most):
    return [r.choice([0, 0, r.randint(0, most)]) for _ in range(4)]


def tree(seed: int) -> tuple[list[Box], list[int], int, int]:
    r = random.Random(f"boxes {seed}")
    boxes, tracks = [], []
    plain = seed % 3 == 0           # a third without what is rare
    width, height = r.randint(40, 700), r.choice([-1, r.randint(20, 500)])

    def track():
        """What a track is in CSS and as two lengths"""
        kind = r.randrange(7)
        if kind < 2:
            v = ("fr", r.choice([1, 1, 2, 3, 0.5]))
            return css(v), [AUTO, length(v)]
        if kind == 2:
            a, b = r.choice([("px", r.randint(0, 80)), "auto", "min-content", "max-content"]), r.choice([("px", r.randint(40, 200)), "auto", "min-content", "max-content", ("fr", 1)])
            return f"minmax({css(a)},{css(b)})", [length(a), length(b)]
        v = [("px", r.randint(5, 150)), ("%", r.randint(5, 60)), "auto", r.choice(["min-content", "max-content", "auto"])][kind - 3]
        return css(v), [length(v)] * 2

    def add(parent: int, depth: int, flow: str | None) -> int:
        """Adds a box to one whose children stand in `flow`"""
        n, s = {}, []
        me = len(boxes)
        box = Box(parent, n, s)
        boxes.append(box)
        sizes = [("px", r.randint(0, 260)), ("%", r.randint(0, 120)), "auto", "auto", "auto", "min-content", "max-content"]
        aspect = False
        if parent >= 0:
            if r.random() < 0.35:
                v = r.choice(sizes)
                n[11] = length(v)
                s.append(f"width:{css(v)}")
            if r.random() < 0.3:
                v = r.choice(sizes[:4])
                n[12] = length(v)
                s.append(f"height:{css(v)}")
            for at, name in (13, "min-width"), (14, "min-height"), (15, "max-width"), (16, "max-height"):
                if not plain and r.random() < 0.1:
                    v = r.choice([("px", r.randint(0, 120) + (60 if at > 14 else 0)), ("%", r.randint(0, 100))])
                    n[at] = length(v)
                    s.append(f"{name}:{css(v)}")
            floats = not plain and r.random() < 0.06
            margin = some_sides(r, 12) if r.random() < 0.3 else [0] * 4
            autos = [0] * 4
            if r.random() < 0.12:
                autos = [int(r.random() < 0.4) for _ in range(4)]
                margin = [0 if a else m for a, m in zip(autos, margin)]
            for i in range(4):
                n[21 + i], n[25 + i] = margin[i] * 64, autos[i]
            if any(margin) or any(autos):
                m = ["auto" if a else f"{v}px" for a, v in zip(autos, margin)]
                s.append(f"margin:{m[1]} {m[2]} {m[3]} {m[0]}")
            if floats:
                n[38] = 1
                inset, has = some_sides(r, 30), [int(r.random() < 0.5) for _ in range(4)]
                if not (has[0] or has[2]):
                    has[0] = 1
                if not (has[1] or has[3]):
                    has[1] = 1
                s.append("position:absolute")
                for i, name in enumerate(["left", "top", "right", "bottom"]):
                    n[39 + i], n[43 + i] = inset[i] * 64, has[i]
                    if has[i]:
                        s.append(f"{name}:{inset[i]}px")
            elif flow != "grid":
                grow, shrink = r.choice([0, 0, 1, 1, 2, 0.5, 0.25]), r.choice([1, 1, 1, 0, 2, 0.5])
                n[18], n[19] = round(grow * 65536), round(shrink * 65536)
                s.append(f"flex-grow:{grow};flex-shrink:{shrink}")
                if r.random() < 0.2:
                    v = r.choice([("px", r.randint(0, 150)), ("%", r.randint(0, 100))])
                    n[17] = length(v)
                    s.append(f"flex-basis:{css(v)}")
            if not floats and r.random() < 0.15:
                p = r.choice([0, 1, 2, 6, 7] if not plain and flow == "row" else [0, 1, 2, 6])
                n[7] = p
                s.append(f"align-self:{PLACES[p]}")
            if flow == "grid" and not floats:
                if r.random() < 0.2:
                    p = r.choice([0, 1, 2, 6])
                    n[8] = p
                    s.append(f"justify-self:{PLACES[p]}")
                spans = [r.choice([1, 1, 1, 2, 3]) if r.random() < 0.4 else 1 for _ in range(2)]
                starts = [r.randint(1, 4) if r.random() < 0.15 else 0 for _ in range(2)]
                n[53], n[54], n[55], n[56] = starts[0], spans[0], starts[1], spans[1]
                for name, at, span in ("column", starts[0], spans[0]), ("row", starts[1], spans[1]):
                    if at or span > 1:
                        s.append(f"grid-{name}:{at or 'auto'} / span {span}")
            if not plain and r.random() < 0.03:
                n[47] = 1
                s.append("display:none!important")
        if r.random() < 0.3:
            padding, border = some_sides(r, 14), some_sides(r, 3)
            for i in range(4):
                n[29 + i], n[33 + i] = padding[i] * 64, border[i] * 64
            s.append(f"padding:{padding[1]}px {padding[2]}px {padding[3]}px {padding[0]}px;border-width:{border[1]}px {border[2]}px {border[3]}px {border[0]}px")
        if r.random() < 0.1:
            n[37] = 1
            s.append("overflow:hidden")
        if depth == 0 or (parent >= 0 and r.random() < 0.45):
            if parent == 0 and not plain and r.random() < 0.25 and not any(n.get(k, 0) & 7 == 2 for k in (12, 13, 14, 15, 16)) and (flow != "grid" or n.get(11, 0) & 7 == 1):
                a = r.choice([0.5, 1, 1.5, 2])
                n[20] = round(a * 65536)
                s.append(f"aspect-ratio:{a}")
            elif r.random() < 0.9:
                box.words = (r.randint(1, 14), r.randint(1, 60), r.randint(4, 30))
                n[57], n[58], n[59] = box.words[0], box.words[1] * 64, box.words[2] * 64
            s.append("display:block")
            return me
        mine = r.choice(["row", "row", "column", "column", "grid"])
        gaps = [r.choice([0, 0, r.randint(1, 12)]) for _ in range(2)]
        n[9], n[10] = gaps[0] * 64, gaps[1] * 64
        s.append(f"gap:{gaps[1]}px {gaps[0]}px")
        if mine == "grid":
            n[1] = 2
            columns, rows = [track() for _ in range(r.randint(1, 4))], [track() for _ in range(r.randint(0, 3))]
            n[48], n[49] = len(tracks) // 2, len(columns)
            for _, t in columns:
                tracks.extend(t)
            n[50], n[51] = len(tracks) // 2, len(rows)
            for _, t in rows:
                tracks.extend(t)
            s.append("display:grid;grid-template-columns:" + " ".join(c for c, _ in columns))
            if rows:
                s.append("grid-template-rows:" + " ".join(c for c, _ in rows))
            if r.random() < 0.3:
                v = ("px", r.randint(5, 60))
                n[52] = length(v)
                s.append(f"grid-auto-rows:{css(v)}")
            # Stretch is what auto tracks do
            for at, name in (4, "justify-content"), (6, "align-content"):
                p = r.choice([0, 1, 2, 3, 4, 5, 6, 6, 6])
                n[at] = p
                s.append(f"{name}:{PLACES[p]}")
            p = r.choice([0, 1, 2, 6, 6])
            n[5] = p
            s.append(f"align-items:{PLACES[p]}")
        else:
            turned, wrap = int(r.random() < 0.12), int(r.random() < 0.3 and (mine == "row" or parent < 0))         # how wide columns that wrap want to be is a question of its own
            n[1], n[2], n[3] = int(mine == "column"), turned, wrap
            s.append(f"display:flex;flex-direction:{mine}{'-reverse' * turned};flex-wrap:{'wrap' if wrap else 'nowrap'}")
            p = r.choice([0, 0, 1, 2, 3, 4, 5])
            n[4] = p
            s.append(f"justify-content:{'flex-' * (p < 2)}{PLACES[p]}")
            p = r.choice([0, 1, 2, 6, 6, 6] + ([7] if mine == "row" and not plain else []))
            n[5] = p
            s.append(f"align-items:{PLACES[p]}")
            p = r.choice([0, 1, 2, 3, 4, 5, 6, 6])
            n[6] = p
            s.append(f"align-content:{PLACES[p]}")
        for _ in range(r.randint(1, 5)):
            box.children.append(add(me, depth - 1, mine))
        return me

    add(-1, r.randint(1, 4), None)
    if not plain and r.random() < 0.15:
        boxes[0].n[60] = 1
        boxes[0].style.append("direction:rtl")
    return boxes, tracks, width, height


def numbers(t) -> tuple:
    """The case for tests/layout_trees.npk"""
    boxes, tracks, width, height = t
    out = [len(tracks) // 2, *tracks]
    defaults = {5: 6, 6: 6, 7: 8, 8: 8, 19: 65536, 54: 1, 56: 1}
    for b in boxes:
        row = [0] * EACH
        for k, v in {**defaults, **b.n}.items():
            row[k] = v
        row[0] = b.parent
        out += row
    return [width * 64, height * 64 if height >= 0 else -1, 0, 0, 0, 0], struct.pack(f"<{len(out)}q", *out)


def page(trees: list) -> str:
    def html(boxes, i, more=""):
        b = boxes[i]
        inner = "".join(html(boxes, k) for k in b.children)
        if b.words:
            inner = f'<i style="width:{b.words[1]}px;height:{b.words[2]}px"></i>' * b.words[0]
        return f'<b style="{";".join(b.style)}{more}">{inner}</b>'
    body = "".join(f'<p>{html(boxes, 0, f";width:{w}px" + (f";height:{h}px" if h >= 0 else ""))}</p>' for boxes, _, w, h in trees)
    return f"""<!DOCTYPE html><meta charset=utf-8><style>
*{{margin:0;padding:0;box-sizing:border-box;scrollbar-width:none}} p{{position:absolute;left:0;top:0;width:2000px;font-size:0;line-height:0}} b{{position:relative;border:0 solid}} i{{display:inline-block;vertical-align:baseline}}
</style>{body}<script>
let out=[];for(const p of document.querySelectorAll('p')){{let t=[];for(const b of p.querySelectorAll('b')){{const q=b.getBoundingClientRect();t.push(q.x*64,q.y*64,q.width*64,q.height*64)}}out.push(t)}}
document.body.textContent='ANSWER'+JSON.stringify(out)+'END'</script>"""


def ask_chrome(browser: str, trees: list) -> list[list[float]]:
    with tempfile.TemporaryDirectory(prefix="npkgui-boxes-") as folder:
        path = Path(folder) / "boxes.html"
        path.write_text(page(trees))
        text = subprocess.run([browser, "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={folder}/profile", "--window-size=2400,1600", "--dump-dom", path.as_uri()], capture_output=True, text=True, timeout=600).stdout
        return json.loads(text[text.rindex("ANSWER") + 6:text.rindex("END")])


def ask_firefox(browser: str, trees: list) -> list[list[float]]:
    """Firefox has no way to print a page, so that the page sends its answer to a small server here"""
    said = []

    class Server(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(page(trees).replace("document.body.textContent='ANSWER'+JSON.stringify(out)+'END'", "fetch('/said',{method:'POST',body:JSON.stringify(out)})").encode() if self.path == "/" else b"")

        def do_POST(self):
            said.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(204)
            self.end_headers()

        def log_message(self, *_):
            pass

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server) as server, tempfile.TemporaryDirectory(prefix="npkgui-boxes-", dir=Path.home() / ".cache/npkgui", ignore_cleanup_errors=True) as folder:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        run = subprocess.Popen([browser, "--headless", "--no-remote", "--profile", folder, f"http://127.0.0.1:{server.server_port}/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        until = time.monotonic() + 300
        while not said and time.monotonic() < until and run.poll() is None:
            time.sleep(0.2)
        run.terminate()
        run.wait(20)
        server.shutdown()
    return said[0]


def answers() -> tuple[list[tuple], dict[int, tuple]]:
    """What Chrome says for each tree, and what Firefox says where it is something else: four numbers for each box, in 1/64 of a pixel"""
    data = lzma.decompress(ANSWERS.read_bytes())
    values = struct.unpack(f"<{len(data) // 4}i", data)
    chrome, firefox, at = [], {}, 0
    while at < len(values):
        tree, count = values[at:at + 2]
        box = values[at + 2:at + 2 + count]
        if tree >= 0:
            chrome.append(box)
        else:
            firefox[-tree - 1] = box
        at += 2 + count
    return chrome, firefox


if __name__ == "__main__":
    if sys.argv[1:2] != ["--ask"] or len(sys.argv) != 4:
        sys.exit(__doc__)
    trees = [tree(i) for i in range(TREES)]
    chrome, firefox = ask_chrome(sys.argv[2], trees), ask_firefox(sys.argv[3], trees)
    flat = [v for i, t in enumerate(chrome) for v in (i, len(t), *map(round, t))]
    other = [i for i in range(TREES) if max(abs(a - b) for a, b in zip(chrome[i], firefox[i])) > 8]
    flat += [v for i in other for v in (-i - 1, len(firefox[i]), *map(round, firefox[i]))]
    ANSWERS.write_bytes(lzma.compress(struct.pack(f"<{len(flat)}i", *flat), preset=9 | lzma.PRESET_EXTREME))
    print(f"{TREES} trees, {sum(len(t) for t in chrome) // 4} boxes, {len(other)} trees are others in Firefox, {ANSWERS.stat().st_size} bytes")
