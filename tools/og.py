"""tools/og.html'i assets/og.png'ye (1200x630) cevirir. Chrome ya da Edge gerekir.

Kullanim: python tools/og.py [--chrome <yol>]
"""
from __future__ import annotations

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent / "assets" / "og.png"
GUESSES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "chromium-browser",
]


def find_chrome(given: str | None) -> str | None:
    for c in ([given] if given else GUESSES):
        found = shutil.which(c) or (c if pathlib.Path(c).is_file() else None)
        if found:
            return found
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--chrome", help="Chrome/Chromium/Edge yolu")
    a = ap.parse_args()
    chrome = find_chrome(a.chrome)
    if not chrome:
        print("Hata: Chrome/Edge bulunamadi; --chrome ile yolunu ver.", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as prof:
        try:
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--user-data-dir=" + prof,
                            "--window-size=1200,630", "--screenshot=" + str(OUT), (HERE / "og.html").as_uri()],
                           check=True, capture_output=True, timeout=120)
        except (subprocess.SubprocessError, OSError) as err:
            print("Hata: Chrome calismadi: %s" % err, file=sys.stderr)
            return 1
    if not OUT.is_file() or OUT.stat().st_size == 0:
        print("Hata: og.png olusmadi.", file=sys.stderr)
        return 1
    print("assets/og.png hazir (%d bayt)" % OUT.stat().st_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
