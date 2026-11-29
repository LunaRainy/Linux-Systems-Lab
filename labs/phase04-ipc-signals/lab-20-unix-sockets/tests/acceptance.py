#!/usr/bin/env python3
"""Strict Lab 20 learner acceptance; skeleton 77 is a test failure."""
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
BINARY = str(Path(os.environ.get("LSL_BINARY", ROOT / "build/debug/bin/lab20")).resolve())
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

    def service(self):
        path = self.directory / "service.sock"
        session = Session([BINARY, "--socket", str(path), "--max-clients", "8"])
        self.addCleanup(session.close)
        self.assertEqual(session.line(), b"READY\n")
        self.assertTrue(path.exists())
        return session, path

    def connect(self, path):
        connection = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.addCleanup(connection.close)
        connection.settimeout(3)
        connection.connect(str(path))
        return connection

    def receive_exact(self, connection, size):
        data = bytearray()
        while len(data) < size:
            chunk = connection.recv(size - len(data))
            self.assertTrue(chunk, "unexpected EOF inside a response")
            data.extend(chunk)
        return bytes(data)

    def frame(self, payload):
        return struct.pack("!I", len(payload)) + payload

    def response(self, connection, payload):
        self.assertEqual(self.receive_exact(connection, 4), struct.pack("!I", len(payload)))
        self.assertEqual(self.receive_exact(connection, len(payload)), payload)

    def test_fragmented_binary_request_preserves_stream_state(self):
        _, path = self.service()
        payload = b"a\0b\xffc"
        with self.connect(path) as connection:
            frame = self.frame(payload)
            connection.sendall(frame[:1])
            connection.sendall(frame[1:5])
            connection.sendall(frame[5:])
            self.response(connection, payload)

    def test_two_coalesced_frames_return_two_ordered_responses(self):
        _, path = self.service()
        with self.connect(path) as connection:
            connection.sendall(self.frame(b"first") + self.frame(b"second"))
            self.response(connection, b"first")
            self.response(connection, b"second")

    def test_empty_frame_is_a_message_not_connection_eof(self):
        _, path = self.service()
        with self.connect(path) as connection:
            connection.sendall(self.frame(b"") + self.frame(b"after"))
            self.response(connection, b"")
            self.response(connection, b"after")

    def test_truncated_client_does_not_terminate_listener(self):
        session, path = self.service()
        with self.connect(path) as connection:
            connection.sendall(struct.pack("!I", 10) + b"short")
        with self.connect(path) as connection:
            connection.sendall(self.frame(b"alive"))
            self.response(connection, b"alive")
        self.assertIsNone(session.process.poll())

    def test_eight_clients_can_remain_connected_and_exchange(self):
        _, path = self.service()
        connections = [self.connect(path) for _ in range(8)]
        for connection in connections:
            self.addCleanup(connection.close)
        barrier = threading.Barrier(8, timeout=3)
        def client(index):
            barrier.wait()
            payload = f"client-{index}".encode()
            connections[index].sendall(self.frame(payload))
            self.response(connections[index], payload)
        with ThreadPoolExecutor(max_workers=8) as executor:
            list(executor.map(client, range(8)))

    def test_invalid_length_isolated_to_offending_connection(self):
        session, path = self.service()
        with self.connect(path) as connection:
            connection.sendall(struct.pack("!I", 65537))
            try:
                self.assertEqual(connection.recv(1), b"")
            except ConnectionResetError:
                pass
        with self.connect(path) as connection:
            connection.sendall(self.frame(b"healthy"))
            self.response(connection, b"healthy")
        self.assertIsNone(session.process.poll())

    def test_existing_regular_file_is_preserved_on_bind_failure(self):
        path = self.directory / "occupied"
        path.write_bytes(b"keep")
        self.fails(self.run_lab("--socket", path, "--max-clients", 8))
        self.assertEqual(path.read_bytes(), b"keep")

    def test_sigterm_reclaims_idle_connection_and_owned_path(self):
        session, path = self.service()
        with self.connect(path) as connection:
            os.kill(session.process.pid, signal.SIGTERM)
            self.assertEqual(session.process.wait(timeout=3), 0)
            self.assertEqual(connection.recv(1), b"")
        self.assertFalse(path.exists(), "normal shutdown must unlink owned Socket file")


if __name__ == "__main__":
    unittest.main(verbosity=2)
