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

# ---- the build on stub sources
d = Path(tempfile.mkdtemp(prefix="modern_settings_stub_"))
real_sources, real_ccc = dict(b.SOURCES), b.CCC_MODERN_SHA256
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
    b.running = real_running
finally:
    b.SOURCES.clear()
    b.SOURCES.update(real_sources)
    b.CCC_MODERN_SHA256 = real_ccc
    shutil.rmtree(d, ignore_errors=True)

print(f"\n{'ALL PASSED' if not fails else f'{len(fails)} FAILED'}")
sys.exit(1 if fails else 0)
