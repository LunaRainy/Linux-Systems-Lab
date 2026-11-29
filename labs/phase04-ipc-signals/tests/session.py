"""Single-threaded launch, bounded handshakes, and owned process-group cleanup."""
import os
import selectors
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tests"))
from support import limits


class Session:
    def __init__(self, argv):
        sanitized = any(part in ("asan", "tsan") for part in Path(argv[0]).parts)
        self.process = subprocess.Popen(argv, stdin=subprocess.DEVNULL,
                                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                        preexec_fn=lambda: limits(sanitized=sanitized))
        self.buffer = bytearray()

    def line(self, timeout=3):
        deadline = time.monotonic() + timeout
        with selectors.DefaultSelector() as selector:
            selector.register(self.process.stdout, selectors.EVENT_READ)
            while b"\n" not in self.buffer:
                remaining = deadline - time.monotonic()
                if remaining <= 0 or not selector.select(remaining):
                    raise AssertionError("service handshake timed out")
                chunk = os.read(self.process.stdout.fileno(), 4096)
                if not chunk:
                    self.process.wait(timeout=1)
                    os.set_blocking(self.process.stderr.fileno(), False)
                    try:
                        error = os.read(self.process.stderr.fileno(), 4096).decode(errors="replace")
                    except BlockingIOError:
                        error = "stderr still held by a descendant"
                    raise AssertionError(f"service exited before handshake: rc={self.process.returncode}, stderr={error}")
                self.buffer.extend(chunk)
                if len(self.buffer) > 65536:
                    raise AssertionError("service handshake exceeded 65536 bytes")
        line, _, rest = self.buffer.partition(b"\n")
        self.buffer = bytearray(rest)
        return bytes(line + b"\n")

    def close(self):
        try:
            os.killpg(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        self.process.wait(timeout=2)
        self.process.stdout.close()
        self.process.stderr.close()
