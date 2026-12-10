"""Bisect why xNVSE fails to precompile MU\\AMBalance.txt (2026-12-09).

Writes test UDFs built from the same lines as make_balance.py into
out_tests/NVSE/user_defined_functions/MUTest/. Nothing calls them: xNVSE precompiles every file in
user_defined_functions at startup and writes "successfully precompiled" or "Failed to precompile" per file
to nvse.log. Install the folder into `[NoDelete] MU Settings`, start the game to the main menu, then run
    grep MUTest nvse.log
Remove the MUTest folder afterwards.

    T1 head only               declarations
    T2 head + print            the print line with $ and +
    T3 one fire rate cut       SetWeaponFireRate N rW
    T4 one damage cut          SetDamage N rW
    T5 one shop block          IsModLoaded, LeveledListRemoveForm in let +=
    T6 all cuts                size of the cut part
    T7 all shop blocks         size of the shop part

Outcome 2026-12-09: all seven failed while the variables were named rW, rL, iDone, iGone; with prefixed names
the same declarations compiled (MODLOG.md). The tests now build from the fixed lines.
"""
import make_balance as mb

OUT = mb.HERE / "out_tests" / "NVSE" / "user_defined_functions" / "MUTest"


def main():
    rows = mb.plan()
    gone = [x for x in rows if x["out"]]
    head, cuts, shop, tail = mb.udf_parts(rows, gone, mb.shop_form_ids())
    kept = [x for x in rows if not x["out"]]
    auto = next(c for c, x in zip(cuts, kept) if x["auto"])
    semi = next(c for c, x in zip(cuts, kept) if not x["auto"])
    end = ["end"]
    flat = lambda blocks: [ln for b in blocks for ln in b]  # noqa: E731
    tests = {
        "T1": head + end,
        "T2": head + tail,
        "T3": head + auto + end,
        "T4": head + semi + end,
        "T5": head + shop["open"] + shop["blocks"][0] + shop["close"] + end,
        "T6": head + flat(cuts) + end,
        "T7": head + shop["open"] + flat(shop["blocks"]) + shop["close"] + end,
    }
    OUT.mkdir(parents=True, exist_ok=True)
    for name, lines in tests.items():
        (OUT / (name + ".txt")).write_text("\n".join(lines) + "\n", "utf-8")
        print(name, len(lines), "lines")


if __name__ == "__main__":
    main()
