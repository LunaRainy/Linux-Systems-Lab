#!/usr/bin/env python3
"""Strict Lab 37 acceptance, not a claim that the supplied stub is solved."""
import json
import os
import signal
import socket
import struct
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"tests"))
from support import run_bounded
from network import start, connect, exact, frame, receive_frame, request, response
BINARY=str(Path(os.environ.get("LSL_BINARY", ROOT/"build/debug/bin/lab37")).resolve())
SANITIZED=any(part in ("asan","tsan") for part in Path(BINARY).parts)

class Acceptance(unittest.TestCase):
    def service(self, *args):
        return start(self, BINARY, "--port", 0, *args)

    def fails(self, *args):
        result=run_bounded([BINARY,*map(str,args)],sanitized=SANITIZED)
        self.assertNotEqual(result.returncode,77,"unimplemented is not an accepted validation error")
        self.assertGreater(result.returncode,0)
        self.assertTrue(result.stderr)

    def test_et_drains_coalesced_frames_beyond_one_read_buffer(self):
        _,port=self.service("--trigger","et","--max-connections",128)
        client=connect(self,port)
        payloads=[bytes([number])*16384 for number in range(6)]
        client.sendall(b"".join(frame(payload) for payload in payloads))
        for payload in payloads:
            self.assertEqual(receive_frame(client),payload)

    def test_lt_processes_binary_and_empty_messages(self):
        _,port=self.service("--trigger","lt","--max-connections",128)
        client=connect(self,port)
        client.sendall(frame(b"a\0b\xff")+frame(b""))
        self.assertEqual(receive_frame(client),b"a\0b\xff")
        self.assertEqual(receive_frame(client),b"")

    def test_fragmented_header_and_body_retain_offsets(self):
        _,port=self.service("--trigger","et","--max-connections",128)
        client=connect(self,port)
        packet=frame(b"fragmented")
        for piece in (packet[:1],packet[1:3],packet[3:6],packet[6:]):
            client.sendall(piece)
        self.assertEqual(receive_frame(client),b"fragmented")

    def test_illegal_length_closes_only_bad_connection(self):
        service,port=self.service("--trigger","et","--max-connections",128)
        bad=connect(self,port)
        bad.sendall(struct.pack("!I",65537))
        try:
            self.assertEqual(bad.recv(1),b"")
        except ConnectionResetError:
            pass
        healthy=connect(self,port)
        healthy.sendall(frame(b"healthy"))
        self.assertEqual(receive_frame(healthy),b"healthy")
        self.assertIsNone(service.process.poll())

    def test_rdhup_preserves_complete_frame_response(self):
        _,port=self.service("--trigger","lt","--max-connections",128)
        client=connect(self,port)
        client.sendall(frame(b"last"))
        client.shutdown(socket.SHUT_WR)
        self.assertEqual(receive_frame(client),b"last")
        self.assertEqual(client.recv(1),b"")

    def test_reset_connection_does_not_kill_epoll_service(self):
        service,port=self.service("--trigger","et","--max-connections",128)
        bad=connect(self,port)
        bad.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack("ii",1,0))
        bad.close()
        client=connect(self,port)
        client.sendall(frame(b"new"))
        self.assertEqual(receive_frame(client),b"new")
        self.assertIsNone(service.process.poll())

    def test_sigterm_reclaims_registered_idle_descriptor(self):
        service,port=self.service("--trigger","et","--max-connections",128)
        client=connect(self,port)
        os.kill(service.process.pid,signal.SIGTERM)
        self.assertEqual(service.process.wait(timeout=3),0)
        self.assertEqual(client.recv(1),b"")


if __name__ == "__main__":
    unittest.main(verbosity=2)
