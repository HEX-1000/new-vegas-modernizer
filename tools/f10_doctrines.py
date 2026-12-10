"""F10 roster, step 2: place every NPC_ and CREA base of the roster in a doctrine kind.

usage:
    python tools/f10_doctrines.py

Reads (all in reference/wildcard/f10/roster/):
    roster.csv      the dump of step 1 (tools/f10_roster.py)
    doctrines.csv   one row per kind: kind, mode, judgement, nerve, recover, what it is, can do, reason
    rules.txt       kind <TAB> regex, first match wins (case-insensitive); see the file's head
Writes:
    assign.csv      one row per base: plugin, form ID, editor ID, name, kind, the rule's line, game confidence,
                    in use (placed, reached by a leveled list, or a template of a base in use), flag
    report.txt      per kind: counts, game confidence of the bases in use, examples; the flags; bases left
                    to `npc_default` / `creature_default`

A rule's regex is searched in one identity line per base:
    K:<NPC|CREA>|E:<editor id>|N:<name>|C:<class>|Y:<creature type>|R:<race>|T:<template>|F:<factions>|
    L:<lists that spawn it>|S:<combat style>|I:<inventory>
Flags:
    conf4      a full-mode kind whose base keeps the confidence 4 (after `as3`): under the user's word it never gives
               way, it gets "reposition" at most
    conf0      a kind that is not civilian whose base has the game's confidence 0 (Cowardly)
"""
import collections
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "f10" / "roster"
CIVILIAN_KINDS = {"civilian", "critter", "brahmin"}


def ident(r):
    ctype = r["creature_type"] if r["kind"] == "CREA" else ""
    cls = r["class"] if r["kind"] == "NPC" else ""
    lists = ";".join(x for x in (r["lists_direct"], r["lists_indirect"]) if x)
    vals = [r["kind"], r["editor_id"], r["name"], cls, ctype, r["race"], r["template"], r["factions"], lists,
            r["combat_style"], r["weapons_armour"]]
    # ":" only after a field's tag, so that a tag cannot match inside a value (rules are case-insensitive:
    # "N:" would match the "n:" of "Faction:0", "C:" the "C:" of "LVLC:EncAnt").
    vals = [v.replace(":", "=").replace("|", "/") for v in vals]
    return "K:%s|E:%s|N:%s|C:%s|Y:%s|R:%s|T:%s|F:%s|L:%s|S:%s|I:%s" % tuple(vals)


def load_rules():
    rules = []
    for n, line in enumerate((ROOT / "rules.txt").read_text("utf-8").splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        kind, rx = line.split("\t", 1)
        rules.append((n, kind.strip(), re.compile(rx.strip(), re.I)))
    return rules


def main():
    rows = list(csv.DictReader(open(ROOT / "roster.csv", encoding="utf-8")))
    kinds = {r["kind"]: r for r in csv.DictReader(open(ROOT / "doctrines.csv", encoding="utf-8"))}
    rules = load_rules()
    unknown = sorted({k for _, k, _ in rules} - set(kinds))
    if unknown:
        raise SystemExit("rules name kinds not in doctrines.csv: " + ", ".join(unknown))

    by_edid = {r["editor_id"]: r for r in rows}
    in_use = set()
    for r in rows:
        if int(r["placed"]) or r["lists_direct"] or r["lists_indirect"]:
            in_use.add(r["form_id"])
    # A template of a base in use is in use too (its data reaches the game through that base).
    changed = True
    while changed:
        changed = False
        for r in rows:
            if r["form_id"] in in_use and r["template"].startswith(("NPC_:", "CREA:")):
                t = by_edid.get(r["template"].split(":", 1)[1])
                if t is not None and t["form_id"] not in in_use:
                    in_use.add(t["form_id"])
                    changed = True

    def by_rules(r):
        line = ident(r)
        for n, k, rx in rules:
            if rx.search(line):
                return k, n
        return ("npc_default" if r["kind"] == "NPC" else "creature_default"), 0

    first = {r["form_id"]: by_rules(r) for r in rows}
    # A base whose traits come from a leveled list takes its identity from the entry the list picks at spawn
    # (the game copies the entry's traits into the actor's base, TESNPC 0x604BA0 / TESCreature 0x5FB450).
    # Its kind here is the kind its list's entries share, or "by_entry" when they differ; a named line (a kind
    # whose name starts with "n_") still wins. The runtime uses the entry's own kind.
    members = collections.defaultdict(set)
    for r in rows:
        for fld in ("lists_direct", "lists_indirect"):
            for item in filter(None, r[fld].split(";")):
                members[item.rsplit("@", 1)[0]].add(r["form_id"])
    by_id = {r["form_id"]: r for r in rows}

    def list_kind(r):
        t = r["template"]
        if not t.startswith(("LVLN:", "LVLC:")) or "traits" not in r["template_flags"].split("+"):
            return None
        ks = set()
        for fid in members.get(t.split(":", 1)[1], ()):
            m = by_id[fid]
            if m["template"].startswith(("LVLN:", "LVLC:")) and "traits" in m["template_flags"].split("+"):
                continue
            if first[fid][0] not in ("npc_default", "creature_default"):
                ks.add(first[fid][0])
        if not ks:
            return None
        return ks.pop() if len(ks) == 1 else "mixed:" + "+".join(sorted(ks))

    out = []
    for r in rows:
        kind, rule = first[r["form_id"]]
        via = ""
        if not kind.startswith("n_"):
            lk = list_kind(r)
            if lk:
                via = lk
                kind = "by_entry" if lk.startswith("mixed:") else lk
        conf = r["confidence"]
        # The user's choice (2026-12-03): B, with Claude's guard. A kind marked `as3` has its confidence 4 read
        # as 3, but only for a base that has no script of its own and that no quest, dialogue line, package,
        # terminal or script names (the base or one of its placed references): those keep the game's 4 and never
        # give way. Named lines are all `keep`.
        conf_f10 = conf
        if (conf == "4" and kinds[kind].get("conf4") == "as3" and not r.get("script")
                and not r.get("named_by_quest")):
            conf_f10 = "3"
        flag = ""
        mode = kinds[kind]["mode"]
        if conf_f10 == "4" and mode == "full":
            flag = "conf4"
        elif conf == "0" and kind not in CIVILIAN_KINDS and mode != "none":
            flag = "conf0"
        out.append({"plugin": r["plugin"], "form_id": r["form_id"], "editor_id": r["editor_id"],
                    "name": r["name"], "type": r["kind"], "kind": kind, "rule": rule, "confidence": conf,
                    "conf_f10": conf_f10, "script": r.get("script", ""),
                    "in_use": "yes" if r["form_id"] in in_use else "", "named_single": r["named_single"],
                    "flag": flag, "via_list": via})

    with open(ROOT / "assign.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    lines = ["F10 roster, step 2: kinds (rules.txt over roster.csv)", ""]
    used = [x for x in out if x["in_use"]]
    lines.append("bases %d, in use %d" % (len(out), len(used)))
    lines.append("")
    lines.append("kind                      mode        all  in use  conf of in use (0/1/2/3/4)   examples in use")
    groups = collections.defaultdict(list)
    for x in out:
        groups[x["kind"]].append(x)
    order = list(kinds)
    for k in order:
        g = groups.get(k, [])
        gu = [x for x in g if x["in_use"]]
        cc = collections.Counter(x["confidence"] for x in gu)
        ex = []
        seen = set()
        for x in gu:
            nm = x["name"] or x["editor_id"]
            if nm in seen:
                continue
            seen.add(nm)
            ex.append(nm)
            if len(ex) == 6:
                break
        lines.append("%-25s %-10s %5d %7d  %s   %s" % (
            k, kinds[k]["mode"], len(g), len(gu), "/".join(str(cc.get(str(i), 0)) for i in range(5)),
            "; ".join(ex)))
    lines.append("")
    for fl in ("conf4", "conf0"):
        fx = collections.Counter(x["kind"] for x in used if x["flag"] == fl)
        lines.append("flag %s (in use), by kind: %s" % (fl, ", ".join("%s %d" % kv for kv in fx.most_common())))
    lines.append("")
    for k in ("npc_default", "creature_default"):
        g = [x for x in used if x["kind"] == k]
        lines.append("%s, in use (%d):" % (k, len(g)))
        for x in g:
            lines.append("  %s %-40s %s" % (x["form_id"], x["editor_id"], x["name"]))
    (ROOT / "report.txt").write_text("\n".join(lines) + "\n", "utf-8")

    # The table for the user: one row per kind, then the named lines.
    md = ["# F10 roster: the doctrines (generated by tools/f10_doctrines.py; edit doctrines.csv and rules.txt)", "",
          "In use: placed, reached by a leveled list, or the template of a base in use. Conf: the game's confidence "
          "of the bases in use, Cowardly/Cautious/Average/Brave/Foolhardy (0/1/2/3/4); bases whose AI data comes "
          "from a leveled list are not counted there.", "",
          "Mode: full (gives way on the odds), reposition (never gives way; hurt below Recover, moves to cover or "
          "an ally and fights on), none. Judgement: 0 to 1, how well he reads the odds (with Perception, "
          "Intelligence and level). Nerve: the odds he needs to stay (his side over his estimate of the enemies) "
          "at Average confidence and full health; the engine's own threshold at Average is 1, so nerve 1 is "
          "the engine's line and lower is braver. F10 multiplies it by 2.0/1.4/1.0/0.7/0.4 for confidence 0 to 4 "
          "and by up to 2 when hurt.", "",
          "Conf 4: a confidence-4 man never gives way (the user's word); a full-mode kind's confidence-4 members get "
          "reposition (`keep`). `as3` (the user's choice B, 2026-12-03): in these kinds the game's Foolhardy does "
          "not fit what they are, so F10 reads their 4 as 3 (Brave): the bravest of their kind, but they can give "
          "way. Only for a base with no script of its own that no quest, dialogue line, package, terminal or "
          "script names (the base or a placed reference of it); those keep 4. Named characters all keep 4. "
          "4 as 3: the bases in use it applies to.", ""]
    head = ("| Kind | What it is | Can do | Mode | Conf 4 | 4 as 3 | Judgement | Nerve | Recover | In use "
            "| Conf 0/1/2/3/4 | Reason |")
    sep = "|---|---|---|---|---|---|---|---|---|---|---|---|"
    for title, sel in (("Kinds", lambda k: not k.startswith("n_")), ("Named characters", lambda k: k.startswith("n_"))):
        md += ["## " + title, "", head, sep]
        for k in kinds:
            if not sel(k):
                continue
            d = kinds[k]
            gu = [x for x in groups.get(k, []) if x["in_use"]]
            cc = collections.Counter(x["confidence"] for x in gu)
            n43 = sum(1 for x in gu if x["confidence"] == "4" and x["conf_f10"] == "3")
            md.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %d | %s | %s |" % (
                k, d.get("what", ""), d.get("can_do", ""), d["mode"], d.get("conf4", ""), n43 or "",
                d.get("judgement", ""),
                d.get("nerve", ""),
                d.get("recover", ""), len(gu), "/".join(str(cc.get(str(i), 0)) for i in range(5)),
                d.get("reason", "")))
        md.append("")
    (ROOT / "doctrines.md").write_text("\n".join(md) + "\n", "utf-8")
    print("\n".join(lines[:4 + len(order) + 6]))


if __name__ == "__main__":
    main()
