#!/usr/bin/env python3
"""Strict Lab 18 learner acceptance; skeleton 77 is a test failure."""
import os
import ctypes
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
BINARY = str(Path(os.environ.get("LSL_BINARY", ROOT / "build/debug/bin/lab18")).resolve())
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

    def sequence(self, count):
        return b"".join(f"{number}\n".encode("ascii") for number in range(count))

    def queue_name(self):
        name = "/lsl18-" + uuid.uuid4().hex
        runtime = ctypes.CDLL(None, use_errno=True)
        runtime.mq_unlink.argtypes = [ctypes.c_char_p]
        runtime.mq_unlink.restype = ctypes.c_int
        self.addCleanup(runtime.mq_unlink, name.encode("ascii"))
        return name, runtime

    def test_semaphore_queue_delivers_10000_unique_ordered_messages(self):
        result = self.run_lab("sem", "--count", 10000, "--capacity", 1, timeout=15)
        self.ok(result)
        self.assertEqual(result.stdout, self.sequence(10000))

    def test_posix_mqueue_delivers_10000_and_unlinks(self):
        name, _ = self.queue_name()
        result = self.run_lab("mq", "--name", name, "--count", 10000, "--capacity", 8, timeout=15)
        self.ok(result)
        self.assertEqual(result.stdout, self.sequence(10000))
        self.assertFalse((Path("/dev/mqueue") / name[1:]).exists())

    def test_zero_work_closes_empty_queue_without_waiting_forever(self):
        result = self.run_lab("sem", "--count", 0, "--capacity", 1, timeout=3)
        self.ok(result)
        self.assertEqual(result.stdout, b"")

    def test_zero_capacity_is_rejected(self):
        self.fails(self.run_lab("sem", "--count", 1, "--capacity", 0))

    def test_negative_count_is_rejected_without_unsigned_wrap(self):
        self.fails(self.run_lab("sem", "--count", -1, "--capacity", 2))

    def test_preexisting_mqueue_is_preserved_after_create_failure(self):
        name, runtime = self.queue_name()
        runtime.mq_open.restype = ctypes.c_int
        descriptor = runtime.mq_open(name.encode("ascii"), os.O_CREAT | os.O_EXCL | os.O_RDWR,
                                     ctypes.c_uint(0o600), ctypes.c_void_p())
        self.assertGreaterEqual(descriptor, 0, f"mq_open errno={ctypes.get_errno()}")
        self.addCleanup(runtime.mq_close, descriptor)
        self.fails(self.run_lab("mq", "--name", name, "--count", 1, "--capacity", 2))
        self.assertTrue((Path("/dev/mqueue") / name[1:]).exists(), "existing queue must not be unlinked")


if __name__ == "__main__":
    unittest.main(verbosity=2)
