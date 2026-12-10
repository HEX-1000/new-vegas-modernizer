r"""Read a watch's hits.jsonl (tools/fnv_watch.py) and print where the load's fault was.

    python tools/fnv_watch_fault.py <folder>\hits.jsonl

docs/feature-plan.md, F7, "The load crash, sitting 2", step 5. Standard library only; the file is only read.

Line 1: the number of hit records, and of the last record that is not a hit (a fault or a second chance): its kind,
        eip, ecx and the watched dword's value at that moment.
Line 2: the address of the form whose call faulted. The game's load (0x847DF0) calls the form's vtable +0xF0 at
        0x84893A, so the return address 0084893C lies at or near the top of the stack, and the form's pointer is
        the load's [ebp-0x3F4], 0x34 stack words above that return address (read in the exe's image, 2026-12-07;
        the crash logs of 2026-12-06 have 2627B138 there). ecx holds the same pointer at the call, but the heap
        bytes that run after it can change ecx (the 2026-12-07 log), so the stack word is the one to use.
"""
import json
import sys

RETURN_ADDRESS = "0084893C"
FORM_ABOVE = 0x34


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        records = [json.loads(line) for line in f if line.strip()]
    others = [r for r in records if r.get("kind") != "hit"]
    last: dict = others[-1] if others else {"kind": "none"}
    regs: dict = last.get("registers", {})
    print("hits %d | last other record: %s eip %s ecx %s watched dword now %s" % (
        len(records) - len(others), last["kind"], regs.get("eip"), regs.get("ecx"), last.get("value")))
    stack: dict = {w["i"]: w["value"] for w in last.get("stack", [])}
    at = [i for i in sorted(stack) if stack[i] == RETURN_ADDRESS]
    if not at:
        print("%s is not among the stack words" % RETURN_ADDRESS)
        return 1
    print("%s at stack index %d -> faulting form at %s" % (
        RETURN_ADDRESS, at[0], stack.get(at[0] + FORM_ABOVE, "beyond the recorded words")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
