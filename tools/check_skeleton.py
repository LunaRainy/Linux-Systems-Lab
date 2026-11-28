#!/usr/bin/env python3
"""Check untouched learner stubs without certifying learner implementations.

An edited program is still compiled by CMake and must pass its separate strict
acceptance suite. This probe only recognizes the repository's explicit stub.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path


def check(binary, source, lab_id):
    """Return success only for a valid untouched stub or an edited source.

    The two source sentinels must be removed when implementing the assignment.
    An edited source is not run here because its input contract belongs to its
    acceptance tests, which must be invoked separately.
    """
    if not re.fullmatch(r"(?:0[1-9]|[1-4][0-9]|50)", lab_id):
        raise ValueError("lab id must be 01–50")
    source_text = Path(source).read_text(encoding="utf-8")
    binary = Path(binary).resolve()
    if not binary.is_file():
        raise ValueError(f"missing compiled student binary: {binary}")
    todo = f"TODO(LAB-{lab_id})" in source_text
    sentinel = any(marker in source_text for marker in
                   ("NOT_IMPLEMENTED", "UNIMPLEMENTED", "LSL_STUDENT_STUB"))
    if not (todo and sentinel):
        print(f"Lab {lab_id}: learner source edited; strict acceptance required")
        return
    result = subprocess.run([str(binary)], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=5, check=False)
    diagnostic = result.stderr.decode("utf-8", errors="replace")
    if result.returncode != 77:
        raise ValueError(f"Lab {lab_id}: untouched stub must exit 77, got "
                         f"{result.returncode}; stderr={diagnostic!r}")
    if not any(marker in diagnostic for marker in
               ("NOT_IMPLEMENTED", "UNIMPLEMENTED", "未实现")):
        raise ValueError(f"Lab {lab_id}: untouched stub lacks an explicit "
                         f"unimplemented stderr diagnostic: {diagnostic!r}")
    print(f"Lab {lab_id}: compilable stub explicitly reports unimplemented (77)")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--lab", required=True)
    args = parser.parse_args(argv)
    try:
        check(args.binary, args.source, args.lab)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"skeleton infrastructure error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
