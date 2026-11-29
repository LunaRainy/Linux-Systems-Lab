"""A bounded fault observation, separate from repaired-code acceptance."""
import json
import sys
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"tests"))
from support import run_bounded
with tempfile.TemporaryDirectory(prefix="lsl-fault10-") as directory:
    binary=Path(directory)/"stats"
    built=run_bounded(["cc","-std=c17","-g3","-O0","-Wall","-Wextra",str(Path(__file__).with_name("stats.c")),"-o",str(binary)])
    if built.returncode:
        sys.stderr.buffer.write(built.stderr);raise SystemExit(built.returncode)
    result=run_bounded([str(binary)],timeout=2)
    if result.returncode:raise SystemExit(result.returncode)
    count=json.loads(result.stdout)
    if count["completed"]+count["timed_out"]<=count["accepted"]:
        raise SystemExit("Expected the independent state-accounting invariant to fail; after repair use repaired-code acceptance.")
    print("Observed: terminal counters exceed accepted tasks; bounded fixture reclaimed.")
