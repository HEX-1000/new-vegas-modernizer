"""F10 roster: write the doctrine table as one HTML page for the user (doctrines.html).

usage:
    python tools/f10_doctrines_page.py

Reads doctrines.csv, assign.csv and roster.csv in reference/wildcard/f10/roster/ (run tools/f10_doctrines.py
first) and the template tools/f10_doctrines_page.html; writes reference/wildcard/f10/roster/doctrines.html.
"""
import collections
import csv
import json
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent / "reference" / "wildcard" / "f10" / "roster"


def main():
    kinds = list(csv.DictReader(open(ROOT / "doctrines.csv", encoding="utf-8")))
    assign = list(csv.DictReader(open(ROOT / "assign.csv", encoding="utf-8")))
    roster = {r["form_id"]: r for r in csv.DictReader(open(ROOT / "roster.csv", encoding="utf-8"))}
    used = [x for x in assign if x["in_use"]]
    by_kind = collections.defaultdict(list)
    for x in used:
        by_kind[x["kind"]].append(x)

    order = [k["kind"] for k in kinds]
    beast_from, beast_to = order.index("deathclaw"), order.index("creature_default")
    rows = []
    for i, k in enumerate(kinds):
        g = by_kind.get(k["kind"], [])
        conf = collections.Counter(x["confidence"] for x in g)
        four = [x for x in g if x["confidence"] == "4"]
        n43 = sum(1 for x in four if x["conf_f10"] == "3")
        kept_script = sum(1 for x in four if x["conf_f10"] == "4" and roster[x["form_id"]]["script"])
        kept_quest = sum(1 for x in four if x["conf_f10"] == "4" and not roster[x["form_id"]]["script"]
                         and roster[x["form_id"]]["named_by_quest"])
        ex, seen = [], set()
        for x in g:
            nm = x["name"]
            if not nm or nm.startswith("LVL:") or nm in seen:
                continue
            seen.add(nm)
            ex.append(nm)
            if len(ex) == 6:
                break
        if k["kind"].startswith("n_"):
            grp = "named"
        elif k["mode"] == "none":
            grp = "mind"
        elif beast_from <= i <= beast_to:
            grp = "beast"
        else:
            grp = "people"
        rows.append({"k": k["kind"], "mode": k["mode"], "c4": k.get("conf4", ""), "j": k["judgement"],
                     "n": k["nerve"], "r": k["recover"], "what": k["what"], "can": k["can_do"],
                     "why": k["reason"], "use": len(g), "conf": [conf.get(str(c), 0) for c in range(5)],
                     "n43": n43, "ks": kept_script, "kq": kept_quest, "four": len(four), "ex": ex, "grp": grp})

    data = {"rows": rows, "bases": len(assign), "used": len(used),
            "kinds": sum(1 for r in rows if r["grp"] != "named" and r["mode"] != "entry"),
            "named": sum(1 for r in rows if r["grp"] == "named")}
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = (TOOLS / "f10_doctrines_page.html").read_text("utf-8").replace("__DATA__", text)
    (ROOT / "doctrines.html").write_text(page, "utf-8")
    print("doctrines.html: %d rows, %d bytes" % (len(rows), len(page.encode("utf-8"))))


if __name__ == "__main__":
    main()
