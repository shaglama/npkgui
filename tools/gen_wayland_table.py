#!/usr/bin/env python3
"""tools/gen_wayland_table.py FOLDER [--check]

Makes src/host/wayland_table.npk and tests/wayland_protocol.json from Wayland's own description of its protocols: the numbers of requests and events, and what each event brings with it; for the tests
also what each request takes, and since which version. FOLDER has wayland.xml (of libwayland-dev) and wayland-protocols somewhere in it, as
usr/share of these packages; only the numbers are taken. --check compares with the file that is there."""

from pathlib import Path
import json
import sys
import xml.etree.ElementTree as xml

ROOT = Path(__file__).resolve().parents[1]
# What the library speaks, and up to which version
SPOKEN = {"wl_display": 1, "wl_registry": 1, "wl_callback": 1, "wl_compositor": 6, "wl_shm": 1, "wl_shm_pool": 1, "wl_buffer": 1, "wl_surface": 6, "wl_region": 1, "wl_seat": 9, "wl_pointer": 9, "wl_keyboard": 9, "wl_touch": 9, "wl_output": 4, "wl_data_device_manager": 3, "wl_data_device": 3,
          "wl_data_source": 3, "wl_data_offer": 3, "xdg_wm_base": 6, "xdg_surface": 6, "xdg_toplevel": 6, "xdg_positioner": 6, "xdg_popup": 6, "wp_viewporter": 1, "wp_viewport": 1, "wp_fractional_scale_manager_v1": 1, "wp_fractional_scale_v1": 1, "wp_cursor_shape_manager_v1": 1, "wp_cursor_shape_device_v1": 1,
          "zxdg_decoration_manager_v1": 1, "zxdg_toplevel_decoration_v1": 1, "xdg_activation_v1": 1, "xdg_activation_token_v1": 1, "zxdg_exporter_v2": 1, "zxdg_exported_v2": 1, "zwp_text_input_manager_v3": 1, "zwp_text_input_v3": 1,
          "zwp_primary_selection_device_manager_v1": 1, "zwp_primary_selection_device_v1": 1, "zwp_primary_selection_source_v1": 1, "zwp_primary_selection_offer_v1": 1, "zwp_linux_dmabuf_v1": 5, "zwp_linux_buffer_params_v1": 5, "zwp_linux_dmabuf_feedback_v1": 5}
LETTER = {"int": "i", "uint": "u", "fixed": "f", "string": "s", "object": "o", "new_id": "n", "array": "a", "fd": "h"}


def made(folder: Path) -> tuple[str, str]:
    found = {}
    for path in sorted(folder.rglob("*.xml")):
        if "wayland" in str(path) and "xdg-shell-unstable" not in path.name:            # its old drafts have the same names
            for interface in xml.parse(path).getroot().findall("interface"):
                if interface.get("name") in SPOKEN:
                    found.setdefault(interface.get("name"), interface)
    assert set(found) == set(SPOKEN), sorted(set(SPOKEN) - set(found))
    kinds, requests, events = [], [], []
    for n, name in enumerate(SPOKEN):
        known = [int(e.get("since", 1)) <= SPOKEN[name] for e in found[name].findall("event")]
        assert int(found[name].get("version")) >= SPOKEN[name], name
        kinds.append(f"pub fixed int64:OF_{name.upper()} = {n + 1}i64;{'':{max(0, 50 - len(name))}}// up to version {SPOKEN[name]}")
        requests += [f"pub fixed int64:RQ_{name.upper()}_{r.get('name').upper()} = {i}i64;" for i, r in enumerate(found[name].findall("request")) if int(r.get("since", 1)) <= SPOKEN[name]]
        for i, e in enumerate(found[name].findall("event")):
            if known[i]:
                events.append((n + 1, i, f"EV_{name.upper()}_{e.get('name').upper()}", "".join(LETTER[a.get("type")] for a in e.findall("arg"))))
    rows = [[] for _ in range(len(SPOKEN) + 1)]
    for kind, i, _, letters in events:
        assert len(rows[kind]) == i
        rows[kind].append(letters)
    starts, all_rows = [0], []
    for row in rows[1:]:
        all_rows += row
        starts.append(len(all_rows))
    line = "\n"
    # [name, since, [[letter, interface or None, may be nothing], ...]] for each request and event
    def told(node, what, most):
        return [[m.get("name"), int(m.get("since", 1)), [[LETTER[a.get("type")], a.get("interface"), a.get("allow-null") == "true"] for a in m.findall("arg")]] for m in node.findall(what) if int(m.get("since", 1)) <= most]
    checks = {name: {"version": most, "requests": told(found[name], "request", most), "events": told(found[name], "event", most)} for name, most in SPOKEN.items()}
    checks_text = "{\n" + ",\n".join(f"{json.dumps(name)}: {json.dumps(checks[name], separators=(',', ':'))}" for name in checks) + "\n}\n"
    return checks_text, f"""mod:wayland_table;

// Made by tools/gen_wayland_table.py from the descriptions of Wayland's protocols. Kinds of objects: what the library speaks.
{line.join(kinds)}
pub func:interface_name = string(int64:kind) pure never fails {{
    pick (kind) {{
{line.join(f'        ({n + 1}i64) {{ pass "{name}"; }},' for n, name in enumerate(SPOKEN))}
        (*) {{ pass ""; }}
    }}
}};
pub func:highest_version = int64(int64:kind) pure never fails {{ fixed int64[{len(SPOKEN)}]:V = [{', '.join(f'{v}i64' for v in SPOKEN.values())}]; pass (is ((kind >= 1i64) && (kind <= {len(SPOKEN)}i64)) : V[kind - 1i64] : 0i64); }};
pub fixed int64:KINDS = {len(SPOKEN)}i64;

// The numbers of requests
{line.join(requests)}

// And those of events
{line.join(f'pub fixed int64:{name} = {i}i64;' for _, i, name, _ in events)}

// What an event brings: i and u are numbers, f a number with 8 fractional bits, s a text, o and n objects, a an array, h a file. Those of a kind begin where EVENT_ROWS says, and each ends with a space
pub func:event_letters = string() pure never fails {{ pass "{' '.join(all_rows)} "; }};
pub fixed int64[{len(starts)}]:EVENT_ROWS = [{', '.join(f'{v}i64' for v in starts)}];
"""


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[2:] not in ([], ["--check"]):
        sys.exit(__doc__)
    checks, text = made(Path(sys.argv[1]))
    for target, new in ((ROOT / "src/host/wayland_table.npk", text), (ROOT / "tests/wayland_protocol.json", checks)):
        if not sys.argv[2:]:
            target.write_text(new)
        elif target.read_text() != new:
            sys.exit(f"{target.name} isn't what tools/gen_wayland_table.py makes")
