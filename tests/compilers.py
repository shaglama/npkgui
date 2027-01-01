"""The compilers of other repositories that this one's generated files come from: each is built from the checkout next to this one and kept in ~/.cache/npkgui until its sources change.

python3 tests/compilers.py NAME prints where it is."""

import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import suite

# Name: its repository, its program, and the variable of the environment that may name another one
ALL = {"npkshaderc": ("npkshader", "src/api_cli/npkshaderc_main.npk", "NPKSHADERC"), "npksvgc": ("npksvg", "tools/npksvgc_cli.npk", "NPKSVGC")}


def compiler(name: str) -> Path:
    repository, program, variable = ALL[name]
    if named := os.environ.get(variable):
        return Path(named)
    sources = suite.ROOT.parent / repository
    total = hashlib.sha256()
    for path in sorted([*(sources / "src").rglob("*.npk"), *(sources / "tools").glob("*.npk")]):
        total.update(path.read_bytes())
    kept = suite.CACHE / f"{name}-{total.hexdigest()[:20]}"
    if not kept.exists():
        suite.CACHE.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sources / "scripts/build.sh", "-o", folder, sources / program], check=True, stdout=subprocess.DEVNULL)
            half = kept.with_suffix(".half")
            half.write_bytes((Path(folder) / f"{Path(program).stem}.O2").read_bytes())
            half.chmod(0o755)
            half.rename(kept)
        for old in suite.CACHE.glob(f"{name}-*"):
            if old != kept:
                old.unlink()
    return kept


if __name__ == "__main__":          # for scripts/shaders.sh and scripts/icons.sh
    print(compiler(sys.argv[1]))
