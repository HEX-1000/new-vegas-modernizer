"""Run the survey's standard measurements on one F02 clip (MODLOG "Step 1, the survey").

    python tools/survey_measure.py <config> --near x0,y0,x1,y1 --far x0,y0,x1,y1 [--clip reference/fnv/F02_<config>.mp4]

What it does, with tools/measure_clip.py (through `uv run`):
1. `track` of the clip (HUD rows excluded) into reference/fnv/measure/F02_<config>_track.csv, then
   `transitions` to find every aim-in and aim-out.
2. Splits the transitions into pistol and rifle at the weapon swap (the longest gap).
3. Per weapon: a settled rest frame 20 frames before the first aim-in, a settled aim frame halfway
   through the first hold, a rest frame 20 frames after the last aim-out.
4. `curve` for every transition against the rest frame, on the near region (as in the Mafia file),
   saved as reference/fnv/measure/F02_<config>_curve_<weapon>_<in|out>_<first>.tsv.
5. `pair` rest against aim in the near and the far region, and rest before against rest after.
6. `grid` images of the rest and aim frames for reading landmarks by eye.
Prints one summary block to paste into reference/fnv-measurements.md (numbers only; reading is by eye).

`--near` and `--far` are rectangles in the rest frame of this configuration: the store front (about
19 m) and the mountains (far scenery). They differ per configuration because the camera does.
"""
import argparse
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEASURE = ROOT / "reference" / "fnv" / "measure"
HUD = "0,740,1600,900"


def mc(*args, out=None) -> str:
    cmd = ["uv", "run", "-q", str(ROOT / "tools" / "measure_clip.py"), *map(str, args)]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
    if r.returncode:
        sys.exit(f"failed: {' '.join(cmd)}\n{r.stderr[-1500:]}")
    if out:
        Path(out).write_text(r.stdout, encoding="utf-8")
    return r.stdout


def main():
    p = argparse.ArgumentParser()
    p.add_argument("config")
    p.add_argument("--near", required=True)
    p.add_argument("--far", required=True)
    p.add_argument("--clip")
    a = p.parse_args()
    clip = a.clip or f"reference/fnv/F02_{a.config}.mp4"
    MEASURE.mkdir(parents=True, exist_ok=True)
    tag = f"F02_{a.config}"
    track = MEASURE / f"{tag}_track.csv"
    if not track.exists():
        mc("track", clip, track, "--exclude", HUD)
    rows = [l.split("\t") for l in mc("transitions", track).splitlines() if re.match(r"^\d+\t", l)]
    alltr = [dict(first=int(r[0]), last=int(r[1]), kind=r[5], scale=float(r[6])) for r in rows]
    # Aim transitions change the picture's size by 10 % or more. Smaller ones are other camera moves (A3PC
    # moves the camera when the weapon is drawn or holstered): listed, not measured as aim.
    tr = [t for t in alltr if abs(math.log(t["scale"])) > 0.095]
    for t in alltr:
        if t not in tr:
            print(f"# other camera move {t['first']}-{t['last']} {t['kind']} scale {t['scale']}")
    if len(tr) < 4:
        sys.exit(f"only {len(tr)} transitions found")
    gaps = [(tr[i + 1]["first"] - tr[i]["last"], i) for i in range(len(tr) - 1)]
    split = max(gaps)[1] + 1
    weapons = {"pistol": tr[:split], "rifle": tr[split:]}
    print(f"# {tag}: {len(tr)} transitions, pistol {split}, rifle {len(tr) - split}")
    for wname, ts in weapons.items():
        ins = [t for t in ts if t["kind"] == "in"]
        outs = [t for t in ts if t["kind"] == "out"]
        if not ins or not outs:
            print(f"## {wname}: no complete aim cycle")
            continue
        rest = ins[0]["first"] - 20
        aim = (ins[0]["last"] + outs[0]["first"]) // 2
        after = outs[-1]["last"] + 20
        print(f"## {wname}: rest frame {rest}, aim frame {aim}, rest after {after}")
        for t in ts:
            f = MEASURE / f"{tag}_curve_{wname}_{t['kind']}_{t['first']}.tsv"
            text = mc("curve", clip, "--ref", rest, "--start", t["first"] - 3, "--end", t["last"] + 4,
                      "--region", a.near, out=f)
            summ = [l for l in text.splitlines() if l.startswith("# ")]
            print(f"curve {wname} {t['kind']} {t['first']}-{t['last']}: {summ[0][2:] if summ else 'no summary'}")
        for name, reg in (("near", a.near), ("far", a.far)):
            print(f"pair {wname} rest {rest} -> aim {aim} {name} {reg}: "
                  + mc("pair", clip, rest, clip, aim, "--region", reg).strip())
        print(f"pair {wname} rest {rest} -> rest after {after}: " + mc("pair", clip, rest, clip, after).strip())
        for fr, what in ((rest, "rest"), (aim, "aim")):
            out = MEASURE / f"{tag}_f{fr}_{what}_{wname}_grid.png"
            mc("grid", clip, fr, out, "--step", 50)
            print(f"grid {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
