"""What a plugin that is not in the profile yet would override, and what would be lost by it.

Usage:
    python tools/esp_overlap.py --mo2 <instance dir> --profile <name> <plugin file> [--after <plugin name>]
        [--out <file>]

For every record of the plugin that overrides a master's record, the active plugins of the profile that hold the
same record are read in load order. The plugin is taken to load last, or right after the plugin named with
--after. The record is then compared field by field (subrecord type by subrecord type) with the winner of the
plugins before it:

    same        the field equals the winner's
    own         the winner's value is the one of the record's first holder (the master); the plugin changes it
    lost        the plugin carries a value an earlier holder had, and the winner's later change is not in it
    both        the plugin and an earlier plugin each changed the field in another way

"lost" and "both" name the plugin whose value the winner holds: the change the game would lose. Records held by
a plugin that loads after the given place are listed apart: there that plugin wins over the new one.

Prints a summary; --out gets one line per field that is not "same". Reads files only; needs no packages.
"""
import argparse
import struct
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_records as er  # noqa: E402


def walk(data, tops=None, start=0, end=None, top=None):
    """Yield (top group's label, type, flags, form ID, body offset, size). `tops` limits the top-level groups."""
    end = len(data) if end is None else end
    pos = start
    while pos + 24 <= end:
        rtype = data[pos:pos + 4]
        size, flags, form_id = struct.unpack_from("<III", data, pos + 4)
        if rtype == b"GRUP":
            if top is None:
                label = data[pos + 8:pos + 12]
                if tops is None or label in tops:
                    yield from walk(data, tops, pos + 24, pos + size, label)
            else:
                yield from walk(data, tops, pos + 24, pos + size, top)
            pos += max(size, 24)
            continue
        yield top, rtype, flags, form_id, pos + 24, size
        pos += 24 + size


def body_of(data, flags, offset, size):
    body = data[offset:offset + size]
    if flags & 0x00040000 and len(body) >= 4:
        try:
            return zlib.decompress(body[4:])
        except zlib.error:
            return b""
    return body


def fields(body):
    """Subrecord type -> tuple of its values, in the record's order."""
    out = defaultdict(list)
    for t, v in er.subrecords(body):
        out[t].append(bytes(v))
    return {t: tuple(v) for t, v in out.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--after", help="the active plugin the new one would load right after (default: last)")
    ap.add_argument("--in-place", action="store_true",
                    help="the plugin is already active in the profile: count it at its own place in the load order")
    ap.add_argument("--check-masters", action="store_true",
                    help="no overlap; check that every active plugin's masters are active and load before it")
    ap.add_argument("--out")
    ap.add_argument("plugin", nargs="?")
    a = ap.parse_args()
    if a.check_masters:
        return check_masters(a.mo2, a.profile)
    if not a.plugin:
        sys.exit("give the plugin file")

    new_path = Path(a.plugin)
    new_data = new_path.read_bytes()
    new_name = new_path.name.lower()
    masters = [m.lower() for m in er.header(new_data)]
    esm_flag = struct.unpack_from("<I", new_data, 8)[0] & 1
    plugins = er.active_plugins(a.mo2, a.profile)
    active = [p.lower() for p in plugins]
    place = len(plugins)
    if a.in_place:
        # final pass, Part A item 2 (2026-12-07): the plugin loads at its own index; the plugins before it are the
        # chain it overrides, the ones after it win over it. The plugin itself is left out of the holders below.
        if new_name not in active:
            sys.exit("--in-place: %s is not an active plugin of the profile" % new_path.name)
        place = active.index(new_name)
    elif a.after:
        if a.after.lower() not in active:
            sys.exit("--after: %s is not an active plugin of the profile" % a.after)
        place = active.index(a.after.lower()) + 1

    wanted = {}          # (master, object id) -> (type, flags, fields)
    tops = set()
    new_count = Counter()
    for top, rtype, flags, form_id, offset, size in walk(new_data):
        if rtype == b"TES4":
            continue
        mi = form_id >> 24
        if mi >= len(masters):
            new_count[rtype.decode("ascii", "replace")] += 1
            continue
        wanted[(masters[mi], form_id & 0xFFFFFF)] = (rtype, flags, fields(body_of(new_data, flags, offset, size)))
        tops.add(top)

    holders = defaultdict(list)   # key -> [(index, plugin, fields)]
    mods = er.mod_order(a.mo2, a.profile)
    not_found = []
    for index, name in enumerate(plugins):
        if name.lower() == new_name:
            continue
        path = er.find_plugin(a.mo2, mods, name)
        if path is None:
            not_found.append(name)
            continue
        data = path.read_bytes()
        pm = [m.lower() for m in er.header(data)]
        for top, rtype, flags, form_id, offset, size in walk(data, tops):
            if rtype == b"TES4":
                continue
            mi = form_id >> 24
            key = (pm[mi] if mi < len(pm) else name.lower(), form_id & 0xFFFFFF)
            if key in wanted:
                holders[key].append((index, name, fields(body_of(data, flags, offset, size))))

    print("plugin: %s (%s, %d bytes)" % (new_path.name, "ESM flag set" if esm_flag else "no ESM flag", len(new_data)))
    print("masters: %s" % (", ".join(er.header(new_data)) or "(none)"))
    missing = [m for m in masters if m not in active]
    print("masters not active in the profile: %s" % (", ".join(missing) or "none"))
    if a.in_place:
        print("place: its own, index %d of %d, after %s" % (place, len(plugins), plugins[place - 1]))
    elif place < len(plugins):
        print("place: after %s (index %d of %d)" % (plugins[place - 1], place - 1, len(plugins)))
    else:
        print("place: last, after %s" % plugins[-1])
    if not_found:
        print("active plugins whose file was not found: %s" % ", ".join(not_found))
    print("new records: %d %s" % (sum(new_count.values()),
                                  " ".join("%s %d" % kv for kv in sorted(new_count.items()))))

    by_type = Counter()
    no_holder = Counter()
    identical = Counter()
    deleted = Counter()
    loses_to = Counter()          # (type, plugin) -> records a later plugin wins
    kinds = Counter()             # (type, field, kind, origin plugin) -> records
    rec_kind = defaultdict(set)   # type -> set of keys with a "lost" or "both" field
    lines = []
    for key, (rtype, flags, mine) in sorted(wanted.items(), key=lambda kv: (kv[1][0], kv[0])):
        t = rtype.decode("ascii", "replace")
        by_type[t] += 1
        if flags & 0x20:
            deleted[t] += 1
        chain = holders.get(key, [])
        before = [h for h in chain if h[0] < place]
        after = [h for h in chain if h[0] >= place]
        if after:
            loses_to[(t, after[-1][1])] += 1
        if not before:
            no_holder[t] += 1
            continue
        winner = before[-1]
        edid = er.text(mine.get(b"EDID", (b"",))[0])
        differs = False
        for sub in sorted(set(mine) | set(winner[2])):
            value = mine.get(sub)
            if value == winner[2].get(sub):
                continue
            differs = True
            origin = next(h for h in before if h[2].get(sub) == winner[2].get(sub))
            if origin is before[0]:
                kind = "own"
            elif any(h[2].get(sub) == value for h in before[:-1]):
                kind = "lost"
            else:
                kind = "both"
            s = sub.decode("ascii", "replace")
            kinds[(t, s, kind, origin[1] if kind != "own" else "")] += 1
            if kind != "own":
                rec_kind[t].add(key)
            lines.append("%s\t%s:%06X\t%s\t%s\t%s\t%s\t%s" % (t, key[0], key[1], edid, s, kind,
                                                              origin[1] if kind != "own" else "", winner[1]))
        if not differs:
            identical[t] += 1

    print()
    print("overridden records: %d" % sum(by_type.values()))
    print("%-5s %7s %10s %10s %12s %8s" % ("type", "records", "identical", "no holder", "lost or both", "deleted"))
    for t, n in sorted(by_type.items(), key=lambda kv: -kv[1]):
        print("%-5s %7d %10d %10d %12d %8d" % (t, n, identical[t], no_holder[t], len(rec_kind[t]), deleted[t]))
    print()
    print("fields whose winner's change would be lost (type, field, kind, the plugin that made the change: records):")
    for (t, s, kind, origin), n in sorted(kinds.items(), key=lambda kv: (kv[0][0], -kv[1])):
        if kind != "own":
            print("  %-5s %-5s %-5s %-60s %5d" % (t, s, kind, origin, n))
    print()
    print("the plugin's own changes of a master's value (type, field: records):")
    own = Counter()
    for (t, s, kind, origin), n in kinds.items():
        if kind == "own":
            own[(t, s)] += n
    print("  " + ", ".join("%s %s %d" % (t, s, n) for (t, s), n in sorted(own.items(), key=lambda kv: -kv[1])))
    if loses_to:
        print()
        print("records a plugin after the place wins (type, plugin: records):")
        for (t, name), n in sorted(loses_to.items(), key=lambda kv: -kv[1]):
            print("  %-5s %-60s %5d" % (t, name, n))
    if a.out:
        head = "type\trecord\teditor ID\tfield\tkind\tchange of\twinner now\n"
        Path(a.out).write_text(head + "\n".join(lines) + "\n", "utf-8")
        print()
        print("%d lines written to %s" % (len(lines), a.out))


def check_masters(mo2, profile) -> int:
    """Every active plugin's masters must be active and load before it. Prints each fault; 0 when none."""
    plugins = er.active_plugins(mo2, profile)
    mods = er.mod_order(mo2, profile)
    seen, faults, missing = set(), [], []
    for name in plugins:
        path = er.find_plugin(mo2, mods, name)
        if path is None:
            missing.append(name)
        else:
            with open(path, "rb") as f:
                head = f.read(65536)
            for m in er.header(head):
                if m.lower() not in seen:
                    where = "not active" if m.lower() not in {p.lower() for p in plugins} else "active but after it"
                    faults.append("%s names master %s: %s" % (name, m, where))
        seen.add(name.lower())
    print("%d active plugins in %s; files not found: %s" % (len(plugins), profile, ", ".join(missing) or "none"))
    for f_ in faults:
        print("MASTER FAULT: " + f_)
    print("no master fault" if not faults else "%d master fault(s)" % len(faults))
    return 1 if faults or missing else 0


if __name__ == "__main__":
    sys.exit(main())
