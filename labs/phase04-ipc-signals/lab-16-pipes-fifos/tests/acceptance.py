#!/usr/bin/env python3
"""Strict Lab 16 learner acceptance; skeleton 77 is a test failure."""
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
BINARY = str(Path(os.environ.get("LSL_BINARY", ROOT / "build/debug/bin/lab16")).resolve())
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

    def files(self, data):
        source, target = self.directory / "input", self.directory / "output"
        source.write_bytes(data)
        return source, target

    def test_pipe_preserves_binary_bytes(self):
        data = bytes(range(256)) + b"\x00end\xff"
        source, target = self.files(data)
        self.ok(self.run_lab("pipe", source, target))
        self.assertEqual(target.read_bytes(), data)

    def test_all_writers_close_for_empty_stream_eof(self):
        source, target = self.files(b"")
        self.ok(self.run_lab("pipe", source, target, timeout=3))
        self.assertEqual(target.read_bytes(), b"")

    def test_transfer_larger_than_pipe_capacity_makes_progress(self):
        data = bytes(range(256)) * 4096
        source, target = self.files(data)
        self.ok(self.run_lab("pipe", source, target))
        self.assertEqual(target.read_bytes(), data)

    def test_fifo_transfer_removes_owned_namespace_entry(self):
        source, target = self.files(b"fifo\x00payload")
        fifo = self.directory / "channel"
        self.ok(self.run_lab("fifo", fifo, source, target))
        self.assertEqual(target.read_bytes(), b"fifo\x00payload")
        self.assertFalse(fifo.exists(), "owned FIFO must be unlinked")

    def test_existing_destination_is_preserved(self):
        source, target = self.files(b"new")
        target.write_bytes(b"keep")
        self.fails(self.run_lab("pipe", source, target))
        self.assertEqual(target.read_bytes(), b"keep")

    def test_existing_fifo_path_is_never_deleted(self):
        source, target = self.files(b"new")
        fifo = self.directory / "channel"
        fifo.write_bytes(b"unrelated")
        self.fails(self.run_lab("fifo", fifo, source, target))
        self.assertEqual(fifo.read_bytes(), b"unrelated")

    def test_no_readers_reports_epipe_without_signal_crash(self):
        result = self.run_lab("broken")
        self.fails(result)
        self.assertIn(b"EPIPE", result.stderr)

    def test_input_open_failure_leaves_no_fifo(self):
        fifo = self.directory / "channel"
        self.fails(self.run_lab("fifo", fifo, self.directory / "missing", self.directory / "output"))
        self.assertFalse(fifo.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
