r"""Stub test of build.py on made-up source files in a temporary folder (no real file read or written).

    python fixes/modern-settings/test_build.py

Cases: set_key changes one key's value and keeps CRLF ends, the spacing around '=' and every other byte; a missing
key, a key that repeats in its section and a missing section stop it; the same key in another section is left alone.
The steps: t1 must be named, --jdc goes with t2 only, a --jdc value outside D5's ranges or min not below max stops.
The build: t1 gives MUX.ini's bytes, the new MU_MUX.ini and ccc_prefs.ini with AntiOverlap=1 only; t2 the three JDC
values only; t3 and t5 their keys. A source with another hash stops the build before anything is written. Install
writes the files, status then reads equal; a changed or an extra file makes status differ; a build of fewer steps
deletes the files of the others and their empty folders, keeps meta.ini at the top, and status reads equal again.
The probe: it goes with t1 or alone (t2 without t1 still stops); its files come from the probe folder with CRLF
ends whatever the folder's ends are; a missing file and an extra file in that folder stop the build; a build of
t1 alone deletes the probe's files, and a build of the probe alone deletes t1's.
Step back (D18): --back goes with it and it needs --back; the probe and back alone need no t1; groups and paths
resolve without case (set only with its steps built; an unknown name stops); BACK holds 3 prefabs, 7 jdc and 30 vui
paths, none of them the HUD pair or MUX.ini; the build puts needs-on's winner's bytes at each path; set leaves
MU_MUX.ini, ccc_prefs.ini and JustMods.ini out and keeps MUX.ini; one set path leaves only that file out; a source
with another hash stops; status knows the step; a build without back deletes the put-back files.
Step c (D21): it needs t1; the built Dynamic_Controller_Mod.ini has Hold_Active and the [Buttons] keys not ending
in c or k at 0 and every other byte kept ([Items] too); status knows the step; no [Buttons] or a source with another
hash stops; a build without c deletes the file.
Step pad (D23): --pad goes with it and it needs --pad; pad with c, another value and pad without t1 stop; rb, b and
rbh change 4, 1 and 5 lines, the named ones, and RB's pair and Button_Timer stand; the six copies are their
sources' bytes beside t1 and the probe; status knows each value and names the file of another; --check names the
sources; a made file without RB's value, a missing named key and a copy with another hash stop; a build without pad
deletes its seven files.
Step cure (D27 to D29): --mode goes with it (2 by default, 0 to 3), and --fix (0 by default, 0 or 1); it needs t1, or
the probe alone with it (M1-0); the plugin's bytes and a CRLF ini with iMode, iMaxPasses=12, bWatch=1 and
bFixEmptyTest beside t1, t2 and the probe, every other file as before; status names the DLL's hash, the mode, the
watch and the fix's key, and an ini of another mode or fix value; N1's and L3's builds; `probe,cure --mode 3` writes
mode 3 without t1's files; a missing plugin stops; a build without cure deletes both files and is byte for byte the
build of before. D30: the DLL is zMUAnimList.dll and the ini keeps its name; a MUAnimList.dll left in the mod is
named by status (1) and deleted by an install.
"""
import io
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as b  # noqa: E402

fails = []


def check(cond, text):
    print(("PASS " if cond else "FAIL ") + text)
    if not cond:
        fails.append(text)


def stops(fn, *args) -> str | None:
    try:
        fn(*args)
    except b.Fail as e:
        return str(e)
    return None


def quiet(fn, *args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        r = fn(*args)
    return r, buf.getvalue()


# ---- set_key
ini = b"[Interface]\r\nAntiOverlap=0\r\nOther=5\r\n\r\n[More]\r\nAntiOverlap=7\r\n"
got = b.set_key(ini, "Interface", "AntiOverlap", "1")
check(got == ini.replace(b"AntiOverlap=0", b"AntiOverlap=1"), f"one key set, CRLF and the rest kept: {got!r}")
spaced = b"[Tweaks]\r\nbX = 1\r\n"
check(b.set_key(spaced, "tweaks", "bx", "0") == b"[Tweaks]\r\nbX = 0\r\n", "spacing kept, names without case")
lf = b"[JDC]\nJDCWidth=3\nJDCLengthMin=8\n"
check(b.set_key(lf, "JDC", "JDCWidth", "8") == b"[JDC]\nJDCWidth=8\nJDCLengthMin=8\n", "LF ends kept")
e = stops(b.set_key, ini, "Interface", "Missing", "1")
check(e is not None and "0 times" in e, f"a missing key stops: {e}")
e = stops(b.set_key, b"[A]\r\nk=1\r\nk=2\r\n", "A", "k", "3")
check(e is not None and "2 times" in e, f"a repeated key stops: {e}")
e = stops(b.set_key, ini, "Nope", "AntiOverlap", "1")
check(e is not None and "[Nope] stands 0 times" in e, f"a missing section stops: {e}")
check(b.set_key(ini, "More", "AntiOverlap", "9").count(b"AntiOverlap=0") == 1, "the other section's key is left")

# ---- steps
check(b.parse_steps("t1", None) == ["t1"], "t1 alone")
check(b.parse_steps("t1,t2,t3", [12, 36, 6]) == ["t1", "t2", "t3"], "t1,t2,t3 with --jdc")
check(b.parse_steps("probe", None) == ["probe"], "the probe alone")
check(b.parse_steps("t1,t2,probe", [8, 24, 6]) == ["t1", "t2", "probe"], "t1,t2,probe")
e = stops(b.parse_steps, "t2,probe", [8, 24, 6])
check(e is not None and "t1 must be named" in e, f"t2 with the probe but without t1 stops: {e}")
for arg, jdc, want in (("t3", None, "t1 must be named"), ("t1,t2", None, "--jdc goes with step t2"),
                       ("t1", [12, 36, 6], "--jdc goes with step t2"), ("t1,t2", [8, 24, 3], "width 3 is outside"),
                       ("t1,t2", [20, 48, 8], "min 20 is outside"), ("t1,t2", [16, 80, 8], "max 80 is outside"),
                       ("t1,t9", None, "no step")):
    e = stops(b.parse_steps, arg, jdc)
    check(e is not None and want in e, f"--steps {arg} --jdc {jdc} stops: {e}")

# ---- step back: names
check(b.parse_steps("probe,back", None) == ["probe", "back"], "the probe and back alone")
check(len([r for r in b.BACK if r[0] == "prefabs"]) == 3 and len([r for r in b.BACK if r[0] == "jdc"]) == 7
      and len([r for r in b.BACK if r[0] == "vui"]) == 30, "BACK: 3 prefabs, 7 jdc, 30 vui")
lows = [r[1].lower() for r in b.BACK]
check(len(set(lows)) == 40 and not any(x.endswith(("hud_main_menu.xml", "vats_menu.xml", "mux.ini")) for x in lows),
      "BACK: 40 distinct paths, no HUD pair, no MUX.ini")
e = stops(b.parse_back, None, ["probe", "back"])
check(e is not None and "back needs --back" in e, f"back without --back stops: {e}")
e = stops(b.parse_back, "jdc", ["t1"])
check(e is not None and "--back goes with step back" in e, f"--back without back stops: {e}")
got = b.parse_back("PREFABS, jdc", ["probe", "back"])
check(len(got) == 10 and got[0] == b.BACK[0][1], f"groups without case, in BACK's order: {len(got)}")
got = b.parse_back(r"menus/prefabs/jlm/JLM.xml", ["probe", "back"])
check(got == [r"menus\prefabs\JLM\JLM.xml"], f"a path with / and another case: {got}")
e = stops(b.parse_back, "set", ["probe", "back"])
check(e is not None and "is out already" in e, f"set without t1 stops: {e}")
e = stops(b.parse_back, "set", ["t1", "back"])
check(e is not None and "JustMods.ini: step t2" in e, f"set with t1 but not t2 stops at JustMods.ini: {e}")
got = b.parse_back("set", ["t1", "t2", "back"])
check(got == [b.P_STEWIE, b.P_CCC, b.P_JM], f"set: the three setting files: {got}")
e = stops(b.parse_back, "menus,jdc", ["probe", "back"])
check(e is not None and "neither a group" in e, f"an unknown name stops: {e}")

# ---- the build on stub sources
d = Path(tempfile.mkdtemp(prefix="modern_settings_stub_"))
real_sources, real_ccc, real_copies = dict(b.SOURCES), b.CCC_MODERN_SHA256, b.PAD_COPIES
try:
    srcs = {"mux": b"[Reset]\r\nx=1\r\n[Preset4]\r\nbValue1=0\r\n",
            "ccc": b"[Interface]\r\nAltStyle=1\r\n[Optional]\r\nAntiOverlap=0\r\nShowBar=1\r\n",
            "jm": b"[JustMods]\r\nJWHEnabled=0\r\n[JDC]\r\nJDCModeHolstered=0\r\nJDCLengthMin=8\r\nJDCLengthMax=24\r\n"
                  b"JDCWidth=3\r\nJDCOffsetMin=0\r\n",
            "sat": b"[SETTINGS]\r\n  ;Adds blur.\r\nbRadialBlur=1\r\n\r\n  ;Fade.\r\nbFadeInFromBlack=0\r\n",
            "efov": b"[FOV]\r\n1stPerson=90\r\nISAdjust=100\r\nViewmodel=90\r\nPipboy=57\r\n\r\n[ScopeSwitching]\r\n"
                    b"RemoveZoom=1\r\nNotifications=0\r\n"}
    for k, data in srcs.items():
        rel = f"mods\\src\\{k}.ini"
        p = d / "mods" / "src" / f"{k}.ini"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        b.SOURCES[k] = (rel, len(data), b.sha(data))
    b.CCC_MODERN_SHA256 = b.sha(srcs["ccc"].replace(b"AntiOverlap=0", b"AntiOverlap=1"))
    root = str(d)
    src, out = b.build_real(root, ["t1"], None)
    check(sorted(out) == sorted([b.P_MUX, b.P_STEWIE, b.P_CCC]), f"t1: three files: {sorted(out)}")
    check(out[b.P_MUX] == srcs["mux"], "MUX.ini is the source's bytes")
    check(b"[Tweaks]\r\nbArmorConditionLabel = 0\r\n" in out[b.P_STEWIE] and out[b.P_STEWIE].endswith(b"\r\n"),
          "MU_MUX.ini sets bArmorConditionLabel = 0 with CRLF")
    check(b.changed_lines(srcs["ccc"], out[b.P_CCC]) == ["line 4: 'AntiOverlap=0' -> 'AntiOverlap=1'"],
          "ccc_prefs.ini: only AntiOverlap changes")
    _, out2 = b.build_real(root, ["t1", "t2", "t3", "t5"], [16, 48, 8])
    check(b.changed_lines(srcs["jm"], out2[b.P_JM]) == ["line 5: 'JDCLengthMin=8' -> 'JDCLengthMin=16'",
                                                         "line 6: 'JDCLengthMax=24' -> 'JDCLengthMax=48'",
                                                         "line 7: 'JDCWidth=3' -> 'JDCWidth=8'"],
          f"t2: the three JDC values only: {b.changed_lines(srcs['jm'], out2[b.P_JM])}")
    check(b.changed_lines(srcs["sat"], out2[b.P_SAT]) == ["line 3: 'bRadialBlur=1' -> 'bRadialBlur=0'"],
          "t3: blur off, the fade already 0")
    check(len(b.changed_lines(srcs["efov"], out2[b.P_EFOV])) == 4 and b"Notifications=1" in out2[b.P_EFOV]
          and b"ISAdjust=0" in out2[b.P_EFOV] and b"1stPerson=90" in out2[b.P_EFOV], "t5: four keys")
    # another hash stops; nothing written
    (d / "mods" / "src" / "ccc.ini").write_bytes(srcs["ccc"] + b"x")
    rc, txt = quiet(b.main, ["--steps", "t1", "--root", root])
    check(rc == 2 and "is not the file read" in txt and not (d / "mods" / b.MOD).exists(),
          f"a source with another hash stops, nothing written: {txt.strip()}")
    (d / "mods" / "src" / "ccc.ini").write_bytes(srcs["ccc"])
    # install, status
    real_running = b.running
    b.running = lambda: []
    rc, txt = quiet(b.main, ["--steps", "t1,t2,t3,t5", "--jdc", "16", "48", "8", "--root", root])
    dst = d / "mods" / b.MOD
    check(rc == 0 and (dst / b.P_JM).is_file() and (dst / b.P_STEWIE).is_file(), f"install: {txt.strip()[-120:]}")
    (dst / "meta.ini").write_bytes(b"[General]\n")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,t3,t5", "--jdc", "16", "48", "8", "--status", "--root", root])
    check(rc == 0 and "the installed mod is the build" in txt, f"status equal, meta.ini left out: {txt.strip()}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,t3,t5", "--jdc", "12", "36", "6", "--status", "--root", root])
    check(rc == 1 and "differs: Config\\JustMods.ini" in txt, "status names a file built with other values")
    (dst / "Config" / "extra.ini").write_bytes(b"x")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,t3,t5", "--jdc", "16", "48", "8", "--status", "--root", root])
    check(rc == 1 and "not of the build: Config\\extra.ini" in txt, "status names an extra file")
    rc, txt = quiet(b.main, ["--steps", "t1", "--root", root])
    check(rc == 0 and "deleted Config\\JustMods.ini" in txt and "deleted Config\\extra.ini" in txt
          and not (dst / b.P_EFOV).exists() and (dst / "meta.ini").is_file(), f"a t1 build deletes the rest: {txt}")
    rc, txt = quiet(b.main, ["--steps", "t1", "--status", "--root", root])
    check(rc == 0, "status equal after the t1 build")
    b.running = lambda: ["ModOrganizer.exe"]
    before = (dst / b.P_CCC).read_bytes()
    rc, txt = quiet(b.main, ["--steps", "t1,t3", "--root", root])
    check(rc == 2 and "ModOrganizer.exe" in txt and not (dst / b.P_SAT).exists() and (dst / b.P_CCC).read_bytes()
          == before, "MO2 running: nothing written")
    # the probe
    pd = d / "probe"
    for i, rel in enumerate(b.PROBE_FILES):
        q = pd / rel.replace("\\", "/")
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_bytes(f"; probe file {i}\nBegin Function {{}}\r\nEnd\n".encode())
    b.running = lambda: []
    probe = ["--probe-dir", str(pd)]
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--root", root] + probe)
    gr = dst / b.PROBE_FILES[0]
    check(rc == 0 and gr.is_file() and (dst / b.P_JM).is_file() and (dst / b.P_MUX).is_file(),
          f"t1,t2,probe installs both: {txt.strip()[-120:]}")
    got = gr.read_bytes()
    check(got == b"; probe file 0\r\nBegin Function {}\r\nEnd\r\n", f"a probe file with CRLF ends: {got!r}")
    check(all((dst / r).is_file() for r in b.PROBE_FILES), "all the probe's files installed")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--status", "--root", root] + probe)
    check(rc == 0, f"status equal with the probe: {txt.strip()[-80:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2", "--jdc", "8", "24", "6", "--status", "--root", root] + probe)
    check(rc == 1 and "not of the build: NVSE" in txt, "status without the probe names its files")
    rc, txt = quiet(b.main, ["--steps", "probe", "--root", root] + probe)
    check(rc == 0 and "deleted Config\\JustMods.ini" in txt and not (dst / b.P_MUX).exists() and gr.is_file()
          and (dst / "meta.ini").is_file(), f"the probe alone deletes t1's files: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, ["--steps", "probe", "--status", "--root", root] + probe)
    check(rc == 0, "status equal for the probe alone")
    rc, txt = quiet(b.main, ["--steps", "t1", "--root", root] + probe)
    check(rc == 0 and not gr.exists() and not (dst / "NVSE" / "user_defined_functions").exists()
          and (dst / b.P_MUX).is_file(), "a t1 build deletes the probe's files and their folders")
    (pd / b.PROBE_FILES[-1]).unlink()
    rc, txt = quiet(b.main, ["--steps", "t1,probe", "--root", root] + probe)
    check(rc == 2 and "no probe file" in txt and not gr.exists(), f"a missing probe file stops: {txt.strip()}")
    (pd / b.PROBE_FILES[-1]).write_bytes(b"x\r\n")
    (pd / "NVSE" / "plugins" / "scripts" / "gr_Other.txt").write_bytes(b"x")
    rc, txt = quiet(b.main, ["--steps", "t1,probe", "--root", root] + probe)
    check(rc == 2 and "not in PROBE_FILES" in txt and not gr.exists(), f"an extra probe file stops: {txt.strip()}")
    # step back on stub sources: one file of each group
    (pd / "NVSE" / "plugins" / "scripts" / "gr_Other.txt").unlink()
    real_back = b.BACK
    stub_back, back_bytes = [], {}
    for grp in ("prefabs", "jdc", "vui"):
        for i, row in enumerate([r for r in real_back if r[0] == grp][:2]):
            data = f"needs-on {grp} {i}\r\n".encode()
            src = f"mods\\win{grp}\\{row[1]}"
            q = d / src.replace("\\", "/")
            q.parent.mkdir(parents=True, exist_ok=True)
            q.write_bytes(data)
            stub_back.append((grp, row[1], src, len(data), b.sha(data)))
            back_bytes[row[1]] = data
    b.BACK = tuple(stub_back)
    rc, txt = quiet(b.main, ["--steps", "probe,back", "--back", "prefabs,jdc,vui", "--root", root] + probe)
    check(rc == 0 and all((dst / r).read_bytes() == v for r, v in back_bytes.items()) and gr.is_file()
          and not (dst / b.P_MUX).exists() and "put back: the bytes of mods\\winjdc" in txt,
          f"leg K's build: the probe and needs-on's bytes at every path: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, ["--steps", "probe,back", "--back", "prefabs,jdc,vui", "--status", "--root", root] + probe)
    check(rc == 0 and "is the build" in txt, f"status knows step back: {txt.strip()[-80:]}")
    rc, txt = quiet(b.main, ["--steps", "probe,back", "--back", "prefabs", "--status", "--root", root] + probe)
    check(rc == 1 and "not of the build: textures" in txt, "status with fewer groups names the others' files")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe,back", "--jdc", "8", "24", "6", "--back", "prefabs,set",
                             "--root", root] + probe)
    pref = [r for r in back_bytes if r.lower().startswith("menus\\prefabs")]
    check(rc == 0 and (dst / b.P_MUX).is_file() and not (dst / b.P_JM).exists() and not (dst / b.P_CCC).exists()
          and not (dst / b.P_STEWIE).exists() and all((dst / r).is_file() for r in pref)
          and not any((dst / r).exists() for r in back_bytes if r not in pref)
          and "left out of the build" in txt, f"prefabs and set back with t1,t2: {txt.strip()[-200:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe,back", "--jdc", "8", "24", "6", "--back", r"Config\JustMods.ini",
                             "--root", root] + probe)
    check(rc == 0 and not (dst / b.P_JM).exists() and (dst / b.P_CCC).is_file() and (dst / b.P_STEWIE).is_file()
          and not any((dst / r).exists() for r in back_bytes), f"one set path: only that file out: {txt.strip()[-120:]}")
    k = stub_back[0]
    (d / k[2]).write_bytes(b"other\r\n")
    before = sorted(p.name for p in dst.rglob("*"))
    rc, txt = quiet(b.main, ["--steps", "probe,back", "--back", "prefabs", "--root", root] + probe)
    check(rc == 2 and "is not the file read" in txt and sorted(p.name for p in dst.rglob("*")) == before,
          f"a back source with another hash stops, nothing written: {txt.strip()[-120:]}")
    (d / k[2]).write_bytes(back_bytes[k[1]])
    rc, txt = quiet(b.main, ["--steps", "probe,back", "--back", "vui", "--root", root] + probe)
    rc, txt = quiet(b.main, ["--steps", "t1,probe", "--root", root] + probe)
    check(rc == 0 and not any((dst / r).exists() for r in back_bytes) and not (dst / "Menus").exists()
          and not (dst / "menus").exists(), f"a build without back deletes the put-back files: {txt.strip()[-120:]}")
    b.BACK = real_back
    # step c: Dynamic Controller's settings made idle
    dcm = (b"[Options]\r\nButton_Timer=13\r\nHold_Active=1\r\n[Items]\r\nH_Key=1\r\n[Buttons]\r\nbLB=1\r\nbLBc=13\r\n"
           b"bLBk=45\r\nhLB=2\r\nhdLB=0\r\nbSelect=3\r\nbSelectc=13\r\nbB = 1\r\nbBk=0\r\n")
    p = d / "mods" / "src" / "dcm.ini"
    p.write_bytes(dcm)
    b.SOURCES["dcm"] = (r"mods\src\dcm.ini", len(dcm), b.sha(dcm))
    e = stops(b.parse_steps, "probe,c", None)
    check(e is not None and "t1 must be named" in e, f"c without t1 stops: {e}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe,c", "--jdc", "8", "24", "6", "--root", root] + probe)
    got = (dst / b.P_DCM).read_bytes() if (dst / b.P_DCM).is_file() else b""
    lines = b.changed_lines(dcm, got)
    check(rc == 0 and lines == ["line 3: 'Hold_Active=1' -> 'Hold_Active=0'", "line 7: 'bLB=1' -> 'bLB=0'",
                                "line 10: 'hLB=2' -> 'hLB=0'", "line 12: 'bSelect=3' -> 'bSelect=0'",
                                "line 14: 'bB = 1' -> 'bB = 0'"],
          f"c: Hold_Active and the [Buttons] action keys at 0, H_Key and c/k keys kept: {lines}")
    check(f"{b.SOURCES['dcm'][0]} with line 3" in txt, f"c: say names the source: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe,c", "--jdc", "8", "24", "6", "--status", "--root", root] + probe)
    check(rc == 0 and "is the build" in txt, f"status knows step c: {txt.strip()[-80:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--status", "--root", root] + probe)
    check(rc == 1 and "not of the build: Config\\Dynamic_Controller_Mod.ini" in txt, "status without c names its file")
    e = stops(b.idle_dcm, b"[Options]\r\nHold_Active=1\r\n")
    check(e is not None and "[Buttons] stands 0 times" in e, f"no [Buttons] stops: {e}")
    p.write_bytes(dcm + b"x")
    rc, txt = quiet(b.main, ["--steps", "t1,c", "--root", root] + probe)
    check(rc == 2 and "is not the file read" in txt and (dst / b.P_JM).is_file(),
          f"a dcm source with another hash stops, nothing written: {txt.strip()[-120:]}")
    p.write_bytes(dcm)
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--root", root] + probe)
    check(rc == 0 and not (dst / b.P_DCM).exists() and "deleted Config\\Dynamic_Controller_Mod.ini" in txt,
          "a build without c deletes its file")
    # step pad (D23): the made file per --pad and MU Pad Tap's six files byte for byte
    pdcm = (b"[Options]\r\nButton_Timer=13\r\nHold_Active=1\r\n[Items]\r\nH_Key=1\r\n[Buttons]\r\nbLB=1\r\nbLBk=45\r\n"
            b"hLB=2\r\ndLB=1\r\nhdLB=0\r\nbRB=2\r\nbRBk=100\r\nhRB=2\r\nhRBk=45\r\nhLS=3\r\nbB=1\r\nbBk=0\r\nhB=0\r\n")
    p.write_bytes(pdcm)
    b.SOURCES["dcm"] = (r"mods\src\dcm.ini", len(pdcm), b.sha(pdcm))
    stub_copies, copy_bytes = [], {}
    for i, row in enumerate(real_copies):
        data = f"pad tap file {i}\r\n".encode()
        src = f"mods\\padtap\\{row[0]}"
        q = d / src.replace("\\", "/")
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_bytes(data)
        stub_copies.append((row[0], src, len(data), b.sha(data)))
        copy_bytes[row[0]] = data
    b.PAD_COPIES = tuple(stub_copies)
    check(len(real_copies) == 6 and b.P_DCM not in [r[0] for r in real_copies], "PAD_COPIES: six files, not the ini")
    for arg, pad, want in (("t1,pad", None, "pad needs --pad"), ("t1", "rb", "--pad goes with step pad"),
                           ("t1,c,pad", "rb", "never built together"), ("t1,pad", "lb", "the values are")):
        e = stops(b.parse_pad, pad, b.parse_steps(arg, None))
        check(e is not None and want in e, f"--steps {arg} --pad {pad} stops: {e}")
    e = stops(b.parse_steps, "probe,pad", None)
    check(e is not None and "t1 must be named" in e, f"pad without t1 stops: {e}")
    want_lines = {
        "rb": ["line 7: 'bLB=1' -> 'bLB=0'", "line 9: 'hLB=2' -> 'hLB=0'", "line 10: 'dLB=1' -> 'dLB=0'",
               "line 17: 'bB=1' -> 'bB=0'"],
        "b": ["line 17: 'bB=1' -> 'bB=0'"],
        "rbh": ["line 3: 'Hold_Active=1' -> 'Hold_Active=0'", "line 7: 'bLB=1' -> 'bLB=0'",
                "line 9: 'hLB=2' -> 'hLB=0'", "line 10: 'dLB=1' -> 'dLB=0'", "line 17: 'bB=1' -> 'bB=0'"]}
    for pad, lines_want in want_lines.items():
        args = ["--steps", "t1,t2,probe,pad", "--pad", pad, "--jdc", "8", "24", "6", "--root", root] + probe
        rc, txt = quiet(b.main, args)
        got = (dst / b.P_DCM).read_bytes() if (dst / b.P_DCM).is_file() else b""
        lines = b.changed_lines(pdcm, got)
        check(rc == 0 and lines == lines_want, f"pad {pad}: {len(lines_want)} changed lines, the named ones: {lines}")
        check(all(b.get_key(got, s, k) == v for s, k, v in b.PAD_KEEP), f"pad {pad}: RB's pair and the timer stand")
        check(all((dst / r).read_bytes() == v for r, v in copy_bytes.items()) and (dst / b.P_MUX).is_file()
              and gr.is_file(), f"pad {pad}: the six copies byte for byte beside t1 and the probe")
        rc, txt = quiet(b.main, args + ["--status"])
        check(rc == 0 and "is the build" in txt, f"status knows step pad {pad}: {txt.strip()[-80:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe,pad", "--pad", "rb", "--jdc", "8", "24", "6", "--status",
                             "--root", root] + probe)
    check(rc == 1 and "differs: Config\\Dynamic_Controller_Mod.ini" in txt, "status names the file of another --pad")
    rc, txt = quiet(b.main, ["--steps", "t1,pad", "--pad", "b", "--check", "--root", root])
    check(rc == 0 and "the bytes of mods\\padtap" in txt and "with line 17" in txt and "nothing written" in txt,
          f"--check names the copies' sources and the changed line: {txt.strip()[-160:]}")
    e = stops(b.pad_dcm, pdcm.replace(b"bRBk=100", b"bRBk=99"), "b")
    check(e is not None and "bRBk is '99'" in e, f"a made file without RB's value stops: {e}")
    e = stops(b.pad_dcm, pdcm.replace(b"dLB=1\r\n", b""), "rb")
    check(e is not None and "dLB stands 0 times" in e, f"a missing named key stops: {e}")
    k = stub_copies[2]
    (d / k[1]).write_bytes(b"other\r\n")
    before = sorted(str(x) for x in dst.rglob("*"))
    rc, txt = quiet(b.main, ["--steps", "t1,pad", "--pad", "rb", "--root", root])
    check(rc == 2 and "is not the file read on 2026-12-14" in txt and sorted(str(x) for x in dst.rglob("*")) == before,
          f"a pad copy with another hash stops, nothing written: {txt.strip()[-120:]}")
    (d / k[1]).write_bytes(copy_bytes[k[0]])
    # --pad-scripts off (D24's leg P4, Part 1h item 3): the four scripts out, the two settings files and the made file in
    check(set(b.PAD_SCRIPTS) <= {r[0] for r in real_copies} and len(b.PAD_SCRIPTS) == 4,
          "PAD_SCRIPTS: four of PAD_COPIES")
    for arg, ps, want in (("t1", "off", "goes with step pad"), ("t1,pad", "no", "the values are on, off")):
        e = stops(b.parse_pad_scripts, ps, b.parse_steps(arg, None))
        check(e is not None and want in e, f"--steps {arg} --pad-scripts {ps} stops: {e}")
    check(b.parse_pad_scripts(None, ["t1", "pad"]) is True and b.parse_pad_scripts("on", ["t1", "pad"]) is True
          and b.parse_pad_scripts("off", ["t1", "pad"]) is False, "--pad-scripts: on by default, on, off")
    args = ["--steps", "t1,t2,probe,pad", "--pad", "rbh", "--pad-scripts", "off", "--jdc", "8", "24", "6",
            "--root", root] + probe
    rc, txt = quiet(b.main, args)
    pads = sorted(r for r in copy_bytes if (dst / r).is_file()) + ([b.P_DCM] if (dst / b.P_DCM).is_file() else [])
    check(rc == 0 and len(pads) == 3 and not any((dst / r).exists() for r in b.PAD_SCRIPTS)
          and gr.is_file() and (dst / b.P_MUX).is_file(), f"pad-scripts off: three pad files, the probe and t1: {pads}")
    rc, txt = quiet(b.main, args + ["--status"])
    check(rc == 0 and "is the build" in txt, f"status knows --pad-scripts off: {txt.strip()[-80:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe,pad", "--pad", "rbh", "--jdc", "8", "24", "6", "--status",
                             "--root", root] + probe)
    check(rc == 1 and txt.count("missing: NVSE") == 4, f"status with the scripts on names the four: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--root", root] + probe)
    check(rc == 0 and not (dst / b.P_DCM).exists() and not any((dst / r).exists() for r in copy_bytes),
          "a build without pad deletes its seven files")
    # the refresh of D26 (Part 1k item 3): the real probe_refresh folder (read only) and stub folders
    check(b.parse_refresh(None, None, None, ["t1", "probe"]) is None, "no --refresh: none")
    check(b.parse_refresh(12.0, None, None, ["t1", "probe"]) == {"refresh": 12.0, "reload": 0.0, "candidate": 1},
          "--refresh 12.0: no second load, candidate 1")
    for args, want in (((None, 18.0, None, ["t1", "probe"]), "go with --refresh"),
                       ((None, None, 2, ["t1", "probe"]), "go with --refresh"),
                       ((12.0, None, None, ["t1"]), "goes with step probe"),
                       ((12.0, None, 3, ["t1", "probe"]), "the values are 1, 2"),
                       ((0.1, None, None, ["t1", "probe"]), "outside 0.5"),
                       ((1.0, 200.0, None, ["t1", "probe"]), "outside 5.0")):
        e = stops(b.parse_refresh, *args)
        check(e is not None and want in e, f"parse_refresh {args[:3]} stops: {e}")
    tmpl = (Path(b.REFRESH_DIR) / b.P_RF_RUNNER).read_bytes()
    check(b.refresh_values(tmpl) == {"refresh": 12.0, "reload": 0.0, "candidate": 1},
          f"the runner's template carries 12.0, 0, 1: {b.refresh_values(tmpl)}")
    base = ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--root", root] + probe
    _, plain = b.build_real(root, ["t1", "t2", "probe"], [8, 24, 6], str(pd))
    check(not any(r in plain for r in b.REFRESH_FILES)
          and all(plain[r] == v for r, v in b.read_probe(str(pd)).items()),
          "without --refresh: no refresh file, the probe's files byte for byte as read")
    rc, txt = quiet(b.main, base + ["--refresh", "12.0"])
    runner = dst / b.P_RF_RUNNER
    fn = dst / b.REFRESH_FILES[1]
    src_fn = (Path(b.REFRESH_DIR) / b.REFRESH_FILES[1]).read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    check(rc == 0 and runner.is_file() and fn.is_file() and fn.read_bytes() == src_fn
          and b.refresh_values(runner.read_bytes()) == {"refresh": 12.0, "reload": 0.0, "candidate": 1}
          and b"\r\n" in runner.read_bytes() and b"\n" not in runner.read_bytes().replace(b"\r\n", b""),
          f"--refresh 12.0 installs both files, CRLF, the values: {txt.strip()[-160:]}")
    check("candidate 1, second load at 0.0 s" in txt, "say names the runner's values")
    rc, txt = quiet(b.main, base + ["--refresh", "12.0", "--status"])
    check(rc == 0 and "installed refresh: at 12.0 s after every load line, candidate 1, second load at 0.0 s" in txt,
          f"status equal and names the values: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, base + ["--refresh", "1.0", "--reload", "18.0", "--status"])
    check(rc == 1 and "differs: NVSE\\plugins\\scripts\\gr_MUProbeRefresh.txt" in txt,
          "status names the runner built with other values")
    rc, txt = quiet(b.main, base + ["--refresh", "1.0", "--reload", "18.0", "--candidate", "2"])
    check(rc == 0 and b.refresh_values(runner.read_bytes()) == {"refresh": 1.0, "reload": 18.0, "candidate": 2},
          "--refresh 1.0 --reload 18.0 --candidate 2: the runner's values")
    rc, txt = quiet(b.main, base + ["--status"])
    check(rc == 1 and txt.count("not of the build: NVSE") == 2, "status without --refresh names the two files")
    rc, txt = quiet(b.main, base)
    check(rc == 0 and not runner.exists() and not fn.exists() and (dst / b.PROBE_FILES[0]).is_file(),
          "a build without --refresh deletes the two files and keeps the probe")
    rc, txt = quiet(b.main, base + ["--status"])
    check(rc == 0 and "installed refresh: none" in txt, "status: no refresh installed")
    rd = d / "probe_refresh"
    for rel in b.REFRESH_FILES:
        q = rd / rel.replace("\\", "/")
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_bytes((Path(b.REFRESH_DIR) / rel).read_bytes())
    rdir = ["--refresh-dir", str(rd)]
    (rd / b.P_RF_RUNNER).write_bytes(tmpl.replace(b'Player.AuxVarSetFlt "*_MUPR_RlAt" 0\r\n', b"")
                                     .replace(b'Player.AuxVarSetFlt "*_MUPR_RlAt" 0\n', b""))
    rc, txt = quiet(b.main, base + ["--refresh", "12.0"] + rdir)
    check(rc == 2 and "RlAt stands 0 times" in txt and not runner.exists(),
          f"a runner without the reload line stops, nothing written: {txt.strip()[-120:]}")
    (rd / b.P_RF_RUNNER).write_bytes(tmpl)
    (rd / "NVSE" / "extra.txt").write_bytes(b"x")
    rc, txt = quiet(b.main, base + ["--refresh", "12.0"] + rdir)
    check(rc == 2 and "not in REFRESH_FILES" in txt, f"an extra refresh file stops: {txt.strip()[-120:]}")
    (rd / "NVSE" / "extra.txt").unlink()
    # step cure (D27, Part 1l item 3): a stub plugin folder
    cd = d / "cure"
    dll = b"MZ" + bytes(range(256)) * 4
    (cd / "NVSE" / "Plugins").mkdir(parents=True)
    (cd / b.P_CURE_DLL).write_bytes(dll)
    cure = ["--cure-dir", str(cd)]
    check(b.parse_mode(None, ["t1"]) is None and b.parse_mode(None, ["t1", "cure"]) == 2
          and b.parse_mode(1, ["t1", "cure"]) == 1 and b.parse_mode(3, ["probe", "cure"]) == 3,
          "--mode: none without cure, 2 by default, the value given (3 too)")
    for args, want in (((1, ["t1"]), "goes with step cure"), ((4, ["t1", "cure"]), "the values are 0")):
        e = stops(b.parse_mode, *args)
        check(e is not None and want in e, f"parse_mode {args} stops: {e}")
    for steps in ("cure", "t2,cure", "back,cure"):
        e = stops(b.parse_steps, steps, [8, 24, 6] if "t2" in steps else None)
        check(e is not None and "t1 must be named" in e, f"{steps} without t1 stops: {e}")
    check(stops(b.parse_steps, "probe,cure", None) is None, "probe,cure without t1 is M1-0's build")
    before = {r: v for r, v in b.installed(str(dst)).items()}
    l1 = ["--steps", "t1,t2,probe,cure", "--jdc", "8", "24", "6", "--root", root] + probe + cure
    rc, txt = quiet(b.main, l1)
    ini = (dst / b.P_CURE_INI).read_bytes() if (dst / b.P_CURE_INI).is_file() else b""
    check(rc == 0 and (dst / b.P_CURE_DLL).read_bytes() == dll and b.get_key(ini, "Main", "iMode") == "2"
          and b.get_key(ini, "Main", "iMaxPasses") == "12" and b.get_key(ini, "Main", "bWatch") == "1"
          and b"\n" not in ini.replace(b"\r\n", b"")
          and (dst / b.PROBE_FILES[0]).is_file() and (dst / b.P_MUX).is_file(),
          f"cure: the DLL's bytes and the ini (mode 2, 12 passes, watch 1, CRLF) beside t1, t2 and the probe: "
          f"{txt.strip()[-160:]}")
    check("the cure's plugin" in txt and "iMode 2, iMaxPasses 12, bWatch 1, bFixEmptyTest 0" in txt,
          "say names the plugin, the mode and the fix's key")
    check(b.get_key(ini, "Main", "bFixEmptyTest") == "0", "without --fix the ini holds bFixEmptyTest=0")
    check(all(v == b.installed(str(dst)).get(r) for r, v in before.items()),
          "cure: every other file as before")
    rc, txt = quiet(b.main, l1 + ["--status"])
    check(rc == 0 and "installed cure: zMUAnimList.dll SHA-256 " + b.sha(dll)[:16] + ", mode 2, max passes 12, watch 1"
          ", fix 0" in txt and "old name" not in txt, f"status equal and names the cure: {txt.strip()[-160:]}")
    # D30 (Part 1n item 5a): the DLL's name of before, left in the mod, is named by status and deleted by an install
    check(b.P_CURE_DLL.endswith(r"\zMUAnimList.dll") and b.P_CURE_INI.endswith(r"\MUAnimList.ini"),
          "the DLL is zMUAnimList.dll, the ini keeps MUAnimList.ini")
    (dst / b.P_CURE_OLD).write_bytes(dll)
    rc, txt = quiet(b.main, l1 + ["--status"])
    check(rc == 1 and "old name in the mod: NVSE\\Plugins\\MUAnimList.dll" in txt
          and "not of the build: NVSE\\Plugins\\MUAnimList.dll" in txt,
          f"status names the old name and differs: {txt.strip()[-200:]}")
    rc, txt = quiet(b.main, l1)
    check(rc == 0 and not (dst / b.P_CURE_OLD).exists() and (dst / b.P_CURE_DLL).read_bytes() == dll
          and "deleted NVSE\\Plugins\\MUAnimList.dll" in txt, "an install deletes the old name, the new one stands")
    rc, txt = quiet(b.main, l1 + ["--status"])
    check(rc == 0 and "old name" not in txt, "status equal again after the install")
    # --fix (D29, Part 1n item 3)
    check(b.parse_fix(None, ["t1"]) is None and b.parse_fix(None, ["t1", "cure"]) == 0
          and b.parse_fix(1, ["t1", "cure"]) == 1 and b.parse_fix(0, ["probe", "cure"]) == 0,
          "--fix: none without cure, 0 by default, the value given")
    for args, want in (((1, ["t1"]), "goes with step cure"), ((2, ["t1", "cure"]), "the values are 0")):
        e = stops(b.parse_fix, *args)
        check(e is not None and want in e, f"parse_fix {args} stops: {e}")
    rc, txt = quiet(b.main, l1 + ["--fix", "1", "--status"])
    check(rc == 1 and "differs: NVSE\\Plugins\\MUAnimList.ini" in txt, "status names the ini of the other fix value")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--fix", "1", "--root", root] + probe)
    check(rc == 2 and "--fix goes with step cure" in txt, "--fix without cure stops")
    n1 = l1 + ["--mode", "3", "--fix", "1"]
    rc, txt = quiet(b.main, n1)
    ini = (dst / b.P_CURE_INI).read_bytes() if (dst / b.P_CURE_INI).is_file() else b""
    check(rc == 0 and b.get_key(ini, "Main", "iMode") == "3" and b.get_key(ini, "Main", "bFixEmptyTest") == "1"
          and b.get_key(ini, "Main", "bWatch") == "1" and b"\n" not in ini.replace(b"\r\n", b""),
          f"N1's build: mode 3, the fix on, CRLF: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, n1 + ["--status"])
    check(rc == 0 and ", mode 3, max passes 12, watch 1, fix 1" in txt, f"status of N1's build: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, l1 + ["--mode", "1", "--fix", "1"])
    ini = (dst / b.P_CURE_INI).read_bytes() if (dst / b.P_CURE_INI).is_file() else b""
    check(rc == 0 and b.get_key(ini, "Main", "iMode") == "1" and b.get_key(ini, "Main", "bFixEmptyTest") == "1",
          "L3's build: mode 1, the fix on")
    rc, txt = quiet(b.main, l1)
    check(rc == 0 and b.get_key((dst / b.P_CURE_INI).read_bytes(), "Main", "bFixEmptyTest") == "0",
          "back to L1's build: the fix off")
    rc, txt = quiet(b.main, l1 + ["--mode", "1", "--status"])
    check(rc == 1 and "differs: NVSE\\Plugins\\MUAnimList.ini" in txt, "status names the ini of another mode")
    rc, txt = quiet(b.main, l1 + ["--mode", "1"])
    check(rc == 0 and b.get_key((dst / b.P_CURE_INI).read_bytes(), "Main", "iMode") == "1", "--mode 1 writes iMode=1")
    rc, txt = quiet(b.main, l1 + ["--mode", "3"])
    check(rc == 0 and b.get_key((dst / b.P_CURE_INI).read_bytes(), "Main", "iMode") == "3", "--mode 3 writes iMode=3")
    # M1-0 of D28: the probe and the cure alone, mode 3, none of t1's files
    rc, txt = quiet(b.main, ["--steps", "probe,cure", "--mode", "3", "--root", root] + probe + cure)
    ini = (dst / b.P_CURE_INI).read_bytes() if (dst / b.P_CURE_INI).is_file() else b""
    check(rc == 0 and b.get_key(ini, "Main", "iMode") == "3" and (dst / b.P_CURE_DLL).read_bytes() == dll
          and (dst / b.PROBE_FILES[0]).is_file() and not (dst / b.P_MUX).exists(),
          f"probe,cure --mode 3: the plugin in mode 3 beside the probe, no t1 file: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, ["--steps", "probe,cure", "--mode", "3", "--status", "--root", root] + probe + cure)
    check(rc == 0 and ", mode 3, max passes 12, watch 1" in txt, f"status of M1-0's build: {txt.strip()[-160:]}")
    rc, txt = quiet(b.main, l1)
    check(rc == 0 and (dst / b.P_MUX).is_file(), "back to L1's build")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--status", "--root", root] + probe)
    check(rc == 1 and "not of the build: NVSE\\Plugins\\zMUAnimList.dll" in txt
          and "not of the build: NVSE\\Plugins\\MUAnimList.ini" in txt,
          "status without cure names its two files")
    (cd / b.P_CURE_DLL).unlink()
    rc, txt = quiet(b.main, l1)
    check(rc == 2 and "no plugin" in txt and (dst / b.P_CURE_DLL).is_file(),
          f"a missing plugin stops, nothing written: {txt.strip()[-120:]}")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--root", root] + probe)
    check(rc == 0 and not (dst / b.P_CURE_DLL).exists() and not (dst / b.P_CURE_INI).exists(),
          "a build without cure deletes its two files")
    rc, txt = quiet(b.main, ["--steps", "t1,t2,probe", "--jdc", "8", "24", "6", "--status", "--root", root] + probe)
    check(rc == 0 and "installed cure: none" in txt, "status: no cure installed")
    _, plain2 = b.build_real(root, ["t1", "t2", "probe"], [8, 24, 6], str(pd))
    check(plain2 == plain, "without cure the build is byte for byte as before")
    b.running = real_running
finally:
    b.SOURCES.clear()
    b.SOURCES.update(real_sources)
    b.CCC_MODERN_SHA256 = real_ccc
    b.PAD_COPIES = real_copies
    shutil.rmtree(d, ignore_errors=True)

print(f"\n{'ALL PASSED' if not fails else f'{len(fails)} FAILED'}")
sys.exit(1 if fails else 0)
