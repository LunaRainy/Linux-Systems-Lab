"""Check a tutorial example against author-defined metadata, never student output."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", required=True, type=Path)
    parser.add_argument("--binary", required=True, type=Path)
    args = parser.parse_args()
    meta = json.loads(args.metadata.read_text(encoding="utf-8"))
    result = subprocess.run([str(args.binary.resolve())], capture_output=True, text=True, timeout=8)
    if result.returncode or meta["example_expected"] not in result.stdout:
        print(f"Lab {meta['id']} example mismatch: {result!r}", file=sys.stderr)
        return 1
    print(f"Lab {meta['id']}: example OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
