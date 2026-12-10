r"""The playable flag of each race a plugin holds, read from the record that wins in the profile.

    python tools/race_playable.py --mo2 <instance dir> --profile <name> <plugin file>

For every RACE record in the plugin (its own and its overrides) the active plugins of the profile that hold the same
record are read in load order; the last one wins. The flag is bit 0 of the flags at offset 32 of DATA (the bit
tools/dragbody_patch.py takes off; D1, "The web search and the three repairs"). Prints one line per race: the form,
the editor ID, the winning plugin and "playable" or "not playable", then the counts and the plugin's SHA-256.
Final pass, Part A item 3: for DragbodyMerge.esp, 12 of 12 not playable, won by MU Dragbody Patch.esp.
Exit code 0 when no race of the plugin is playable in its winning record, else 1.
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_records as er  # noqa: E402
import esp_overlap as eo  # noqa: E402


def races(data: bytes, name: str) -> dict:
    """(master or own file, object id) -> (editor ID, fields) for every RACE record."""
    masters = [m.lower() for m in er.header(data)]
    out = {}
    for _top, rtype, flags, form_id, offset, size in eo.walk(data, {b"RACE"}):
        if rtype != b"RACE":
            continue
        mi = form_id >> 24
        key = (masters[mi] if mi < len(masters) else name.lower(), form_id & 0xFFFFFF)
        f = eo.fields(eo.body_of(data, flags, offset, size))
        out[key] = (er.text(f.get(b"EDID", (b"",))[0]), f)
    return out


def playable(f: dict) -> bool | None:
    data = f.get(b"DATA", (b"",))[0]
    if len(data) < 36:
        return None
    return bool(struct.unpack_from("<I", data, 32)[0] & 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("plugin")
    a = ap.parse_args()
    path = Path(a.plugin)
    data = path.read_bytes()
    mine = races(data, path.name)
    plugins = er.active_plugins(a.mo2, a.profile)
    mods = er.mod_order(a.mo2, a.profile)
    winner = {}
    for name in plugins:
        p = er.find_plugin(a.mo2, mods, name)
        if p is None:
            continue
        for key, (edid, f) in races(p.read_bytes(), name).items():
            if key in mine:
                winner[key] = (name, edid, f)
    n_play = n_not = n_unknown = 0
    for key in sorted(mine):
        w = winner.get(key)
        if w is None:
            print(f"{key[0]}:{key[1]:06X}  {mine[key][0]}: the plugin is not active in the profile; no winner")
            n_unknown += 1
            continue
        pl = playable(w[2])
        n_play += pl is True
        n_not += pl is False
        n_unknown += pl is None
        print(f"{key[0]}:{key[1]:06X}  {w[1]:40} winner {w[0]:32} "
              f"{'playable' if pl else 'not playable' if pl is False else 'DATA too short'}")
    print(f"{len(mine)} races in {path.name}: {n_not} not playable, {n_play} playable, {n_unknown} unknown")
    print(f"{path.name} SHA-256 {hashlib.sha256(data).hexdigest().upper()}")
    for name in ("MU Dragbody Patch.esp",):
        p = er.find_plugin(a.mo2, mods, name)
        if p is not None:
            print(f"{name} SHA-256 {hashlib.sha256(p.read_bytes()).hexdigest().upper()}")
    return 0 if n_play == 0 and n_unknown == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
