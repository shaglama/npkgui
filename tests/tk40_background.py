"""WP-TK-40 (AT-TK-30) -- what takes a while is done by others: files that come slowly, folders, programs that talk and programs that flood, many at once, and none of them may hold up the thread that has the window."""

import os
from pathlib import Path
import random
import select
import subprocess
import tempfile
import threading
import time

import suite

program = suite.Program(suite.ROOT / "tests/background_player.npk")
GOING, DONE, MISSING, FORBIDDEN, TOO_LARGE, FAILED, GIVEN_UP, NO_SUCH = range(8)
MASK = (1 << 64) - 1


class Player:
    def __init__(self, workers: int, level="O2"):
        self.p = subprocess.Popen([f"{program.prefix}.{level}", str(workers)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.rest, self.ends, self.began, self.took = b"", {}, 0, {}

    def __enter__(self):
        return self

    def __exit__(self, *_):
        if self.p.poll() is None:
            self.p.kill()
        self.p.wait()
        self.p.stdin.close()
        self.p.stdout.close()

    def say(self, line) -> int:
        """Something that gets a number: which"""
        self.p.stdin.write(os.fsencode(line) + b"\n")
        self.p.stdin.flush()
        if line.split()[0] in ("read", "list", "write", "run"):
            self.began += 1
            return self.began
        return 0

    def until(self, done, seconds=20.0):
        end = time.monotonic() + seconds
        while not done():
            left = end - time.monotonic()
            assert left > 0, f"waited in vain; {self.ends}"
            if select.select([self.p.stdout], [], [], left)[0]:
                data = os.read(self.p.stdout.fileno(), 1 << 20)
                assert data or done(), "it has ended"
                if not data:
                    return
                self.rest += data
                *lines, self.rest = self.rest.split(b"\n")
                for l in lines:
                    w = l.split(b" ")
                    if w[0] == b"ended":
                        self.ends[int(w[1])] = tuple(map(int, w[2:6]))
                    elif w[0] == b"took":
                        self.took.setdefault(int(w[1]), []).append((int(w[2]), b" ".join(w[4:])))
                    elif w[0] == b"longest":
                        self.longest = int(w[1])

    def ended(self, n: int, seconds=20.0) -> tuple[int, int, int, int]:
        """(how, size, bytes that lie there, status)"""
        self.until(lambda: n in self.ends, seconds)
        return self.ends[n]

    def take(self, n: int) -> bytes:
        before = len(self.took.get(n, []))
        self.say(f"take {n}")
        self.until(lambda: len(self.took.get(n, [])) > before)
        return self.took[n][-1]

    def quit(self) -> int:
        self.say("quit")
        self.until(lambda: hasattr(self, "longest"))
        self.p.wait(20)
        assert self.p.returncode == 0, self.p.returncode
        return self.longest


def files(folder: Path):
    with Player(2) as p:
        (folder / "small").write_bytes(b"what is in it")
        (folder / "empty").write_bytes(b"")
        with open(folder / "large", "wb") as f:
            f.truncate(200 << 20)
        (folder / "secret").write_bytes(b"x")
        (folder / "secret").chmod(0)
        a, b, c = p.say(f"read {folder}/small 1000"), p.say(f"read {folder}/empty 1000"), p.say(f"read {folder}/nothing 1000")
        assert p.ended(a) == (DONE, 13, 13, 1) and p.take(a) == (13, b"what is in it") and p.ended(b)[:3] == (DONE, 0, 0) and p.ended(c)[0] == MISSING
        assert p.ended(p.say(f"read {folder}/small 12"))[0] == TOO_LARGE and p.ended(p.say(f"read {folder} 1000"))[0] == FAILED
        if os.geteuid():
            assert p.ended(p.say(f"read {folder}/secret 1000"))[0] == FORBIDDEN
        assert p.ended(p.say(f"read {folder}/large {1 << 30}"))[:3] == (DONE, 200 << 20, 200 << 20)
        # Written beside it, and put in its place
        (folder / "link").symlink_to("small")
        assert p.ended(p.say(f"write {folder}/small something else"))[0] == DONE and (folder / "small").read_bytes() == b"something else"
        (folder / "small").chmod(0o751)
        assert p.ended(p.say(f"write {folder}/link by way of a link"))[0] == DONE and (folder / "link").is_symlink() and (folder / "small").read_bytes() == b"by way of a link" and (folder / "small").stat().st_mode & 0o777 == 0o751
        if os.geteuid():
            (folder / "shut").mkdir()
            (folder / "shut/own").write_bytes(b"longer than before")
            (folder / "shut").chmod(0o555)
            assert p.ended(p.say(f"write {folder}/shut/own here"))[0] == DONE and (folder / "shut/own").read_bytes() == b"here" and p.ended(p.say(f"write {folder}/shut/new x"))[0] == FAILED
            (folder / "shut").chmod(0o755)
            (folder / "shut/own").unlink()
            (folder / "shut").rmdir()
        assert p.ended(p.say(f"write {folder}/no/where x"))[0] == FAILED and sorted(x.name for x in folder.iterdir()) == ["empty", "large", "link", "secret", "small"]
        n = p.say(f"list {folder}")
        assert p.ended(n)[0] == DONE
        names = set(p.take(n)[1].rstrip(b"\0").split(b"\0"))
        assert {x[1:] for x in names} == {b"empty", b"large", b"link", b"secret", b"small"} and b"fsmall" in names, names
        assert p.ended(p.say(f"list {folder}/nothing"))[0] == MISSING
        longest = p.quit()
    print(f"WP-TK-40 files and folders; the longest turn took {longest} µs")
    return longest


def slowly(folder: Path):
    """A file that comes in pieces with long breaks, on a disk that is asleep so to speak: a pipe with a name"""
    os.mkfifo(folder / "slow")
    with Player(2) as p:
        n = p.say(f"read {folder}/slow 100000000")

        def write():
            with open(folder / "slow", "wb", buffering=0) as f:
                for _ in range(40):
                    time.sleep(0.02)
                    f.write(b"x" * 50000)
        t = threading.Thread(target=write)
        t.start()
        (folder / "quick").write_bytes(b"here")
        began = time.monotonic()
        for _ in range(20):
            assert p.ended(p.say(f"read {folder}/quick 100"))[0] == DONE
        assert time.monotonic() - began < 0.6, "the slow one holds up the others"
        assert p.ended(n)[:3] == (DONE, -1, 2_000_000)
        t.join()
        # Two that never answer have both threads. What nobody wants any more is not waited for
        held = [p.say(f"read {folder}/slow 1000") for _ in range(2)]
        time.sleep(0.1)
        waits = p.say(f"read {folder}/quick 100")
        time.sleep(0.2)
        p.until(lambda: True)
        assert waits not in p.ends
        for h in held:
            p.say(f"forget {h}")
        with open(folder / "slow", "wb", buffering=0):
            time.sleep(0.05)
        assert p.ended(waits)[0] == DONE
        longest = p.quit()
    print(f"WP-TK-40 slow files; the longest turn took {longest} µs")
    return longest


def programs(folder: Path):
    with Player(1) as p:
        n = p.say("run cat")
        p.say(f"tell {n} hello there")
        p.say(f"tell {n} " + "y" * 300000)
        p.say(f"mute {n}")
        assert p.ended(n)[:4] == (DONE, -1, 300013, 0), p.ends
        assert p.ended(p.say("run false"))[3] == 1 and p.ended(p.say("run sh -c kill\x0b-9\x0b$$".replace("\x0b", "\t")))[0] == DONE
        assert p.ended(p.say("run no-such-program"))[3] == 127
        # One that floods us, while another one talks
        flood = p.say("run yes")
        talk = p.say("run cat")
        began = time.monotonic()
        for k in range(50):
            p.say(f"tell {talk} {k}")
        heard = 0
        while heard < sum(len(str(k)) + 1 for k in range(50)):
            heard += p.take(talk)[0]
            assert time.monotonic() - began < 5, "the flood holds up the other one"
            time.sleep(0.01)
        p.say(f"forget {flood}")
        p.say(f"forget {talk}")
        time.sleep(0.2)
        left = subprocess.run(["pgrep", "-P", str(p.p.pid)], stdout=subprocess.PIPE, text=True).stdout.split()
        assert not left, f"{left} go on"
        longest = p.quit()
    print(f"WP-TK-40 other programs; the longest turn took {longest} µs")
    return longest


def many(folder: Path):
    """A thousand at once, half of which are given up again; nothing stays open"""
    rng = random.Random(4)
    for k in range(50):
        (folder / f"f{k}").write_bytes(rng.randbytes(rng.choice([0, 10, 5000, 300000])))
    with Player(3) as p:
        first = p.say(f"list {folder}")
        p.ended(first)
        p.say(f"forget {first}")
        before = len(os.listdir(f"/proc/{p.p.pid}/fd"))
        numbers, given_up = [], set()
        for k in range(1000):
            n = p.say(rng.choice([f"read {folder}/f{rng.randrange(60)} 200000", f"list {folder}", f"write {folder}/w{rng.randrange(20)} some text {k}"]))
            numbers.append(n)
            if rng.random() < 0.5:
                n = rng.choice(numbers)
                p.say(f"forget {n}")
                given_up.add(n)
        for n in numbers:
            if n not in given_up:
                assert p.ended(n, 60)[0] in (DONE, MISSING, TOO_LARGE), p.ends[n]
                p.say(f"forget {n}")
        time.sleep(0.3)
        after = len(os.listdir(f"/proc/{p.p.pid}/fd"))
        assert after <= before + 1, (before, after)
        # And it ends with its hands full
        for k in range(300):
            p.say(f"read {folder}/f{k % 50} 400000")
        longest = p.quit()
    print(f"WP-TK-40 a thousand things; the longest turn took {longest} µs")
    return longest


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="npkgui-") as folder:
        parts = []
        for k, part in enumerate((files, slowly, programs, many)):
            for attempt in range(4):            # another program may have had the machine
                own = Path(folder, f"{k}-{attempt}")
                own.mkdir()
                longest = part(own)
                for f in own.glob("secret"):
                    f.chmod(0o600)
                # The last one asks for three hundred things in one turn
                if k == 3 or longest < 50_000:
                    break
            parts.append(longest)
    assert max(parts[:3]) < 50_000, parts
    print(f"WP-TK-40 PASS: no turn took longer than {max(parts[:3])} µs, and one that asks for three hundred things took {parts[3]}")
