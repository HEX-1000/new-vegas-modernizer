"""Download files from MediaFire file pages into one folder, with a manifest.

Usage:
    python tools/mediafire_get.py --out <folder> [--list] <page url> [<page url> ...]

A page is a link of the form https://www.mediafire.com/file/<key>/<name>/file (or file_premium). The page is
read, the download button's address and the size it shows are taken from it, and the file is fetched with
curl (it goes on from a part file after a break). --list only prints names and sizes. Each finished file gets a
line in <folder>/manifest.tsv: name, bytes, SHA-256, page, time. A page without a download button (a removed
file, or a check for robots) is reported and skipped; nothing is tried to get past such a check.

Needs curl on the path; no packages. The files are data from outside: nothing in them is run here.
"""
import argparse
import hashlib
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"


def read_page(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def parse(html):
    """Return (direct address or None, size text)."""
    m = re.search(r'href="(https://download\d*\.mediafire\.com/[^"]+)"', html)
    s = re.search(r"Download\s*\(([^)]+)\)", html, re.I)
    return (m.group(1) if m else None), (s.group(1).strip() if s else "?")


def name_of(url):
    parts = [p for p in url.split("?")[0].split("/") if p]
    return parts[-2] if parts[-1] == "file" else parts[-1]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest().upper()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("pages", nargs="+")
    a = ap.parse_args()
    out = Path(a.out)
    if not a.list:
        out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for page in a.pages:
        name = name_of(page)
        if not re.fullmatch(r"[A-Za-z0-9._ +()\-]+", name):
            print("SKIP  %s: the name has characters that are not expected" % page, flush=True)
            failed += 1
            continue
        target = out / name
        if not a.list and target.is_file():
            print("HAVE  %s (%d bytes)" % (name, target.stat().st_size), flush=True)
            continue
        try:
            direct, size = parse(read_page(page))
        except Exception as e:  # noqa: BLE001
            print("FAIL  %s: the page was not read (%s)" % (name, e), flush=True)
            failed += 1
            continue
        if not direct:
            print("FAIL  %s: no download button on the page" % name, flush=True)
            failed += 1
            continue
        if a.list:
            print("%-40s %s" % (name, size), flush=True)
            continue
        part = out / (name + ".part")
        print("GET   %s (%s)" % (name, size), flush=True)
        code = 1
        for attempt in range(3):
            code = subprocess.call(["curl", "-L", "--fail", "-sS", "-C", "-", "-A", AGENT, "--retry", "3",
                                    "--connect-timeout", "30", "-o", str(part), direct])
            if code == 0:
                break
            time.sleep(5)
            try:
                direct = parse(read_page(page))[0] or direct   # the address can run out; take a new one
            except Exception:  # noqa: BLE001
                pass
        if code != 0 or not part.is_file():
            print("FAIL  %s: curl ended with %d" % (name, code), flush=True)
            failed += 1
            continue
        head = part.read_bytes()[:8] if part.stat().st_size < 1 << 20 else open(part, "rb").read(8)
        if head[:5].lower() in (b"<!doc", b"<html"):
            print("FAIL  %s: the answer is a web page, not the file" % name, flush=True)
            failed += 1
            continue
        part.rename(target)
        digest = sha256(target)
        with open(out / "manifest.tsv", "a", encoding="utf-8") as f:
            f.write("%s\t%d\t%s\t%s\t%s\n" % (name, target.stat().st_size, digest, page,
                                              time.strftime("%Y-%m-%d %H:%M:%S")))
        print("OK    %s %d bytes, SHA-256 %s" % (name, target.stat().st_size, digest[:16]), flush=True)
    print("DONE, %d failed" % failed, flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
