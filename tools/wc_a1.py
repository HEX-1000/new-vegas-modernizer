r"""Step A1's clip (docs/feature-plan.md, "A1. Movement animations", decision 2): the holstered backward and
sideways movement in third person, at a run and at a walk, with `[Turn]` off for the clip only.

    python tools/wc_a1.py --mo2 <instance dir> take a1-H --out <dir> --rec 36

PYTHONPATH must contain D:\Projects\universal-modder and this folder. The game runs the copy profile with
`[Debug] bLog = 1`, `bLogMove = 1` and `[Turn] bEnable = 0`, and a save is loaded. It is tools/wc_p2.py with one
more take; the spot, the reset and the outputs are wc_p2's.

  a1-H: stand 1 s; run S, W (back to the spot), A, D, 2.5 s each with 1.5 s standing between; Caps Lock (walk);
        the same at a walk, 3 s each; Caps Lock (run).
"""
import sys

import wc_p2
from fnv_drive import Steps, VK_W, VK_A, VK_S, VK_D, VK_CAPS


def s_a1(st: Steps):
    """A1: holstered, run S, W, A, D (2.5 s each), then walk S, W, A, D (3 s each), 1.5 s standing between."""
    st.stand(1.0)
    for k in (VK_S, VK_W, VK_A, VK_D):
        st.legs("run " + wc_p2.KEY_NAMES[k], [([k], 2.5)])
        st.stand(1.5)
    st.tap("Caps Lock (walk)", VK_CAPS, 0.3)
    for k in (VK_S, VK_W, VK_A, VK_D):
        st.legs("walk " + wc_p2.KEY_NAMES[k], [([k], 3.0)])
        st.stand(1.5)
    st.tap("Caps Lock (run)", VK_CAPS, 0.3)
    st.stand(1.0)


wc_p2.TAKES["a1-H"] = (36.0, None, s_a1)

if __name__ == "__main__":
    sys.exit(wc_p2.main())
