r"""Read NVCombat_probe.log, the records of version 36's load watch (plugin/src/probe.h), and name the case of the
sitting's step 4a (docs/feature-plan.md, F7, "The load crash, sitting 4").

    python tools/probe_log.py <NVCombat_probe.log> [--pid N] [--form HEX --eip HEX --index N --count N] [--full]

--pid   the game process to read (default: the process of the file's last record)
--form  the form address the load faulted at, from Windows' dump (tools/mdmp_loadframe.py, "the form ..."), for a
        crash the probe has no fault record of; it needs --eip (the exception's address), --index and --count (the
        load frame's index and number of buffers) from the same dump, so that the fault's kind can be told
--full  every hit of the faulting address with its 96 stack words and its frames

For each arming of the process: the slots (armed or why not), the threads, the self test, the hits (seq, ms, thread,
slot, value before -> after, eip and its module, the first frames), the dump, the faults (address, eip, the load's
frame) and the disarming. Then, for the newest arming, the case.

The cases W1 to W3 are for one fault only: the call at 0x84893A in the load's second pass, through a reference's
vtable pointer lowered by one (docs/feature-plan.md, F7, "The load crash, both lines read", item 1, and "sitting 3 read", item 1).
That fault comes while the second pass is still running, so the load frame's index is below its count, and its eip
is heap data run as code or the pass's own code, never the heap allocator. The arming's first fault record decides
(the later ones follow from it). Sitting 4 (2026-12-07) faulted at 0x00AA939F in the allocator with index 11,975
of 11,975; the frame's form was then only what the last record left there, and this tool printed W2 for it
("sitting 4 read", items 1 and 8). Now such a fault gives "not the call at 0x84893A" and no W case.
For the call's fault:
  W1  the form address is an armed slot's address, and a hit of that slot left a value that is not a multiple of 4:
      the writer is caught (the hit is printed in full);
  W2  the form address is not an armed slot's address: sAddr1 gets it for the next run;
  W3  the address was armed and no hit of it left such a value;
  or "no form address" when neither a fault record nor --form gives one.
Standard library only.
"""
import json
import sys


def opt(args, flag, cast=None):
    if flag in args:
        i = args.index(flag)
        v = args[i + 1]
        del args[i:i + 2]
        return cast(v) if cast else v
    return None


def hexint(s):
    return int(s, 16)


# the heap functions of sitting 4's fault (docs/feature-plan.md, F7, "sitting 4 read", item 2): 0xAA3F90 called
# 0xAA7B33's function, which called 0xAA8F50 (fault at 0xAA939F); the second fault came at 0xAAA205
ALLOC_LO, ALLOC_HI = 0x00AA3F90, 0x00AAA300


def call_fault(eip, index, count):
    """(is it the call at 0x84893A's fault, why) for a fault's eip and its load frame's index and count."""
    if index is None or count is None:
        return False, "the load frame's index or count was not read"
    if index >= count:
        return False, "the load frame's index %d is not below its count %d: the second pass was over" % (index, count)
    if ALLOC_LO <= eip < ALLOC_HI:
        return False, "eip %08X is in the heap allocator (%08X to %08X)" % (eip, ALLOC_LO, ALLOC_HI)
    return True, "index %d of %d, eip %08X outside the allocator" % (index, count, eip)


def h(v):
    return "%08X" % v if isinstance(v, int) else str(v)


def main():
    args = sys.argv[1:]
    full = "--full" in args
    if full:
        args.remove("--full")
    pid = opt(args, "--pid", int)
    form_arg = opt(args, "--form", hexint)
    eip_arg = opt(args, "--eip", hexint)
    index_arg = opt(args, "--index", int)
    count_arg = opt(args, "--count", int)
    if len(args) != 1:
        raise SystemExit(__doc__)
    if form_arg is not None and None in (eip_arg, index_arg, count_arg):
        raise SystemExit("--form needs --eip, --index and --count from the same dump (tools/mdmp_loadframe.py)")
    recs = []
    with open(args[0], encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                recs.append(json.loads(line))
            except ValueError:
                print("line %d is not a whole record (cut by the crash?): %s" % (n, line[:120]))
    if not recs:
        print("no records")
        return 1
    if pid is None:
        pid = recs[-1]["pid"]
    pids = sorted({r["pid"] for r in recs}, key=lambda p: [i for i, r in enumerate(recs) if r["pid"] == p][0])
    print("processes in the file, in order: %s; reading %d" % (" ".join(str(p) for p in pids), pid))
    recs = [r for r in recs if r["pid"] == pid]
    armings = []
    for r in recs:
        if r["arming"] not in armings:
            armings.append(r["arming"])
    slots_of = {}
    for a in armings:
        rs = [r for r in recs if r["arming"] == a]
        print("\n===== arming %d" % a)
        for r in rs:
            k = r["rec"]
            if k == "arm":
                print("%s arm (%s): threads %d seen, %d set, %d failed (%d had DR7 before); %d modules; dump thread %s, "
                      "dbghelp %s" % (r["clock"], r["why"], r["threads_seen"], r["threads_set"], r["threads_failed"],
                                      r["threads_with_dr7_before"], r["modules"], r["dump_thread"], r["dbghelp"]))
                slots_of[a] = r["slots"]
                for s in r["slots"]:
                    if s["armed"]:
                        print("  slot %d %s at %s: armed; first dwords %s" % (s["slot"], s["what"], s["addr"],
                                                                         " ".join(s["bytes"].split()[:4])))
                    else:
                        print("  slot %d %s: not armed (%s)" % (s["slot"], s["what"], s.get("why")))
            elif k == "selftest":
                print("%s %s (hits from the arming thread %d)" % (r["clock"], r["text"], r["hits_from_this_thread"]))
            elif k == "hit":
                fr = " < ".join(r["frames"][:4])
                print("  hit %d at %d ms, thread %d, slot %d %s: %s -> %s; eip %s (%s); frames %s" % (
                    r["seq"], r["ms"], r["tid"], r["slot"], r["addr"], r["before"], r["value"], r["eip"], r["eip_in"], fr))
            elif k == "dump":
                print("%s dump after hit %d: %s, %s (error %d, %d ms)" % (r["clock"], r["seq"], r["path"],
                                                                         "written" if r["ok"] else "NOT written",
                                                                         r["error"], r["ms_taken"]))
            elif k == "fault":
                lf = r.get("load_frame")
                where = ("load frame %s (by %s): index %s of %s, form ID %s, type %s, the form %s" % (
                    lf["frame"], lf["how"], lf["index"], lf["count"], lf["form_id"], lf["type"], lf["form"])
                    if lf else "no load frame")
                print("%s fault %d at %d ms, thread %d: %s at %s, parameters %s; eip %s (%s); %s" % (
                    r["clock"], r["n"], r["ms"], r["tid"], r["code"], r["address"], " ".join(r["params"]), r["eip"],
                    r["eip_in"], where))
            elif k == "disarm":
                print("%s disarmed (%s): threads %d cleared, %d failed; hits per slot %s; %d faults; values %s" % (
                    r["clock"], r["why"], r["threads_cleared"], r["threads_failed"], r["hits"], r["faults"], r["values"]))
        if not any(r["rec"] == "disarm" for r in rs):
            print("(no disarm record: the game ended in this arming)")

    a = armings[-1]
    rs = [r for r in recs if r["arming"] == a]
    print("\n===== the case, arming %d" % a)
    form = form_arg
    src = "--form (Windows' dump)"
    if form is not None:
        is_call, why = call_fault(eip_arg, index_arg, count_arg)
    else:
        first = next((r for r in rs if r["rec"] == "fault"), None)
        if first is None:
            print("no form address: no fault record; read Windows' dump with tools/mdmp_loadframe.py and give its "
                  "form with --form, --eip, --index and --count")
            return 0
        lf = first.get("load_frame") or {}
        if not lf.get("form"):
            print("no form address: the first fault record (%d, eip %s) has no load frame with a form" % (
                first["n"], first["eip"]))
            return 0
        form = int(lf["form"], 16)
        src = "the first fault record %d's load frame" % first["n"]
        is_call, why = call_fault(int(first["eip"], 16), lf.get("index"), lf.get("count"))
    if not is_call:
        print("not the call at 0x84893A: %s. No W case; the frame's form %08X (from %s) is not the fault's object" % (
            why, form, src))
        return 0
    print("the call at 0x84893A: %s" % why)
    armed = {int(s["addr"], 16): s["slot"] for s in slots_of.get(a, []) if s["armed"] and s["slot"] < 3}
    print("the form address %08X (from %s); armed slots 0 to 2: %s" % (
        form, src, ", ".join("%d at %08X" % (s, ad) for ad, s in sorted(armed.items(), key=lambda x: x[1])) or "none"))
    if form not in armed:
        print("W2: %08X is not an armed address; sAddr1 gets it for the next run" % form)
        return 0
    hits = [r for r in rs if r["rec"] == "hit" and int(r["addr"], 16) == form]
    for r in hits:
        print("  hit %d at %d ms, thread %d: %s -> %s; eip %s (%s); bytes before eip %s" % (
            r["seq"], r["ms"], r["tid"], r["before"], r["value"], r["eip"], r["eip_in"], r["bytes_before_eip"]))
        if full:
            print("    regs", " ".join("%s %s" % kv for kv in r["regs"].items()))
            print("    stack at %s: %s" % (r["stack_at"], " | ".join(r["stack"])))
            print("    frames:", " < ".join(r["frames"]))
    bad = [r for r in hits if r["value"] and int(r["value"], 16) % 4]
    if bad:
        r = bad[0]
        print("W1: the writer is caught: hit %d, thread %d, %s -> %s, eip %s (%s)" % (
            r["seq"], r["tid"], r["before"], r["value"], r["eip"], r["eip_in"]))
        print("  bytes before eip %s; at eip %s" % (r["bytes_before_eip"], r["bytes_at_eip"]))
        print("  regs", " ".join("%s %s" % kv for kv in r["regs"].items()))
        print("  stack words in a module:", " | ".join(w for w in r["stack"] if " " in w))
        print("  frames:", " < ".join(r["frames"]))
    else:
        print("W3: %08X was armed and no hit of it left a value that is not a multiple of 4 (%d hits of it)" % (
            form, len(hits)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
