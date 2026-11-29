#!/usr/bin/env python3
"""Strict Lab 38 acceptance, not a claim that the supplied stub is solved."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY", ROOT/"build/debug/bin/lab38")).resolve())
SANITIZED=any(part in ("asan","tsan") for part in Path(BINARY).parts)

class Acceptance(unittest.TestCase):
    def service(self, *args):
        return start(self, BINARY, "--port", 0, *args)

    def fails(self, *args):
        result=run_bounded([BINARY,*map(str,args)],sanitized=SANITIZED)
        self.assertNotEqual(result.returncode,77,"unimplemented is not an accepted validation error")
        self.assertGreater(result.returncode,0)
        self.assertTrue(result.stderr)

    def line(self, connection):
        data=bytearray()
        while not data.endswith(b"\n"):
            self.assertLess(len(data),1024)
            data.extend(exact(connection,1))
        return bytes(data)

    def test_all_worker_threads_inherit_exit_signal_mask(self):
        service,_=self.service("--tick-ms",25)
        paths=list(Path(f"/proc/{service.process.pid}/task").glob("*/status"))
        self.assertGreaterEqual(len(paths),2)
        expected=(1<<(signal.SIGINT-1)) | (1<<(signal.SIGTERM-1))
        for path in paths:
            blocked=next(line.split()[1] for line in path.read_text().splitlines() if line.startswith("SigBlk:"))
            self.assertEqual(int(blocked,16)&expected,expected,path)

    def test_worker_eventfd_notifications_complete_all_jobs(self):
        _,port=self.service("--tick-ms",25)
        client=connect(self,port)
        client.sendall(b"WAKE 17\n")
        self.assertEqual(self.line(client),b"DONE 17\n")

    def test_timer_and_socket_events_progress_in_same_loop(self):
        _,port=self.service("--tick-ms",10)
        client=connect(self,port)
        client.sendall(b"PING\n")
        self.assertEqual(self.line(client),b"PONG\n")
        client.sendall(b"TICKS 2\n")
        pieces=self.line(client).split()
        self.assertEqual(pieces[0],b"TICKS")
        self.assertGreaterEqual(int(pieces[1]),2)

    def test_signalfd_shutdown_joins_worker_and_closes_socket(self):
        service,port=self.service("--tick-ms",25)
        client=connect(self,port)
        os.kill(service.process.pid,signal.SIGTERM)
        self.assertEqual(service.process.wait(timeout=3),0)
        self.assertEqual(client.recv(1),b"")

    def test_invalid_work_count_is_rejected_without_losing_connection(self):
        _,port=self.service("--tick-ms",25)
        client=connect(self,port)
        client.sendall(b"WAKE 0\n")
        self.assertEqual(self.line(client),b"ERR range\n")
        client.sendall(b"PING\n")
        self.assertEqual(self.line(client),b"PONG\n")

    def test_invalid_timer_period_does_not_start_service(self):
        self.fails("--port",0,"--tick-ms",0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
