"""Read records of a Fallout: New Vegas plugin, or find which plugins of an MO2 profile hold a record.

Usage:
    python tools/esp_records.py list <plugin> [TYPE]
        every record: type, form ID, flags, editor ID (only one type when TYPE is given)
    python tools/esp_records.py rec <plugin> <formid-hex | EditorID>
        the record's fields: name, size, and the value as text or hex
    python tools/esp_records.py who --mo2 <instance dir> --profile <name> <TYPE> <formid-hex>
        the active plugins that hold the record, in load order, with the editor ID and the model fields.
        The form ID is the one FalloutNV.esm gives (master index 00).

Reads files only; needs no packages. A plugin is looked up in the profile's enabled mods (the mod nearest the
top of modlist.txt wins) and then in the game's Data folder.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path


def header(data):
    """Return the TES4 record's masters."""
    size = struct.unpack_from("<I", data, 4)[0]
    body = data[24:24 + size]
    return [text(v) for t, v in subrecords(body) if t == b"MAST"]


def records(data, start=0, end=None, want=None):
    """Yield (type, flags, form_id, payload). With `want`, top-level groups of other types are skipped."""
    end = len(data) if end is None else end
    pos = start
    while pos + 24 <= end:
        rtype = data[pos:pos + 4]
        size, flags, form_id = struct.unpack_from("<III", data, pos + 4)
        if rtype == b"GRUP":
            label = data[pos + 8:pos + 12]
            gtype = struct.unpack_from("<I", data, pos + 12)[0]
            if want is None or gtype != 0 or label == want:
                yield from records(data, pos + 24, pos + size, want)
            pos += size
            continue
        if want is None or rtype == want:
            body = data[pos + 24:pos + 24 + size]
            if flags & 0x00040000 and len(body) >= 4:
                try:
                    body = zlib.decompress(body[4:])
                except zlib.error:
                    body = b""
            yield rtype, flags, form_id, body
        pos += 24 + size


def subrecords(body):
    pos = 0
    big = None
    while pos + 6 <= len(body):
        stype = body[pos:pos + 4]
        size = struct.unpack_from("<H", body, pos + 4)[0]
        pos += 6
        if stype == b"XXXX":
            big = struct.unpack_from("<I", body, pos)[0]
            pos += size
            continue
        if big is not None:
            size, big = big, None
        yield stype, body[pos:pos + size]
        pos += size


def text(raw):
    return raw.split(b"\0", 1)[0].decode("cp1252", "replace")


def edid(body):
    for t, v in subrecords(body):
        if t == b"EDID":
            return text(v)
    return ""


def show(value):
    """A field as text when it is a zero-ended printable string, else as hex."""
    if len(value) > 1 and value[-1] == 0 and all(32 <= c < 127 for c in value[:-1]):
        return '"%s"' % value[:-1].decode("cp1252")
    if len(value) <= 64:
        return value.hex(" ")
    return value[:64].hex(" ") + " ... (%d bytes)" % len(value)


def mod_order(mo2, profile):
    """Enabled mods of the profile, highest priority first."""
    lines = (Path(mo2) / "profiles" / profile / "modlist.txt").read_text("utf-8", "replace").splitlines()
    return [ln[1:] for ln in lines if ln.startswith("+")]


def active_plugins(mo2, profile):
    lines = (Path(mo2) / "profiles" / profile / "plugins.txt").read_text("utf-8", "replace").splitlines()
    return [ln.lstrip("*").strip() for ln in lines if ln.strip() and not ln.startswith("#")]


def find_plugin(mo2, mods, name):
    for mod in mods:
        p = Path(mo2) / "mods" / mod / name
        if p.is_file():
            return p
    for data in (Path(mo2) / "[NoDelete] Stock New Vegas" / "Data", Path(mo2) / "Stock Game" / "Data"):
        p = data / name
        if p.is_file():
            return p
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("list")
    p.add_argument("plugin")
    p.add_argument("type", nargs="?")
    p = sub.add_parser("rec")
    p.add_argument("plugin")
    p.add_argument("record")
    p = sub.add_parser("who")
    p.add_argument("--mo2", required=True)
    p.add_argument("--profile", required=True)
    p.add_argument("type")
    p.add_argument("formid")
    a = ap.parse_args()

    if a.cmd == "list":
        data = Path(a.plugin).read_bytes()
        print("masters:", ", ".join(header(data)) or "(none)")
        want = a.type.encode() if a.type else None
        for rtype, flags, form_id, body in records(data, want=want):
            if rtype == b"TES4":
                continue
            print("%s %08X flags %08X %s" % (rtype.decode(), form_id, flags, edid(body)))
        return

    if a.cmd == "rec":
        data = Path(a.plugin).read_bytes()
        try:
            want_id = int(a.record, 16)
        except ValueError:
            want_id = None
        for rtype, flags, form_id, body in records(data):
            if rtype == b"TES4":
                continue
            if (want_id is not None and form_id == want_id) or (want_id is None and edid(body) == a.record):
                print("%s %08X flags %08X, %d bytes" % (rtype.decode(), form_id, flags, len(body)))
                for t, v in subrecords(body):
                    print("  %s %4d  %s" % (t.decode("ascii", "replace"), len(v), show(v)))
                return
        sys.exit("record not found")

    if a.cmd == "who":
        mods = mod_order(a.mo2, a.profile)
        want = a.type.encode()
        want_id = int(a.formid, 16)
        for index, name in enumerate(active_plugins(a.mo2, a.profile)):
            path = find_plugin(a.mo2, mods, name)
            if path is None:
                print("%3d %s: file not found" % (index, name))
                continue
            data = path.read_bytes()
            masters = header(data)
            if not masters and name.lower() != "falloutnv.esm":
                continue
            if masters and masters[0].lower() != "falloutnv.esm":
                continue
            for rtype, flags, form_id, body in records(data, want=want):
                if form_id != want_id:
                    continue
                fields = ["%s=%s" % (t.decode(), show(v)) for t, v in subrecords(body)
                          if t in (b"MODL", b"MOD2", b"MOD3", b"MOD4", b"BMDT", b"SCRI")]
                print("%3d %s (%s): %s %s" % (index, name, path.parent.name, edid(body), " ".join(fields)))


if __name__ == "__main__":
    main()
