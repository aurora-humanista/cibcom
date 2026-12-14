"""Downloads the four public inputs into data/ (skips files already there).

Usage: python scripts/fetch.py [--data DIR]
"""
import argparse
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from closure.sources import SOURCES, TRU_MEMBER, validate_payload, write_atomic  # noqa: E402

USER_AGENT = "closure-br research prototype"


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args()
    args.data.mkdir(parents=True, exist_ok=True)
    for key, (name, url) in SOURCES.items():
        target = args.data / name
        if target.exists():
            print(f"{name}: already present")
            continue
        payload = download(url)
        try:
            if key == "tru":
                with zipfile.ZipFile(io.BytesIO(payload)) as z:
                    payload = z.read(TRU_MEMBER)
            validate_payload(key, payload)
        except (zipfile.BadZipFile, KeyError, ValueError) as e:
            print(f"{name}: bad download from {url} ({e}); nothing written", file=sys.stderr)
            return 1
        write_atomic(target, payload)
        print(f"{name}: {len(payload):,} bytes from {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
