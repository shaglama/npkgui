# Wave F1, put together

What was tested together, on 2027-01-01: desktop services, drawings and shaders in the toolkit. The commits are those of [.github/ci/pins.env](../.github/ci/pins.env), which the hosted machines check out; the [blueprint](../research/NPKGUI-WAVE-F1-INTEGRATION-BLUEPRINT.md) says what each library hands to the next. The toolkit's own gates are in
[the milestones](MILESTONES.md).

| Gate | Result | Where |
| :--- | :--- | :--- |
| `AT-F1I-01` | Thirteen repositories, each with its seeds, and with them the driver and both examples, by one script in 19 minutes | `scripts/build_all.sh` |
| `AT-F1I-02` | 19 seeds with 2,158 checks: none is left open | `scripts/verify_seed.sh` of each |
| `AT-F1I-03` | Five shaders and a pack of 76 icons, made anew by `npkshaderc` and `npksvgc`, are byte for byte what is in the repository | `scripts/shaders.sh --check`, `scripts/icons.sh --check` |
| `AT-F1I-04`, `AT-F1I-05` | 26 stages are what their sources give, byte for byte, `spirv-val` accepts each, and its records are where the program has them. 1,200 random frames are what a model says | `npkrender-gpu`, `scripts/shaders.sh --check` and its gates |
| `AT-F1I-06` | The same from the GPU and from the processor: a colour picker by 72 decibels, a ring by 88, one that goes round by 79, a line of measurements by 68, placeholders by 69, a canvas by 67 | `tests/f1_shaders.py` |
| `AT-F1I-07` | Three drivers are killed while somebody pulls at the picker: none of 564 pictures is without it | `tests/f1_shaders.py` |
| `AT-F1I-08` | Of 1,200 damaged files 317 are still drawings. The slowest of these and of 24 hostile ones took 0.5 s | `tests/f1_vectors.py` |
| `AT-F1I-09` | 76 icons at four scales: 99 decibels between both renderers, and 61 from the same with sixteen times as many pixels | `tests/f1_vectors.py` |
| `AT-F1I-10` | A pack of 76 icons is there after 0.6 ms | `tests/f1_vectors.py` |
| `AT-F1I-11` | Another theme is another scene after 0.14 ms | `tests/f1_vectors.py` |
| `AT-F1I-12` | Without a bus, and after it has gone, the window goes on and costs nothing | `tests/f1_desktop.py` |
| `AT-F1I-13` | A screen reader finds everything with its name, hears what changes, and uses all of it | `tests/f1_desktop.py`, `tests/tk15_access.py` |
| `AT-F1I-14` | The desktop's colours are there at the start, and as soon as they change. Texts are in the font that somebody has chosen in GNOME or KDE, in five ways to write it | `tests/f1_desktop.py` |
| `AT-F1I-15` | Files are chosen in the desktop's dialogs, over the right window, and in the toolkit's own where there are none. IBus and Fcitx get the keys first, no key is lost or comes too early, and nothing that happens after a key overtakes it | `tests/f1_desktop.py` |
| `AT-F1I-16` | A session from a `logind` that is played, with other sessions in between. On Linux 7.0 with the real `systemd` somebody without rights has the screen and the keys; three times to another terminal and back, and a gallery that is killed | `tests/f1_seat.py`, `tests/vm_logind.py` |
| `AT-F1I-17` | 36 words while three drivers are shot, nine hostile clipboards answer, and the bus goes: every key arrives, and no file stays open | `tests/f1_chaos.py` |
| `AT-F1I-18` | A key in a file of 100,000 lines takes 1.1 to 1.5 ms when nothing else wants the machine, with a screen reader that hears of everything | `tests/f1_chaos.py` |

**Open:** the desktop here is one that the tests play. `npkbus` tests the same calls against the real accessibility bus, portal and IBus in its own repository; a whole session of GNOME or KDE with somebody in front of it has still to be tried, and so has a physical GPU.
