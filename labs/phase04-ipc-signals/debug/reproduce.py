"""Compile isolated training fault and verify its bounded observable symptom."""
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from support import run_bounded

with tempfile.TemporaryDirectory(prefix="lsl-fault04-") as directory:
    binary = Path(directory) / "channel"
    source = Path(__file__).with_name("channel.c")
    built = run_bounded(["cc", "-std=c17", "-g3", "-O0", "-Wall", "-Wextra", str(source), "-o", str(binary)])
    if built.returncode:
        sys.stderr.buffer.write(built.stderr)
        raise SystemExit(built.returncode)
    try:
        result = run_bounded([str(binary)], timeout=2)
    except subprocess.TimeoutExpired:
        print("Observed: training program failed to finish within 2 seconds; owned process group reclaimed.")
    else:
        raise SystemExit(f"Expected bounded blocking symptom, got exit {result.returncode}; after repair run the separate acceptance criteria.")
