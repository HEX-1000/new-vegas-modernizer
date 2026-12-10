"""F8: the distance at which an NPC sees a target, today and with [Sight]'s scale (docs/feature-plan.md, F8).

The formula as session 1's CSV fits it to 0.2 % (reference/wildcard/f8/NOTES.md; the heavy lane's reading of
2026-12-03 in the plan, "After measurement session 1"):

    d     = (1 - x / Dmax) ** e            Dmax 6,132 outdoors (3,066 indoors), e 5 (set by Sweet Dynamic
                                           Detection System at each load)
    sight = d * light * 1.4 * r            seen, target not moving, size 1; r 1.2 with the target's run flag, which
                                           is the player's run toggle (on in all of session 1, standing still too)
    pterm = (P' * d * m - sneaking * sval) * 0.5,  P' = 10 + 8 * Perception, m 1 (+0.2 alert, -0.4 combat)
    v     = -35 + sight + pterm + sound    the target counts as seen when v > 0

A silent target is seen while d > (35 + 0.5 * sneaking * sval) / (1.4 * r * light + 0.5 * P' * m). With the scale on,
every range at a light is k(light) times today's, and the pair's gate (8,192 units from the player) cuts it.

    python tools/f8_ranges.py                      the table for the start values in plugin/NVCombat.ini's [Sight]
    python tools/f8_ranges.py --day 5 --night 2 --lday 70 --lnight 15 --exp 5 --dmax 6132 --gate 8192
"""
import argparse


def k_of(light, a):
    if light >= a.lday:
        return a.day
    if light <= a.lnight:
        return a.night
    u = (light - a.lnight) / (a.lday - a.lnight)
    return a.night + u * (a.day - a.night)


def today(light, per, sval, sneaking, m, a):
    """Units at which v first rises above 0 for a silent, still target; 0 when never."""
    need = 35.0 + (0.5 * sval if sneaking else 0.0)
    have = 1.4 * (1.2 if a.run else 1.0) * light + 0.5 * (10 + 8 * per) * m
    if have <= need:
        return 0.0
    return a.dmax * (1.0 - (need / have) ** (1.0 / a.exp))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--day", type=float, default=5.0)
    p.add_argument("--night", type=float, default=2.0)
    p.add_argument("--lday", type=int, default=70)
    p.add_argument("--lnight", type=int, default=15)
    p.add_argument("--exp", type=float, default=5.0)
    p.add_argument("--dmax", type=float, default=6132.0)
    p.add_argument("--gate", type=float, default=8192.0)
    p.add_argument("--sval", type=int, default=50, help="the target's sneak value (the player's was 32 to 52)")
    p.add_argument("--run", type=int, default=1, help="1: the target's run flag is set (the player's run toggle)")
    a = p.parse_args()
    print(f"Dmax {a.dmax:.0f}, exponent {a.exp:g}, k {a.night:g} at light <= {a.lnight}, {a.day:g} at light >= "
          f"{a.lday}, gate {a.gate:.0f}, run flag {a.run}, sneak value {a.sval}; units (m at 1.43 cm per unit)")
    print("looker          target    light   k    today        scaled       (gate)")
    for per, m, who in ((5, 1.0, "P5"), (6, 1.0, "P6"), (8, 1.0, "P8"), (6, 1.2, "P6 alert")):
        for sneaking in (0, 1):
            for light in (0, 7, 15, 25, 40, 55, 70, 78, 100):
                t = today(light, per, a.sval, sneaking, m, a)
                k = k_of(light, a)
                s = t * k
                cut = " cut" if s > a.gate else ""
                s = min(s, a.gate)
                print(f"{who:<15} {'sneaks' if sneaking else 'stands':<9} {light:>5} {k:>4.2f} "
                      f"{t:>6.0f} {t * 0.0143:>4.0f} m  {s:>6.0f} {s * 0.0143:>4.0f} m{cut}")
            print()


if __name__ == "__main__":
    main()
