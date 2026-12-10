"""Walk each high-process actor's list at HighProcess +0x264 in the running game and report entries that are not
form pointers. Read-only: the tool opens the game with PROCESS_VM_READ and writes nothing into it.

    python tools/fnv_proc264.py once [--out FILE.jsonl] [--label TEXT] [--all]

`once` reads one pass and prints a summary: actors in the engine's map, how many have a high process, how many
list entries they hold, and every entry that is not a form pointer (with the actor, his base, his cell, the value,
and whether the value is the ref id of a loaded reference). --all also prints each actor's entries. --out appends
one JSON line per pass (time, label, counts, the bad entries), for a step's records.

Why (docs/feature-plan.md, F3, "Step 7, crash 1, read", item 5): the save crashed twice in 0x865DF0, which reads
+0xC of each form pointer in this list (HighProcess's save, vtable 0x01087864 +0x54C, 0x8FC4F0; the walk at
0x8FCC3D to 0x8FCC68). Both "pointers" were FalloutNV.esm ref ids of creatures (0x0015982B, 0x00159851): the load
(+0x554, 0x8FCE90) reads ids into the list and the process's +0x55C (0x8FDBD0, called from Actor::InitLoadGame
0x932B70) looks each up and puts the reference in its place, or drops it. An id left in the list means that
second step did not run for that actor. Run after CONTINUE and after each load: a bad entry here is a save crash
waiting for the next save.

Addresses, read from the game's image on 2026-12-02 (FalloutNV.exe 1.4.0.525):
    [0x011C95C8] + 0x78   the engine's map of references the flight place's ally search walks (0x99EC7F:
                          0x461110 gives +0x78, 0x4B9BA0 the first bucket, 0x6B7F20 the next node). Map: bucket
                          count +4, bucket array +8; node: next +0, key +4, the reference +8.
    ref + 0x08            flags; 0x820 (deleted or disabled) is skipped by the ally search (0x437B90)
    ref + 0x00            vtable: Character 0x01086A6C, Creature 0x010870AC, PlayerCharacter 0x0108AA3C
    ref + 0x0C            the ref id; + 0x20 the base form; + 0x40 the parent cell
    actor + 0x68          the process; HighProcess's vtable is 0x01087864
    process + 0x264       the list's first node (0 for an empty list); node: the form +0, next +4
                          (0x6815C0 returns the node, 0x726070 its +4)
A form pointer is taken as good when it can be read and its first dword (the vtable) lies in the image's data,
0x01000000 to 0x01300000.
"""
import ctypes
import ctypes.wintypes as wt
import json
import struct
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fnv_mem import find_pid  # noqa: E402

REF_MAP_HOLDER = 0x011C95C8
REF_MAP_OFFSET = 0x78
FLAGS_SKIPPED = 0x820
VTBL_ACTORS = {0x01086A6C: "Character", 0x010870AC: "Creature", 0x0108AA3C: "PlayerCharacter"}
VTBL_HIGH_PROCESS = 0x01087864
PROCESS_LIST = 0x264
VTABLE_LOW, VTABLE_HIGH = 0x01000000, 0x01300000
MAX_BUCKETS = 1 << 20
MAX_NODES = 4096            # per list, against a loop in a damaged list

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = wt.HANDLE
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                  ctypes.POINTER(ctypes.c_size_t)]


class Game:
    def __init__(self):
        pid = find_pid("FalloutNV.exe")
        if not pid:
            raise SystemExit("FalloutNV.exe is not running")
        # PROCESS_VM_READ | PROCESS_QUERY_LIMITED_INFORMATION
        self.h = k32.OpenProcess(0x0010 | 0x1000, False, pid)
        if not self.h:
            raise SystemExit("OpenProcess failed: error %d" % ctypes.get_last_error())
        self.pid = pid

    def read(self, addr, size):
        if not addr:
            return None
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t(0)
        if not k32.ReadProcessMemory(self.h, ctypes.c_void_p(addr), buf, size, ctypes.byref(got)) or got.value != size:
            return None
        return buf.raw

    def u32(self, addr):
        b = self.read(addr, 4)
        return struct.unpack("<I", b)[0] if b else None


def form_id(game, form):
    return game.u32(form + 0x0C) if form else None


def is_form(game, value):
    """True when `value` reads as a form: its vtable lies in the image's data."""
    vt = game.u32(value)
    return vt is not None and VTABLE_LOW <= vt < VTABLE_HIGH


def refs(game):
    """(ref, key) for every node of the map; raises SystemExit when the map cannot be read."""
    holder = game.u32(REF_MAP_HOLDER)
    if not holder:
        raise SystemExit("the map's holder (0x%08X) is 0 or unreadable: the game is not in the world yet" % REF_MAP_HOLDER)
    head = game.read(holder + REF_MAP_OFFSET, 0x10)
    if not head:
        raise SystemExit("the map at %08X cannot be read" % (holder + REF_MAP_OFFSET))
    buckets, array = struct.unpack_from("<II", head, 4)
    if not array or not 0 < buckets <= MAX_BUCKETS:
        raise SystemExit("the map at %08X looks wrong: %d buckets at %08X" % (holder + REF_MAP_OFFSET, buckets, array))
    raw = game.read(array, 4 * buckets)
    if not raw:
        raise SystemExit("the map's %d buckets at %08X cannot be read" % (buckets, array))
    out = []
    for first in struct.unpack("<%dI" % buckets, raw):
        node, seen = first, 0
        while node and seen < MAX_NODES:
            b = game.read(node, 12)
            if not b:
                break
            nxt, key, ref = struct.unpack("<III", b)
            if ref:
                out.append((ref, key))
            node, seen = nxt, seen + 1
    return out


def walk_list(game, first):
    """The list's values in order, and whether the walk ended cleanly."""
    values, node, seen = [], first, 0
    while node and seen < MAX_NODES:
        b = game.read(node, 8)
        if not b:
            return values, False
        value, nxt = struct.unpack("<II", b)
        values.append(value)
        node, seen = nxt, seen + 1
    return values, not node


def probe(game, show_all):
    pairs = refs(game)
    by_id = {}
    keys_match = 0
    actors = []
    for ref, key in pairs:
        rid = form_id(game, ref)
        if rid is None:
            continue
        by_id[rid] = ref
        keys_match += key == rid
        vt = game.u32(ref)
        if vt in VTBL_ACTORS:
            actors.append((ref, rid, vt))
    high, entries, bad, broken, skipped = 0, 0, [], 0, 0
    lines = []
    for ref, rid, vt in actors:
        flags = game.u32(ref + 0x08) or 0
        if flags & FLAGS_SKIPPED:
            skipped += 1
        process = game.u32(ref + 0x68)
        if not process or game.u32(process) != VTBL_HIGH_PROCESS:
            continue
        high += 1
        first = game.u32(process + PROCESS_LIST)
        values, clean = walk_list(game, first)
        broken += not clean
        entries += len(values)
        base = game.u32(ref + 0x20)
        cell = game.u32(ref + 0x40)
        who = "%08X (%s, base %08X, cell %08X, flags %08X)" % (rid, VTBL_ACTORS[vt], form_id(game, base) or 0,
                                                               form_id(game, cell) or 0, flags)
        shown = []
        for i, value in enumerate(values):
            if not value:
                shown.append("0")
                continue
            if is_form(game, value):
                shown.append("%08X->%08X" % (value, form_id(game, value) or 0))
                continue
            known = by_id.get(value)
            bad.append({"actor": "%08X" % rid, "kind": VTBL_ACTORS[vt], "base": "%08X" % (form_id(game, base) or 0),
                        "cell": "%08X" % (form_id(game, cell) or 0), "flags": "%08X" % flags, "index": i,
                        "value": "%08X" % value, "loaded_ref_at": "%08X" % known if known else None})
            shown.append("%08X NOT A FORM%s" % (value, " (the ref id of a loaded reference)" if known else ""))
        if show_all or any("NOT A FORM" in s for s in shown):
            lines.append("%s: %d entries%s: %s" % (who, len(values), "" if clean else " (the walk stopped early)",
                                                   ", ".join(shown) if shown else "-"))
    summary = {"refs": len(pairs), "keys_are_ref_ids": keys_match, "actors": len(actors), "deleted_or_disabled": skipped,
               "high_process": high, "entries": entries, "walks_stopped_early": broken, "bad": bad}
    return summary, lines


def main():
    a = sys.argv[1:]
    if not a or a[0] != "once":
        raise SystemExit(__doc__)
    out = Path(a[a.index("--out") + 1]) if "--out" in a else None
    label = a[a.index("--label") + 1] if "--label" in a else ""
    game = Game()
    t = time.time()
    summary, lines = probe(game, "--all" in a)
    for line in lines:
        print(line)
    print("%d references in the map (%d keyed by their ref id), %d actors (%d deleted or disabled), %d with a high "
          "process, %d list entries, %d walks stopped early; %d entries are NOT forms" % (
              summary["refs"], summary["keys_are_ref_ids"], summary["actors"], summary["deleted_or_disabled"],
              summary["high_process"], summary["entries"], summary["walks_stopped_early"], len(summary["bad"])))
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        row = {"time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t)), "label": label}
        row.update(summary)
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row) + "\n")


if __name__ == "__main__":
    main()
