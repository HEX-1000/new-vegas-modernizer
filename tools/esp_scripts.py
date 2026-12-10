"""Dump the script sources (SCPT records, SCTX field) of a Fallout: New Vegas plugin.

Usage:
    python tools/esp_scripts.py <plugin.esp> [out_dir]
    python tools/esp_scripts.py <plugin.esp> --list
    python tools/esp_scripts.py <plugin.esp> --gmst

Without out_dir the sources are printed. With out_dir each script is written to
<out_dir>/<EditorID>.txt. --list prints editor IDs and sizes only. --gmst prints the plugin's
game setting records (GMST: editor ID and value).

Reads the file only; needs no packages.
"""
import struct
import sys
import zlib
from pathlib import Path


def records(data, start=0, end=None):
    """Yield (type, flags, form_id, payload) for every record, descending into groups."""
    end = len(data) if end is None else end
    pos = start
    while pos + 24 <= end:
        rtype = data[pos:pos + 4]
        size, flags, form_id = struct.unpack_from("<III", data, pos + 4)
        if rtype == b"GRUP":
            # For a group, "size" covers the 24-byte header too.
            yield from records(data, pos + 24, pos + size)
            pos += size
            continue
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


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if not args:
        print(__doc__)
        return 2
    data = Path(args[0]).read_bytes()
    out_dir = Path(args[1]) if len(args) > 1 else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    if "--gmst" in flags:
        for rtype, _f, form_id, body in records(data):
            if rtype != b"GMST":
                continue
            edid, value = "", None
            for stype, sdata in subrecords(body):
                if stype == b"EDID":
                    edid = text(sdata)
                elif stype == b"DATA":
                    if edid[:1] == "f" and len(sdata) == 4:
                        value = struct.unpack("<f", sdata)[0]
                    elif edid[:1] in "ib" and len(sdata) == 4:
                        value = struct.unpack("<i", sdata)[0]
                    else:
                        value = text(sdata)
            print(f"{form_id:08X} {edid} = {value}")
        return 0

    count = 0
    for rtype, _f, form_id, body in records(data):
        if rtype != b"SCPT":
            continue
        edid, source = "", ""
        for stype, sdata in subrecords(body):
            if stype == b"EDID":
                edid = text(sdata)
            elif stype == b"SCTX":
                source = sdata.decode("cp1252", "replace")
        count += 1
        if "--list" in flags:
            print(f"{form_id:08X} {edid} ({len(source)} chars, {source.count(chr(10)) + 1} lines)")
        elif out_dir:
            (out_dir / f"{edid or f'{form_id:08X}'}.txt").write_text(source, encoding="utf-8", newline="\n")
        else:
            print(f";===== {form_id:08X} {edid} =====")
            print(source)
    if out_dir:
        print(f"{count} scripts written to {out_dir}")
    elif "--list" in flags:
        print(f"{count} scripts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
