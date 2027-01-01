#!/usr/bin/env python3
"""WP-23 (AT-GUI-20): what can be known without running anything. NIKOS proves the functions that read font files and text of strangers; and nothing in text layout works with floating point, in the whole program as it is compiled."""

from pathlib import Path

import suite

program = suite.Program(Path(__file__).with_suffix(".npk"))
program.both()
program.prove("proof_chars", "proof_steps", "proof_style", "proof_blocks", "proof_marks", domains="interval")
suite.Program(Path(__file__).with_name("layout_player.npk")).no_floats()
suite.Program(Path(__file__).with_name("wp03_fonts.npk")).no_floats()
print("WP-20 PASS")
