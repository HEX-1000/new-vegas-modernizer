"""Answers to the probes P1 to P6 of docs/movement-design.md from frame logs taken with [Debug] bLogMove = 1.

    python tools/move_probe.py <take-frames.csv> [<take-frames.csv> ...]

Reads the movement columns NVCombat writes from version 5 on (plugin/README.md, "Logs"). No packages
needed. Per file it prints:
  P1  how often PickAnimations ran and read the speed per frame, for the player and the followed person
  P2  per stretch of steady movement: the engine's speed, the animation's pace, the clip speed the pace
      implies, and the measured speed over the engine's speed
  P3  calls of the player's mover per frame, and every movement word seen with the state it came in
  P4  the orbit angles by view and vanity flag
  P6  frames in the air: the controller's velocity against the change of position
"""
import csv
import math
import statistics
import sys
from collections import Counter


def num(row, key):
    return float(row[key])


def load(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    return [r for r in rows if r.get("frame", "").isdigit() and r.get("npc_z") not in (None, "")]


def word_name(word):
    names = [(1, "fwd"), (2, "back"), (4, "left"), (8, "right"), (0x10, "turnL"), (0x20, "turnR"), (0x40, "kbd"),
             (0x100, "walk"), (0x200, "run"), (0x400, "sneak"), (0x800, "swim"), (0x1000, "jump"),
             (0x2000, "fly"), (0x4000, "fall"), (0x8000, "slide")]
    parts = [n for bit, n in names if word & bit]
    return "+".join(parts) if parts else "none"


def speeds(rows, xk, yk):
    """Horizontal speed per row from the change of position over real time (0 for the first row)."""
    out = [0.0]
    for a, b in zip(rows, rows[1:]):
        dt = num(b, "t") - num(a, "t")
        d = math.hypot(num(b, xk) - num(a, xk), num(b, yk) - num(a, yk))
        out.append(d / dt if dt > 0 else 0.0)
    return out


def stretches(rows, key_fn, min_rows):
    """Runs of consecutive rows with the same key: (key, first index, last index)."""
    out = []
    start = 0
    for i in range(1, len(rows) + 1):
        if i == len(rows) or key_fn(rows[i]) != key_fn(rows[start]):
            if i - start >= min_rows:
                out.append((key_fn(rows[start]), start, i - 1))
            start = i
    return out


def dist(counter):
    return ", ".join(f"{k}: {v}" for k, v in sorted(counter.items(), key=lambda kv: str(kv[0])))


def report(path):
    rows = load(path)
    if not rows:
        print(f"{path}: no rows with the movement columns")
        return
    print(f"\n=== {path}")
    dts = [num(r, "dt_raw") for r in rows[1:]]
    print(f"{len(rows)} rows, frames {rows[0]['frame']} to {rows[-1]['frame']}, median frame time "
          f"{statistics.median(dts) * 1000:.2f} ms, longest {max(dts) * 1000:.0f} ms")

    def moving(r):
        return int(r["mv_in"], 16) & 0xF != 0

    # ---- P1
    print("P1 player, PickAnimations calls per frame: standing {" + dist(Counter(r["pick_calls"] for r in rows if not moving(r)))
          + "}, moving {" + dist(Counter(r["pick_calls"] for r in rows if moving(r))) + "}")
    print("   call sites (bits of pick_sites): {" + dist(Counter(r["pick_sites"] for r in rows)) + "}")
    print("   speed reads per frame: standing {" + dist(Counter(r["spd_reads"] for r in rows if not moving(r)))
          + "}, moving {" + dist(Counter(r["spd_reads"] for r in rows if moving(r))) + "}")
    npc = [r for r in rows if r["npc_ref"] != "0x00000000"]
    if npc:
        def npc_moving(r):
            return int(r["npc_word"], 16) & 0xF != 0
        refs = Counter(r["npc_ref"] for r in npc)
        print(f"P1 followed person {dist(refs)} rows: PickAnimations per frame while moving {{"
              + dist(Counter(r["npc_pick"] for r in npc if npc_moving(r))) + "}, standing {"
              + dist(Counter(r["npc_pick"] for r in npc if not npc_moving(r))) + "}")
        print("   speed reads per frame while moving {" + dist(Counter(r["npc_reads"] for r in npc if npc_moving(r)))
              + "}, standing {" + dist(Counter(r["npc_reads"] for r in npc if not npc_moving(r))) + "}; call sites {"
              + dist(Counter(r.get("npc_pick_sites", "?") for r in npc)) + "}")
    else:
        print("P1 followed person: none in this file")
    if "off_player" in rows[0]:
        print(f"   hook calls on another thread: for the player {sum(int(r['off_player']) for r in rows)}, for the followed "
              f"person {sum(int(r['off_npc']) for r in rows)}, for other actors {sum(int(r['off_other']) for r in rows)} "
              f"(per frame, other actors: {{" + dist(Counter(r["off_other"] for r in rows)) + "})")
    else:   # a log of the first build of version 5: one count for all actors
        print("   hook calls on another thread per frame, all actors: {" + dist(Counter(r["off_thread"] for r in rows)) + "}")

    # ---- P2
    sp = speeds(rows, "pos_x", "pos_y")
    print("P2 player, steady stretches (same word for 1 s or more, first and last 0.35 s left out):")
    print("   frames        word                 view wpn aim  engine  read    pace    clip   measured  measured/engine")
    for key, a, b in stretches(rows, lambda r: (r["mv_in"], r["third"], r["weapon_out"], r["aim_flag"]), 60):
        word = int(key[0], 16)
        if not word & 0xF:
            continue
        a2, b2 = a + 21, b - 21
        if b2 - a2 < 10:
            continue
        seg = rows[a2:b2 + 1]
        measured = statistics.median(sp[a2:b2 + 1])
        engine = statistics.median(num(r, "mv_w") for r in seg)
        read = statistics.median(num(r, "spd_read") for r in seg)
        pace = statistics.median(num(r, "anim_mult" if key[1] == "1" else "anim_mult_1st") for r in seg)
        clip = engine / pace if pace else 0.0
        print(f"   {rows[a]['frame']:>6}-{rows[b]['frame']:<6} {word_name(word):<20} {'3rd' if key[1] == '1' else '1st'}  "
              f"{key[2]}   {key[3]}   {engine:7.2f} {read:7.2f} {pace:7.4f} {clip:7.2f} {measured:8.2f}   "
              f"{measured / engine if engine else 0:.3f}")
    if npc:
        spn = speeds(npc, "npc_x", "npc_y")
        print("P2 followed person, steady stretches:")
        for key, a, b in stretches(npc, lambda r: (r["npc_ref"], r["npc_word"]), 60):
            word = int(key[1], 16)
            if not word & 0xF:
                continue
            a2, b2 = a + 21, b - 21
            if b2 - a2 < 10:
                continue
            seg = npc[a2:b2 + 1]
            # the person's position is only as fresh as its last update; take the speed over the whole stretch
            span = num(npc[b2], "t") - num(npc[a2], "t")
            path_len = math.hypot(num(npc[b2], "npc_x") - num(npc[a2], "npc_x"), num(npc[b2], "npc_y") - num(npc[a2], "npc_y"))
            measured = path_len / span if span > 0 else 0.0
            walk = statistics.median(num(r, "npc_spd_walk") for r in seg)
            run = statistics.median(num(r, "npc_spd_run") for r in seg)
            engine = run if word & 0x200 else walk
            read = statistics.median(num(r, "npc_spd_read") for r in seg)
            pace = statistics.median(num(r, "npc_anim_mult") for r in seg)
            print(f"   {key[0]} frames {npc[a]['frame']}-{npc[b]['frame']} {word_name(word)}: engine {engine:.2f}, read {read:.2f}, "
                  f"pace {pace:.4f}, clip {engine / pace if pace else 0:.2f}, measured {measured:.2f} (straight line), "
                  f"largest frame-to-frame speed {max(spn[a2:b2 + 1]):.1f}")

    # ---- P3
    print("P3 mover calls per frame: {" + dist(Counter(r["mv_calls"] for r in rows)) + "}; word passed on unchanged in "
          f"{sum(r['mv_in'] == r['mv_out'] for r in rows)} of {len(rows)} rows; held word equals the word in "
          f"{sum(r['mv_in'] == r['mv_held'] for r in rows)}")
    odd = [r for r in rows if r["mv_calls"] != "1"]
    for r in odd[:12]:
        print(f"   frame {r['frame']}: {r['mv_calls']} calls, dt {num(r, 'dt_raw') * 1000:.0f} ms, word {r['mv_in']}, pip "
              f"{r['pip']}, third {r['third']}, dialog {r['dialog']}")
    long_frames = [r for r in rows[1:] if num(r, "dt_raw") > 0.1]
    for r in long_frames[:12]:
        print(f"   frame {r['frame']} came {num(r, 'dt_raw'):.2f} s after the one before (no camera frame in between): "
              f"{r['mv_calls']} mover calls, {r['pick_calls']} PickAnimations calls in that time")
    words = Counter((r["mv_in"], r["third"], r["aim_flag"], r["weapon_out"], r["pip"] != "0", r["vanity"]) for r in rows)
    print("   words (word, view, aim, weapon out, Pip-Boy, vanity flag): frames")
    for (w, third, aim, out, pip, vanity), n in sorted(words.items(), key=lambda kv: -kv[1]):
        print(f"   {w} {word_name(int(w, 16)):<24} {'3rd' if third == '1' else '1st'} aim {aim} out {out} "
              f"{'Pip-Boy ' if pip else ''}{'vanity ' if vanity == '1' else ''}: {n}")

    # ---- P4
    print("P4 orbit angles (rad), by view and vanity flag:")
    groups = {}
    for r in rows:
        groups.setdefault((r["third"], r["vanity"]), []).append(r)
    for (third, vanity), g in sorted(groups.items()):
        oy = [num(r, "orbit_yaw") for r in g]
        op = [num(r, "orbit_pitch") for r in g]
        vy = [((num(r, "view_yaw") - num(r, "heading") + math.pi) % (2 * math.pi)) - math.pi for r in g]
        print(f"   {'3rd' if third == '1' else '1st'} vanity {vanity}: {len(g)} rows; orbit yaw {min(oy):.4f} to {max(oy):.4f}, "
              f"orbit pitch {min(op):.4f} to {max(op):.4f}; rows with a non-zero orbit angle "
              f"{sum(1 for a, b in zip(oy, op) if a or b)}; look heading minus heading {min(vy):.4f} to {max(vy):.4f}; "
              f"seat_rot {min(num(r, 'seat_rot') for r in g):.4f} to {max(num(r, 'seat_rot') for r in g):.4f}")
    late = [r for r in rows if r["vanity"] == "0" and (num(r, "orbit_yaw") or num(r, "orbit_pitch"))]
    if late:
        print(f"   non-zero orbit angle with the vanity flag clear: {len(late)} rows, first frames "
              + ", ".join(r["frame"] for r in late[:8]))

    # ---- P6
    print("P6 controller states: {" + dist(Counter(r["cc_state"] for r in rows)) + "}")
    ground = [(sp[i], math.hypot(num(r, "cc_vx"), num(r, "cc_vy"))) for i, r in enumerate(rows)
              if r["cc_state"] == "0" and sp[i] > 50 and math.hypot(num(r, "cc_vx"), num(r, "cc_vy")) > 0.5]
    if ground:
        scale = statistics.median(s / v for s, v in ground)
        print(f"   on the ground, moving: position speed over controller speed, median {scale:.3f} "
              f"({len(ground)} rows; units per Havok unit)")
    else:
        scale = 0.0
    for key, a, b in stretches(rows, lambda r: r["cc_state"] != "0", 4):
        if not key:
            continue
        seg = range(max(a, 1), b + 1)
        vz = [(num(rows[i], "pos_z") - num(rows[i - 1], "pos_z")) / max(num(rows[i], "t") - num(rows[i - 1], "t"), 1e-6) for i in seg]
        hs = [sp[i] for i in seg]
        ccz = [num(rows[i], "cc_vz") for i in seg]
        cch = [math.hypot(num(rows[i], "cc_vx"), num(rows[i], "cc_vy")) for i in seg]
        states = Counter(rows[i]["cc_state"] for i in range(a, b + 1))
        words_in = Counter(rows[i]["mv_in"] for i in range(a, b + 1))
        print(f"   frames {rows[a]['frame']}-{rows[b]['frame']} ({b - a + 1} rows, states {{{dist(states)}}}, words {{{dist(words_in)}}}): "
              f"horizontal position speed {min(hs):.0f} to {max(hs):.0f}, controller {min(cch) * scale:.0f} to {max(cch) * scale:.0f} "
              f"(scaled); vertical position speed {min(vz):.0f} to {max(vz):.0f}, controller {min(ccz) * scale:.0f} to "
              f"{max(ccz) * scale:.0f}; engine speed for the word {num(rows[a], 'mv_w'):.0f} to {num(rows[b], 'mv_w'):.0f}")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    for path in sys.argv[1:]:
        report(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
