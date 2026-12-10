"""Read-only lister of changed-form records in a Fallout: New Vegas save (.fos).

Usage:
    python tools/fos_records.py <save.fos> [--tsv out.tsv] [--quiet]

Prints one line per changed-form record in file order:
    index (0-based), file offset (hex), form ID (8 hex digits), type number
    with a name for the reference kinds, change flags (hex), version, data length.

Layout as read from FNV saves (checked against real saves, 2026-12-06):
    "FO3SAVEGAME", u32 header size, header (fields separated by '|'),
    screenshot width*height*3 bytes, u8 form version, u32 plugin info size,
    u8 plugin count, '|', plugins (u16 len, '|', name, '|'),
    file location table (u32 each, no separators):
        formIdArrayOffset, unknownTableOffset, globalData1Offset,
        changedFormsOffset, globalData2Offset, globalData1Count,
        globalData2Count, changedFormCount,
    changed forms: ref ID (3 bytes, big-endian), u32 flags, u8 type
        (low 6 bits type, top 2 bits length size: 0 u8, 1 u16, 2 u32),
        u8 version, length, data. No '|' between these header fields.
    form ID array at formIdArrayOffset: u32 count, u32 form IDs.
Ref ID: top 2 bits of the first byte: 0 index into the form ID array
(1-based: index 0 is form ID 0, index i is the array's entry i - 1),
1 FalloutNV.esm form (00xxxxxx), 2 created form (FFxxxxxx).
The index base was read in the engine on 2026-12-07 (0x846C50 gives form
ID 0 the index 0, 0x846E70 numbers the file's entries from 1). Until then
this tool read it 0-based, so every form ID it printed for an index ref ID
was the array's next entry (docs/feature-plan.md, F7, "The load crash,
sitting 6 read").
The file is only read, never written.
"""
import argparse
import struct
import sys

REF_KINDS = {0: "REFR", 1: "ACHR", 2: "ACRE", 3: "PMIS", 4: "PGRE", 5: "PBEA", 6: "PFLA"}
SEP = 0x7C


class Reader:
    def __init__(self, data, pos=0):
        self.d = data
        self.p = pos

    def u8(self):
        v = self.d[self.p]
        self.p += 1
        return v

    def u16(self):
        v = struct.unpack_from("<H", self.d, self.p)[0]
        self.p += 2
        return v

    def u32(self):
        v = struct.unpack_from("<I", self.d, self.p)[0]
        self.p += 4
        return v

    def sep(self):
        if self.d[self.p] != SEP:
            raise ValueError("expected '|' at 0x%X, found 0x%02X" % (self.p, self.d[self.p]))
        self.p += 1

    def bstr(self):
        n = self.u16()
        self.sep()
        s = self.d[self.p:self.p + n].decode("cp1252", "replace")
        self.p += n
        self.sep()
        return s


def parse(data):
    if data[:11] != b"FO3SAVEGAME":
        raise ValueError("not a FO3/FNV save")
    r = Reader(data, 11)
    header_size = r.u32()
    h = Reader(data, r.p)
    info = {"header_size": header_size}
    info["save_version"] = h.u32(); h.sep()
    h.p += 64; h.sep()  # language field (FNV only)
    info["width"] = h.u32(); h.sep()
    info["height"] = h.u32(); h.sep()
    info["save_number"] = h.u32(); h.sep()
    info["player"] = h.bstr()
    info["karma"] = h.bstr()
    info["level"] = h.u32(); h.sep()
    info["location"] = h.bstr()
    info["playtime"] = h.bstr()
    r.p += header_size
    r.p += info["width"] * info["height"] * 3  # screenshot
    info["form_version"] = r.u8()
    plugin_info_size = r.u32()
    plugins_end = r.p + plugin_info_size
    count = r.u8()
    r.sep()
    plugins = [r.bstr() for _ in range(count)]
    if r.p != plugins_end:
        raise ValueError("plugin list ends at 0x%X, size says 0x%X" % (r.p, plugins_end))
    info["plugins"] = plugins
    loc = {}
    for name in ("formid_array_offset", "unknown_table_offset", "global1_offset",
                 "changed_forms_offset", "global2_offset", "global1_count",
                 "global2_count", "changed_form_count"):
        loc[name] = r.u32()
    info["loc"] = loc

    # Form ID array.
    fa = Reader(data, loc["formid_array_offset"])
    n = fa.u32()
    formids = list(struct.unpack_from("<%dI" % n, data, fa.p))
    info["formid_array_count"] = n

    def resolve(b0, b1, b2):
        kind = b0 >> 6
        val = ((b0 & 0x3F) << 16) | (b1 << 8) | b2
        if kind == 0:
            if val == 0:
                return 0
            return formids[val - 1] if val <= n else None
        if kind == 1:
            return val
        if kind == 2:
            return 0xFF000000 | val
        return None

    records = []
    r.p = loc["changed_forms_offset"]
    for i in range(loc["changed_form_count"]):
        off = r.p
        b0, b1, b2 = data[r.p], data[r.p + 1], data[r.p + 2]
        r.p += 3
        flags = r.u32()
        tbyte = r.u8()
        version = r.u8()
        lsize = tbyte >> 6
        if lsize == 0:
            length = r.u8()
        elif lsize == 1:
            length = r.u16()
        elif lsize == 2:
            length = r.u32()
        else:
            raise ValueError("record %d at 0x%X: bad length size bits" % (i, off))
        r.p += length
        records.append({
            "index": i, "offset": off, "refid": (b0 << 16) | (b1 << 8) | b2,
            "formid": resolve(b0, b1, b2), "type": tbyte & 0x3F,
            "flags": flags, "version": version, "length": length,
        })
    info["walk_end"] = r.p
    return info, records


def fmt_id(v):
    return "????????" if v is None else "%08X" % v


def type_name(t):
    return REF_KINDS.get(t, str(t))


def main():
    ap = argparse.ArgumentParser(description="List changed-form records of an FNV save.")
    ap.add_argument("save")
    ap.add_argument("--tsv")
    ap.add_argument("--quiet", action="store_true", help="print only the summary")
    a = ap.parse_args()
    with open(a.save, "rb") as f:
        data = f.read()
    info, recs = parse(data)
    loc = info["loc"]
    # Summary goes to stderr so stdout stays one line per record.
    e = sys.stderr
    print("player=%s level=%d location=%s playtime=%s form_version=%d plugins=%d"
          % (info["player"], info["level"], info["location"], info["playtime"],
             info["form_version"], len(info["plugins"])), file=e)
    print("changed forms: offset 0x%X count %d; walk ends 0x%X; next table (global data 2) 0x%X; "
          "form ID array 0x%X count %d" % (loc["changed_forms_offset"], loc["changed_form_count"],
                                           info["walk_end"], loc["global2_offset"],
                                           loc["formid_array_offset"], info["formid_array_count"]),
          file=e)
    rows = []
    for x in recs:
        rows.append([str(x["index"]), "0x%X" % x["offset"], fmt_id(x["formid"]),
                     str(x["type"]), type_name(x["type"]), "0x%08X" % x["flags"],
                     str(x["version"]), str(x["length"])])
    if not a.quiet:
        out = sys.stdout
        for row in rows:
            out.write("\t".join(row) + "\n")
    if a.tsv:
        with open(a.tsv, "w", newline="\n") as f:
            f.write("index\toffset\tformid\ttype\ttype_name\tflags\tversion\tlength\n")
            for row in rows:
                f.write("\t".join(row) + "\n")


if __name__ == "__main__":
    main()
