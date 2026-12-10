r"""Find the lines of a script function file that the game does not compile.

Only the game compiles script text, and xNVSE's precompile of NVSE\user_defined_functions writes one line per
file to nvse.log ("successfully precompiled" or "Failed to precompile"), with no reason. This tool cuts a
function file into many small probe files, so that one game start (to the main menu) gives pass or fail per
line.

    python aim-assist/probe_compile.py make <frame.txt> <mod dir> [--extra <file.txt> ...] [--scripts <gr_x.txt> ...]
    python aim-assist/probe_compile.py read <mod dir> <nvse.log> [<jip_ln_nvse.log>] [--out <report.txt>]

make writes a mod folder for MO2 (tick it in the profile, above everything else):
  NVSE/user_defined_functions/MUAAProbe/
    full.txt       the file as it is
    nocomment.txt  the file without comments
    declplain.txt  the declarations without "= 0"
    declfirst.txt  plain declarations before "Begin Function"
    e0.txt         an empty function
    pNNN.txt       the file's lines 1 to NNN, open blocks closed, "End": the first failing NNN is the first
                   line the game refuses
    sNNN.txt       the declarations and line NNN alone (an if or while with its closer): every refused line
    x_<name>.txt   each --extra file as it is (variants of a line, written by hand)
  NVSE/plugins/scripts/<each --scripts file>   more start scripts, as they are (a test that has to run)
  NVSE/plugins/scripts/gr_MUAAProbeA.txt, gr_MUAAProbeB.txt
                   JIP LN's script runner runs these at game start, before xNVSE's precompile. They call
                   CompileScript on full.txt (A) and on every non-prefix probe (B), so that a compile error
                   the game prints lands in jip_ln_nvse.log, and B writes 1 or 0 per probe into
                   Config/MUAAProbe.ini (section S1).
  Config/MUAAProbe.ini   empty; exists so that the game writes into the mod folder, not into overwrite
  probe_map.json         probe name -> line number and text

read prints, per probe kind, what failed, with the line's text, and the JIP log's lines about the probes.
"""
import argparse
import json
import re
import sys
from pathlib import Path

OPEN = {"if": "endif", "while": "loop", "foreach": "loop"}
CLOSE = {"endif", "loop"}
DECL = re.compile(r"^\s*(int|short|long|float|ref|reference|array_var|string_var)\s+(\w+)(\s*=\s*.+)?$", re.I)


def strip_comment(line: str) -> str:
    out, in_str = [], False
    for ch in line:
        if ch == '"':
            in_str = not in_str
        elif ch == ";" and not in_str:
            break
        out.append(ch)
    return "".join(out).rstrip()


def first_word(code: str) -> str:
    m = re.match(r"\s*(\w+)", code)
    return m.group(1).lower() if m else ""


def write(path: Path, lines):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(("\r\n".join(lines) + "\r\n").encode("ascii"))


def cmd_make(a):
    src = a.frame.read_text(encoding="ascii").splitlines()
    code = [strip_comment(ln) for ln in src]
    words = [first_word(c) for c in code]
    if words[0] != "begin" or "end" not in words:
        sys.exit("expected a file that starts with Begin Function and has an End")
    end_i = len(words) - 1 - words[::-1].index("end")
    decl_i = [i for i in range(1, end_i) if DECL.match(code[i])]
    last_decl = max(decl_i)
    if any(code[i].strip() and i not in decl_i for i in range(1, last_decl)):
        sys.exit("expected the declarations in one run after Begin Function")
    udf = a.mod / "NVSE" / "user_defined_functions" / "MUAAProbe"
    if udf.exists():
        for f in udf.glob("*.txt"):
            f.unlink()
    pmap = {}

    write(udf / "full.txt", src)
    write(udf / "nocomment.txt", [c for c in code if c.strip()])
    plain = [f"\t{m.group(1)} {m.group(2)}" for m in (DECL.match(code[i]) for i in decl_i) if m]
    body = [c for c in code[last_decl + 1:end_i] if c.strip()]
    write(udf / "declplain.txt", [code[0]] + plain + body + ["End"])
    write(udf / "declfirst.txt", [p.strip() for p in plain] + [code[0]] + body + ["End"])
    write(udf / "e0.txt", [code[0], "End"])
    for n in ("full", "nocomment", "declplain", "declfirst", "e0"):
        pmap[n] = {"line": 0, "text": n}

    # prefixes
    stack = []
    for i in range(1, end_i):
        w = words[i]
        if not code[i].strip():
            continue
        if w in OPEN:
            stack.append(OPEN[w])
        elif w in CLOSE:
            if not stack or stack.pop() != w:
                sys.exit(f"line {i + 1}: block structure")
        name = f"p{i + 1:03d}"
        write(udf / f"{name}.txt", src[:i + 1] + list(reversed(stack)) + ["End"])
        pmap[name] = {"line": i + 1, "text": code[i].strip()}
    if stack:
        sys.exit("open blocks at End")

    # single statements
    decls = [code[i] for i in decl_i]
    seen = {}
    for i in range(last_decl + 1, end_i):
        c = code[i].strip()
        w = words[i]
        if not c or w in ("else", "endif", "loop", "continue", "end"):
            continue
        if w == "elseif":
            c = "if" + c[len("elseif"):]
            w = "if"
        if c.lower() in seen:
            continue
        seen[c.lower()] = i
        lines = [code[0]] + decls + ["\t" + c]
        if w in OPEN:
            lines.append("\t" + OPEN[w])
        name = f"s{i + 1:03d}"
        write(udf / f"{name}.txt", lines + ["End"])
        pmap[name] = {"line": i + 1, "text": c}

    for x in a.extra or []:
        name = "x_" + x.stem
        write(udf / f"{name}.txt", x.read_text(encoding="ascii").splitlines())
        pmap[name] = {"line": 0, "text": f"extra {x.name}"}

    scr = a.mod / "NVSE" / "plugins" / "scripts"
    write(scr / "gr_MUAAProbeA.txt", ['ref rMUAAProbeA = CompileScript "MUAAProbe/full.txt"'])
    b = ["ref rMUAAProbeB"]
    for name in pmap:
        if name.startswith("p"):
            continue
        b.append(f'rMUAAProbeB = CompileScript "MUAAProbe/{name}.txt"')
        b.append(f'SetINIFloat "S1:{name}" (IsFormValid rMUAAProbeB) "MUAAProbe.ini"')
    b.append('SetINIFloat "S1:done" 1 "MUAAProbe.ini"')
    write(scr / "gr_MUAAProbeB.txt", b)
    for x in a.scripts or []:
        write(scr / x.name, x.read_text(encoding="ascii").splitlines())
    cfg = a.mod / "Config" / "MUAAProbe.ini"
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_bytes(b"")
    (a.mod / "probe_map.json").write_text(json.dumps(pmap, indent=1), encoding="utf-8")
    kinds = {k: sum(1 for n in pmap if n.startswith(k)) for k in ("p", "s", "x_")}
    print(f"{len(pmap)} probes in {udf}: {kinds['p']} prefixes, {kinds['s']} single lines, {kinds['x_']} extra")


def cmd_read(a):
    pmap = json.loads((a.mod / "probe_map.json").read_text(encoding="utf-8"))
    log = a.nvse.read_text(encoding="latin-1").splitlines()
    res = {}
    msgs = []
    for k, ln in enumerate(log):
        m = re.search(r"(successfully precompiled|Failed to precompile).*MUAAProbe[\\/](\w+)\.txt", ln)
        if m:
            res[m.group(2)] = m.group(1).startswith("success")
        elif "MUAAProbe" in ln or "nvseRuntimeScript" in ln:
            msgs.append(f"nvse.log {k + 1}: {ln}")
    out = []
    missing = [n for n in pmap if n not in res]
    out.append(f"nvse.log: {len(res)} probe lines, {sum(res.values())} compiled, "
               f"{sum(1 for v in res.values() if not v)} failed, {len(missing)} of the map not in the log")
    for n in ("e0", "full", "nocomment", "declplain", "declfirst"):
        out.append(f"  {n}: {'ok' if res.get(n) else 'FAILED' if n in res else 'not in the log'}")
    pf = sorted(n for n in res if re.fullmatch(r"p\d+", n) and not res[n])
    pk = sorted(n for n in res if re.fullmatch(r"p\d+", n) and res[n])
    if pf:
        out.append(f"prefixes: {len(pk)} ok, {len(pf)} failed; first failing {pf[0]} "
                   f"(line {pmap[pf[0]]['line']}: {pmap[pf[0]]['text']})")
        late_ok = [n for n in pk if n > pf[0]]
        if late_ok:
            out.append("  prefixes that compile after the first failing one: " + " ".join(late_ok[:40]))
    else:
        out.append(f"prefixes: all {len(pk)} ok")
    sf = sorted(n for n in res if re.fullmatch(r"s\d+", n) and not res[n])
    out.append(f"single lines: {sum(1 for n in res if re.fullmatch(r's\d+', n))} read, {len(sf)} failed")
    for n in sf:
        out.append(f"  {n}  line {pmap[n]['line']}: {pmap[n]['text']}")
    for n in sorted(n for n in res if n.startswith("x_")):
        out.append(f"extra {n}: {'ok' if res[n] else 'FAILED'}")
    out += msgs
    ini = a.mod / "Config" / "MUAAProbe.ini"
    if ini.exists() and ini.stat().st_size:
        sec, cur = {}, ""
        for ln in ini.read_text(encoding="latin-1").splitlines():
            if ln.startswith("["):
                cur = ln.strip("[] \t")
                sec[cur] = ""
            elif ln.strip() and cur:
                sec[cur] += ln.strip() + "\n"
        s1 = dict(re.findall(r"^(\w+)\s*=\s*(-?[\d.]+)", sec.get("S1", ""), re.M))
        for name, body in sec.items():
            if name != "S1":
                out.append(f"MUAAProbe.ini [{name}]: " + ", ".join(body.split()))
        diff = [n for n in s1 if n in res and (float(s1[n]) > 0) != res[n]]
        out.append(f"start script (before the precompile): {len(s1)} values, done={s1.get('done')}, "
                   f"{sum(1 for v in s1.values() if float(v) > 0)} valid; differ from the precompile: "
                   f"{' '.join(diff) if diff else 'none'}")
    else:
        out.append("start script: MUAAProbe.ini is empty (the script did not run, or wrote elsewhere)")
    if a.jip and a.jip.exists():
        j = a.jip.read_text(encoding="latin-1")
        blocks = [b.strip() for b in re.split(r"\n\s*\n", j) if "MUAAProbe" in b or "nvseRuntimeScript" in b]
        out.append(f"jip_ln_nvse.log: {len(blocks)} blocks about the probes")
        out += ["  " + b.replace("\n", " | ") for b in blocks[:80]]
    text = "\n".join(out)
    print(text)
    if a.out:
        a.out.write_text(text + "\n", encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("frame", type=Path)
    m.add_argument("mod", type=Path)
    m.add_argument("--extra", type=Path, nargs="*")
    m.add_argument("--scripts", type=Path, nargs="*")
    r = sub.add_parser("read")
    r.add_argument("mod", type=Path)
    r.add_argument("nvse", type=Path)
    r.add_argument("jip", type=Path, nargs="?")
    r.add_argument("--out", type=Path)
    a = p.parse_args()
    (cmd_make if a.cmd == "make" else cmd_read)(a)


if __name__ == "__main__":
    main()
