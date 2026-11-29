#!/usr/bin/env python3
"""Strict Lab 36 acceptance, not a claim that the supplied stub is solved."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY", ROOT/"build/debug/bin/lab36")).resolve())
SANITIZED=any(part in ("asan","tsan") for part in Path(BINARY).parts)

class Acceptance(unittest.TestCase):
    def service(self, *args):
        return start(self, BINARY, "--port", 0, *args)

    def fails(self, *args):
        result=run_bounded([BINARY,*map(str,args)],sanitized=SANITIZED)
        self.assertNotEqual(result.returncode,77,"unimplemented is not an accepted validation error")
        self.assertGreater(result.returncode,0)
        self.assertTrue(result.stderr)

    def test_select_serves_32_simultaneously_connected_clients(self):
        _,port=self.service("--backend","select","--max-connections",32)
        clients=[connect(self,port) for _ in range(32)]
        barrier=threading.Barrier(32,timeout=3)
        def exchange(index):
            barrier.wait()
            payload=f"select-{index}".encode()+b"\0"
            clients[index].sendall(payload)
            self.assertEqual(exact(clients[index],len(payload)),payload)
        with ThreadPoolExecutor(max_workers=32) as executor:
            list(executor.map(exchange,range(32)))

    def test_poll_idle_clients_do_not_block_last_ready_client(self):
        _,port=self.service("--backend","poll","--max-connections",32)
        clients=[connect(self,port) for _ in range(32)]
        clients[-1].sendall(b"last-ready")
        self.assertEqual(exact(clients[-1],10),b"last-ready")
        for index, client in enumerate(clients[:-1]):
            payload=f"also-ready-{index}".encode()
            client.sendall(payload)
            self.assertEqual(exact(client,len(payload)),payload)

    def test_half_close_drains_echo_before_eof(self):
        _,port=self.service("--backend","poll","--max-connections",32)
        client=connect(self,port)
        data=bytes(range(256))*8
        client.sendall(data)
        client.shutdown(socket.SHUT_WR)
        self.assertEqual(exact(client,len(data)),data)
        self.assertEqual(client.recv(1),b"")

    def test_same_connection_handles_multiple_byte_sequences(self):
        _,port=self.service("--backend","select","--max-connections",32)
        client=connect(self,port)
        for data in (b"first", b"\xff\0second"):
            client.sendall(data)
            self.assertEqual(exact(client,len(data)),data)

    def test_reset_is_isolated_to_one_client(self):
        service,port=self.service("--backend","poll","--max-connections",32)
        broken=connect(self,port)
        broken.setsockopt(socket.SOL_SOCKET,socket.SO_LINGER,struct.pack("ii",1,0))
        broken.close()
        healthy=connect(self,port)
        healthy.sendall(b"alive")
        self.assertEqual(exact(healthy,5),b"alive")
        self.assertIsNone(service.process.poll())

    def test_unknown_backend_fails_before_serving(self):
        self.fails("--backend","unknown","--port",0)

    def test_sigterm_closes_idle_clients_and_event_loop(self):
        service,port=self.service("--backend","select","--max-connections",32)
        client=connect(self,port)
        os.kill(service.process.pid,signal.SIGTERM)
        self.assertEqual(service.process.wait(timeout=3),0)
        self.assertEqual(client.recv(1),b"")


if __name__ == "__main__":
    unittest.main(verbosity=2)
