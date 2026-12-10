"""MU Pad Tap: the name check of aim-assist/check_names.py on this mod's script files.

    python pad-tap/check_names.py "C:\\Modlists\\FNV Wild Card\\mods"

Every word of the two files must be a declared variable, a keyword, or a command name found in one of the
installed script extender DLLs. It does not compile anything: only the game does.
"""
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location("aa_check_names", HERE.parent / "aim-assist" / "check_names.py")
assert spec is not None and spec.loader is not None
aa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aa)

setattr(aa, "FILES", [HERE / "mod/NVSE/user_defined_functions/MUPadTap/frame.txt",
                      HERE / "mod/NVSE/plugins/scripts/gr_MUPadTap.txt",
                      HERE / "mod/NVSE/user_defined_functions/MUPadTap/qs_frame.txt",
                      HERE / "mod/NVSE/plugins/scripts/gr_MUPadTapQS.txt"])

if __name__ == "__main__":
    aa.main()
