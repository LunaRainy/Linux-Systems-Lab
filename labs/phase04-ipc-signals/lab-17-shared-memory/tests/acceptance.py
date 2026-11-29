#!/usr/bin/env python3
"""Strict Lab 17 learner acceptance; skeleton 77 is a test failure."""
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
BINARY = str(Path(os.environ.get("LSL_BINARY", ROOT / "build/debug/bin/lab17")).resolve())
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

    def transfer(self, data, *, name=None):
        name = name or "/lsl17-" + uuid.uuid4().hex
        if name.startswith("/lsl17-"):
            self.addCleanup(self.resource(name).unlink, missing_ok=True)
        source = self.directory / "input"
        source.write_bytes(data)
        return name, self.run_lab("--name", name, "--input", source)

    def resource(self, name):
        return Path("/dev/shm") / name.lstrip("/")

    def test_exec_peer_observes_binary_shared_payload(self):
        data = bytes(range(256)) + b"\0shared"
        name, result = self.transfer(data)
        self.ok(result)
        self.assertEqual(result.stdout, data)
        self.assertFalse(self.resource(name).exists())

    def test_empty_payload_has_valid_completion_handshake(self):
        name, result = self.transfer(b"")
        self.ok(result)
        self.assertEqual(result.stdout, b"")
        self.assertFalse(self.resource(name).exists())

    def test_maximum_payload_is_not_truncated(self):
        data = bytes(range(256)) * 256
        name, result = self.transfer(data)
        self.ok(result)
        self.assertEqual(result.stdout, data)
        self.assertFalse(self.resource(name).exists())

    def test_oversize_rejected_without_leaking_object(self):
        name, result = self.transfer(b"x" * 65537)
        self.fails(result)
        self.assertEqual(result.stdout, b"")
        self.assertFalse(self.resource(name).exists())

    def test_preexisting_named_object_survives_failure(self):
        name = "/lsl17-" + uuid.uuid4().hex
        resource = self.resource(name)
        resource.write_bytes(b"keep")
        self.addCleanup(resource.unlink, missing_ok=True)
        _, result = self.transfer(b"new", name=name)
        self.fails(result)
        self.assertEqual(resource.read_bytes(), b"keep")

    def test_invalid_posix_name_is_rejected(self):
        _, result = self.transfer(b"x", name="/bad/name")
        self.fails(result)

    def test_missing_input_does_not_leave_shared_memory(self):
        name = "/lsl17-" + uuid.uuid4().hex
        self.addCleanup(self.resource(name).unlink, missing_ok=True)
        result = self.run_lab("--name", name, "--input", self.directory / "missing")
        self.fails(result)
        self.assertFalse(self.resource(name).exists())

    def test_owned_name_can_be_reused_after_full_cleanup(self):
        name = "/lsl17-" + uuid.uuid4().hex
        _, first = self.transfer(b"first", name=name)
        self.ok(first)
        _, second = self.transfer(b"second", name=name)
        self.ok(second)
        self.assertEqual(second.stdout, b"second")
        self.assertFalse(self.resource(name).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
