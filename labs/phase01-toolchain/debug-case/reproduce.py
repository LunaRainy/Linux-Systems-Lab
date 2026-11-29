"""Bounded, isolated reproducer. A detected fault is not a student repair pass."""
from pathlib import Path
import os
import subprocess
import tempfile

source = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="lsl-phase01-debug-") as directory:
    for command in (["cmake", "-S", str(source), "-B", directory],
                    ["cmake", "--build", directory]):
        subprocess.run(command, check=True, timeout=30)
    env = dict(os.environ)
    env.pop("LD_LIBRARY_PATH", None)
    env.pop("LD_PRELOAD", None)
    result = subprocess.run([str(Path(directory) / "bin/phase01_fault")],
                            env=env, capture_output=True, timeout=5)
    print("Observed exit:", result.returncode)
    print(result.stderr.decode(errors="replace"), end="")
    if result.returncode == 0:
        raise SystemExit("Expected initial fault did not reproduce; inspect your environment")
    print("Fault reproduced. This does not mark the debugging task completed.")
