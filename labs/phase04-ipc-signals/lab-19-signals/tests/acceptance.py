#!/usr/bin/env python3
"""Strict Lab 19 learner acceptance; skeleton 77 is a test failure."""
import os
import signal
import socket
import struct
import sys
import tempfile
import threading
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
from support import run_bounded
from session import Session
BINARY = str(Path(os.environ.get("LSL_BINARY", ROOT / "build/debug/bin/lab19")).resolve())
SANITIZED = any(part in ("asan", "tsan") for part in Path(BINARY).parts)


class Acceptance(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)

    def run_lab(self, *args, timeout=10):
        return run_bounded([BINARY, *map(str, args)], timeout=timeout,
                           cwd=self.directory, sanitized=SANITIZED)

    def ok(self, result):
        self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))

    def fails(self, result):
        self.assertNotEqual(result.returncode, 77, "NOT_IMPLEMENTED is not an accepted error response")
        self.assertGreater(result.returncode, 0, "must report a controlled error, not success or a signal crash")
        self.assertTrue(result.stderr, "error must explain itself on stderr")

    def service(self, *args):
        session = Session([BINARY, *args])
        self.addCleanup(session.close)
        self.assertEqual(session.line(), b"READY\n")
        return session

    def stop(self, session, signum, expected):
        os.kill(session.process.pid, signum)
        self.assertEqual(session.line(), expected)
        self.assertEqual(session.process.wait(timeout=3), 0)

    def test_sigterm_runs_graceful_main_flow(self):
        self.stop(self.service(), signal.SIGTERM, b"STOP SIGTERM\n")

    def test_sigint_runs_graceful_main_flow(self):
        self.stop(self.service(), signal.SIGINT, b"STOP SIGINT\n")

    def test_usr1_notifies_without_terminating_service(self):
        session = self.service()
        os.kill(session.process.pid, signal.SIGUSR1)
        self.assertEqual(session.line(), b"USR1 1\n")
        self.assertIsNone(session.process.poll())
        self.stop(session, signal.SIGTERM, b"STOP SIGTERM\n")

    def test_sigchld_is_reaped_before_service_continues(self):
        session = self.service("--spawn-child")
        self.assertEqual(session.line(), b"CHILD 23\n")
        children = Path(f"/proc/{session.process.pid}/task/{session.process.pid}/children")
        self.assertEqual(children.read_text().strip(), "", "CHILD may only be printed after waitpid reaps it")
        self.stop(session, signal.SIGTERM, b"STOP SIGTERM\n")

    def test_sigpipe_policy_exposes_epipe(self):
        result = self.run_lab("--pipe-check")
        self.ok(result)
        self.assertEqual(result.stdout, b"EPIPE\n")

    def test_unknown_option_reports_controlled_error(self):
        self.fails(self.run_lab("--unknown"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
