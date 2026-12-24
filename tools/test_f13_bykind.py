"""Test of tools/f13_bykind.py on a small made-up table, and a read of the real one.

    python tools/test_f13_bykind.py
"""
import contextlib
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import f13_bykind as bk  # noqa: E402

FAILS = []
TABLE = (b"; a table\n; K kind mode judgement nerve recover\n"
         b"K\tfiend\tfull\t0.2\t0.45\t0.2\n"
         b"K\traider\tfull\t0.3\t0.8\t0.35\r\n"
         b"K\tcivilian\tfull\t0.3\t1.6\t0.5\n"
         b"D\tcivilian\tcivilian\n"
         b"B\tFalloutNV.esm\t174084\tfiend\t-\r\n"
         b"C\tFalloutNV.esm\t08D424\traider\n"
         b"\n"
         b"T\t6\tcivilian")                       # no line end at the end
FIELDS = b"; a comment\nfiend\t25\t20\t20\t35\t0.5\t0.2\t0.9\nraider\t30\t25\t20\t25\t0.4\t0.3\t1\n"


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        FAILS.append(name)


def main():
    with tempfile.TemporaryDirectory() as d:
        table, fields = Path(d) / "table.txt", Path(d) / "fields.txt"

        def run(t, f, *more):
            table.write_bytes(t)
            fields.write_bytes(f)
            text = io.StringIO()
            with contextlib.redirect_stdout(text):
                code = bk.main(["--table", str(table), "--fields", str(fields), *more])
            return code, table.read_bytes(), text.getvalue()

        want = TABLE.replace(b"0.45\t0.2\n", b"0.45\t0.2\t25\t20\t20\t35\t0.5\t0.2\t0.9\n").replace(
            b"0.8\t0.35\r\n", b"0.8\t0.35\t30\t25\t20\t25\t0.4\t0.3\t1\r\n")
        code, once, text = run(TABLE, FIELDS)
        check("the two K lines get their seven fields, every other byte and each line end stays", code == 0 and once == want and
              "2 lines" in text)
        code, twice, text = run(once, FIELDS)
        check("a second run gives the same file", code == 0 and twice == once and " 0 lines" in text)
        code, new, _ = run(once, FIELDS.replace(b"0.9\n", b"1.1\n"))
        check("a changed value takes the old one's place", code == 0 and new == once.replace(b"0.2\t0.9\n", b"0.2\t1.1\n"))
        check("--check writes nothing: 1 when the table would change, 0 when not", run(TABLE, FIELDS, "--check")[:2] == (1, TABLE) and
              run(once, FIELDS, "--check")[:2] == (0, once))
        for name, t, f, what in (
                ("a kind the table lacks", TABLE, FIELDS + b"viper\t25\t25\t20\t30\t0.5\t0.3\t1\n", "does not have: viper"),
                ("a kind named twice", TABLE, FIELDS + b"fiend\t25\t20\t20\t35\t0.5\t0.2\t0.9\n", "named twice"),
                ("six values", TABLE, b"fiend\t25\t20\t20\t35\t0.5\t0.2\n", "7 fields"),
                ("a negative weight", TABLE, FIELDS.replace(b"\t35\t", b"\t-35\t"), "wait"),
                ("four weights of 0", TABLE, b"fiend\t0\t0\t0\t0\t0.5\t0.2\t0.9\n", "are 0"),
                ("a chance of 1.2", TABLE, FIELDS.replace(b"\t0.5\t", b"\t1.2\t"), "flank"),
                ("a patience of 0.2", TABLE, FIELDS.replace(b"\t0.9\n", b"\t0.2\n"), "patience"),
                ("a value that is no number", TABLE, FIELDS.replace(b"\t0.9\n", b"\tnan\n"), "patience"),
                ("a K line of seven fields", TABLE.replace(b"0.45\t0.2\n", b"0.45\t0.2\t1\n"), FIELDS, "7 fields"),
                ("a second K line of a kind", TABLE.replace(b"D\t", b"K\tfiend\tfull\t0.2\t0.45\t0.2\nD\t"), FIELDS, "second K line")):
            code, after, text = run(t, f)
            check("refused, nothing written: " + name, code == 1 and after == t and what in text)

    real, values = bk.TABLE.read_bytes(), bk.read_fields(bk.FIELDS.read_bytes())
    ks = [line.split(b"\t") for line in real.split(b"\n") if line.startswith(b"K\t")]
    check("the real table holds the values file's kinds (29) with thirteen fields, its other 65 with six", len(values) == 29 and
          {f[1].decode() for f in ks if len(f) == 13} == set(values) and sum(len(f) == 6 for f in ks) == 65 and
          bk.merge(real, values) == real)
    print(f"{'PASSED' if not FAILS else 'FAILED'}: {len(FAILS)} failed")
    return bool(FAILS)


if __name__ == "__main__":
    sys.exit(main())
