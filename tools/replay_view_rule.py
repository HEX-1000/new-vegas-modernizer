"""Replays the first/third person FOV rule of NVCombat version 4 over a recorded frame log.

    python tools/replay_view_rule.py <NVCombat_frames.csv> [--show FRAME-FRAME]

If the log was written by an older plugin, `fov_out` in it is the old rule's value. This script
computes what version 4 passes in the same frames from the recorded engine state (`third`,
`want_third`, `scope`, `dialog`, `vats`, `pip`, `b_dd4`, `chase`, `fov_engine`, `t`, `dt`) and
prints where the two differ. Frames with the aim camera's FOV (`a` > 0 or `latch`) are skipped:
the rule changes only the weight between the first-person and the third-person value.
It is a check of the rule on real engine state, not a run of the plugin.

Version 4 (2026-11-24) changed the Pip-Boy: a frame in which the two view flags differ while the
Pip-Boy is up, or was up in the frame before, has the third-person weight; the fade within 1.5 s of
the Pip-Boy is gone. The fourth count checks that against the camera's place in those frames.
Keep this rule equal to `UpdateState` in `plugin/src/main.cpp`.
"""
import csv
import sys

REST_FOV = 65.0
SWITCH_TIME = 0.2
TOL = 0.01   # degrees; the log holds 3 to 5 decimals


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3.0 - 2.0 * u)


def main():
    path = sys.argv[1]
    show = None
    if "--show" in sys.argv:
        a, b = sys.argv[sys.argv.index("--show") + 1].split("-")
        show = (int(a), int(b))
    rows = list(csv.DictReader(open(path, newline="")))

    view_w, snap_view = 0.0, True
    prev_third = prev_want = prev_scope = prev_pip = False
    pip_cut_frames = 0        # frames with the Pip-Boy's cut rule
    pip_cut_off = 0           # of those, frames in which the camera is not at the chase distance
    behind = 0.0
    diff_ranges = []          # [first, last, largest difference]
    first_person_off = 0      # first-person frames whose new FOV is not the engine's
    rest_off = 0              # owned frames without aim whose new FOV is not the rest-scaled value
    compared = 0
    prev_frame = None
    for r in rows:
        n = int(r["frame"])
        if prev_frame is not None and n < prev_frame:      # a second game start in one file
            view_w, snap_view, behind = 0.0, True, 0.0
        prev_frame = n
        third, want = r["third"] == "1", r["want_third"] == "1"
        scope, dialog, vats = r["scope"] == "1", r["dialog"] == "1", r["vats"] != "0"
        t, dt = float(r["t"]), float(r["dt"])
        if float(r["dt_raw"]) > 0.5:                        # a load: the plugin resets its state
            snap_view, behind, prev_pip = True, 0.0, False
        pip_now = r["pip"] != "0"
        target = 1.0 if want and not scope and not dialog else 0.0
        pip_cut = third != want and (pip_now or prev_pip)
        moving = third != want and not scope and not dialog
        if vats:
            snap_view = True
        elif pip_cut:
            view_w = 1.0
            snap_view = True
            pip_cut_frames += 1
            chase_now = float(r["chase"])
            if r["have_cam"] == "1" and abs(float(r["b_dd4"]) - chase_now) > 0.05 * chase_now:
                pip_cut_off += 1
        elif moving:
            chase = float(r["chase"])
            view_w = min(1.0, max(0.0, behind / chase)) if chase > 1.0 else 0.0
            snap_view = True
        else:
            snap = (snap_view or scope or dialog or (prev_third and prev_want and not third)
                    or third != prev_third or (prev_scope and not scope))
            if snap:
                view_w = target
            elif dt > 0.0:
                step = dt / SWITCH_TIME
                view_w = min(target, view_w + step) if view_w < target else max(target, view_w - step)
            snap_view = False
        prev_third, prev_want, prev_scope, prev_pip = third, want, scope, pip_now

        fov = float(r["fov_engine"])
        base = float(r["fov_base"])
        new = fov
        # plugin version 17: the dynamic camera widens the rest FOV by the row's dyn_fov (0 without the layer;
        # the column is missing in older logs)
        rest = REST_FOV + float(r.get("dyn_fov") or 0.0)
        if r["have_fov"] == "1" and not vats and 10.0 < base < 170.0:
            new = fov + (fov * rest / base - fov) * smooth(view_w)
        if r["have_cam"] == "1":
            behind = float(r["b_dd4"])

        if show and show[0] <= n <= show[1]:
            print(f"  {n:>7} third {r['third']} want {r['want_third']} b_dd4 {float(r['b_dd4']):8.2f} "
                  f"old {float(r['fov_out']):7.3f} new {new:7.3f} weight {view_w:.3f}")
        if float(r["a"]) > 0.0 or r["latch"] == "1" or r["have_fov"] != "1":
            continue
        compared += 1
        old = float(r["fov_out"])
        if not third and r["b64b"] == "0" and abs(new - fov) > TOL:
            first_person_off += 1
        if r["owned"] == "1" and abs(new - fov * rest / base) > TOL:
            rest_off += 1
        if abs(new - old) > TOL:
            if diff_ranges and n - diff_ranges[-1][1] <= 2:
                diff_ranges[-1][1] = n
                diff_ranges[-1][2] = max(diff_ranges[-1][2], abs(new - old))
            else:
                diff_ranges.append([n, n, abs(new - old)])

    print(f"{path}: {len(rows)} rows, {compared} compared (no aim FOV)")
    print(f"first-person frames (third 0, b64b 0) where the new FOV is not the engine's: {first_person_off}")
    print(f"owned frames where the new FOV is not the rest-scaled engine value: {rest_off}")
    print(f"Pip-Boy cut frames: {pip_cut_frames}; of those with the camera not at the chase distance: {pip_cut_off}")
    print(f"frame ranges where version 4 differs from the recorded fov_out: {len(diff_ranges)}")
    for a, b, d in diff_ranges:
        print(f"  {a} to {b} ({b - a + 1} frames), largest difference {d:.2f}")


if __name__ == "__main__":
    main()
