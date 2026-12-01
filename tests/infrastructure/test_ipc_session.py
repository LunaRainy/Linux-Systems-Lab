"""Exercise the IPC handshake harness with controlled peers, not student code."""
import contextlib
import importlib.util
import os
import signal
import select
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
if sys.platform.startswith("linux"):
    SPEC = importlib.util.spec_from_file_location(
        "ipc_session", ROOT / "labs/phase04-ipc-signals/tests/session.py")
    ipc = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(ipc)


@unittest.skipUnless(sys.platform.startswith("linux"), "IPC harness requires Linux resource/process APIs")
class IpcSessionTests(unittest.TestCase):
    def assert_exited_or_zombie(self, child):
        # /proc can disappear even after opening stat when init reaps an orphan.
        try:
            stat = Path(f"/proc/{child}/stat").read_text()
        except (FileNotFoundError, ProcessLookupError):
            return
        self.assertIn(stat.rsplit(")", 1)[1].split()[0], ("Z", "X"))

    def test_procfs_reap_race_accepts_only_exit_or_missing_process(self):
        for error in (FileNotFoundError, ProcessLookupError):
            with self.subTest(error=error.__name__), \
                    patch.object(Path, "read_text", side_effect=error):
                self.assert_exited_or_zombie(123)
        with patch.object(Path, "read_text", return_value="123 (peer) S 1"):
            with self.assertRaises(AssertionError):
                self.assert_exited_or_zombie(123)
        with patch.object(Path, "read_text", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.assert_exited_or_zombie(123)

    def peer(self, script):
        session = ipc.Session([sys.executable, "-c", script])
        self.addCleanup(session.close)
        return session

    def test_line_preserves_buffered_second_handshake(self):
        session = self.peer("import os; os.write(1,b'DY\\nNEXT\\n')")
        session.buffer.extend(b"REA")
        self.assertEqual(session.line(), b"READY\n")
        self.assertEqual(session.line(), b"NEXT\n")

    def test_eof_without_full_line_has_exit_and_stderr(self):
        session = self.peer("import os; os.write(1,b'partial'); os.write(2,b'peer failure'); raise SystemExit(9)")
        with self.assertRaisesRegex(AssertionError, "rc=9, stderr=peer failure"):
            session.line()

    def test_zero_deadline_never_blocks(self):
        session = self.peer("import signal; signal.pause()")
        with self.assertRaisesRegex(AssertionError, "timed out"):
            session.line(timeout=0)

    def test_readiness_wait_has_a_bounded_timeout(self):
        session = self.peer("import signal; signal.pause()")
        with self.assertRaisesRegex(AssertionError, "timed out"):
            session.line(timeout=0.03)

    def test_unbounded_line_is_rejected_before_capturing_unbounded_memory(self):
        session = self.peer("import os; os.write(1,b'x'*65537)")
        with self.assertRaisesRegex(AssertionError, "exceeded 65536"):
            session.line()

    def test_closed_stdout_does_not_allow_unbounded_parent_wait(self):
        session = self.peer("import os,signal; os.close(1); signal.pause()")
        with self.assertRaises(subprocess.TimeoutExpired):
            session.line()

    def test_live_peer_group_is_killed_and_parent_reaped(self):
        session = self.peer("import os,signal; os.write(1,b'READY\\n'); signal.pause()")
        self.assertEqual(session.line(), b"READY\n")
        session.close()
        self.assertEqual(session.process.returncode, -signal.SIGKILL)
        self.assertTrue(session.process.stdout.closed)
        self.assertTrue(session.process.stderr.closed)

    def test_already_finished_parent_cleanup_is_idempotent(self):
        session = self.peer("print('DONE',flush=True)")
        self.assertEqual(session.line(), b"DONE\n")
        self.assertEqual(session.process.wait(timeout=2), 0)
        session.close()
        session.close()

    def test_stderr_inherited_by_child_does_not_block_diagnostic(self):
        # Child deliberately retains stderr after its parent exits. It remains
        # in this harness-owned group and is killed by Session.close below.
        code = (
            "import os,signal\n"
            "pid=os.fork()\n"
            "if pid==0:\n"
            " os.close(1)\n"
            " signal.pause()\n"
            "else:\n"
            " os._exit(2)\n"
        )
        session = self.peer(code)
        with self.assertRaisesRegex(AssertionError, "stderr still held by a descendant"):
            session.line()
        session.close()

    def test_descendant_cannot_keep_running_after_parent_exits(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "child-pid"
            code = (
                "import os,signal\n"
                "from pathlib import Path\n"
                "pid=os.fork()\n"
                "if pid==0:\n"
                " signal.pause()\n"
                "else:\n"
                f" Path({str(marker)!r}).write_text(str(pid))\n"
                " os.write(1,b'CHILD\\n')\n"
                " os._exit(0)\n"
            )
            session = self.peer(code)
            self.assertEqual(session.line(), b"CHILD\n")
            self.assertEqual(session.process.wait(timeout=2), 0)
            child = int(marker.read_text())
            descriptor = os.pidfd_open(child)
            try:
                event = select.poll()
                event.register(descriptor, select.POLLIN)
                with patch.object(ipc.os, "killpg", wraps=os.killpg) as kill:
                    session.close()
                self.assertTrue(event.poll(2000), "owned child did not exit after group cleanup")
            finally:
                os.close(descriptor)
            kill.assert_called_once_with(session.process.pid, signal.SIGKILL)
            # An orphan may briefly remain a zombie until init reaps it; that
            # is not a live process retaining a runnable service or descriptors.
            self.assert_exited_or_zombie(child)

    def test_sanitizer_path_selects_explicit_address_space_exemption(self):
        with patch.object(ipc.subprocess, "Popen") as popen, \
                patch.object(ipc, "limits") as limits:
            ipc.Session(["/isolated/build/asan/bin/peer"])
            popen.call_args.kwargs["preexec_fn"]()
            limits.assert_called_once_with(sanitized=True)

    def test_normal_path_selects_memory_limit(self):
        with patch.object(ipc.subprocess, "Popen") as popen, \
                patch.object(ipc, "limits") as limits:
            ipc.Session(["/isolated/build/debug/bin/peer"])
            popen.call_args.kwargs["preexec_fn"]()
            limits.assert_called_once_with(sanitized=False)


if __name__ == "__main__":
    unittest.main()
