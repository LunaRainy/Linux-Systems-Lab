#!/usr/bin/env python3
"""Strict Lab 39 acceptance, not a claim that the supplied stub is solved."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY", ROOT/"build/debug/bin/lab39")).resolve())
SANITIZED=any(part in ("asan","tsan") for part in Path(BINARY).parts)

class Acceptance(unittest.TestCase):
    def service(self, *args):
        return start(self, BINARY, "--port", 0, *args)

    def fails(self, *args):
        result=run_bounded([BINARY,*map(str,args)],sanitized=SANITIZED)
        self.assertNotEqual(result.returncode,77,"unimplemented is not an accepted validation error")
        self.assertGreater(result.returncode,0)
        self.assertTrue(result.stderr)

    def test_loop_callback_echo_keeps_request_identity(self):
        _,port=self.service("--max-connections",64)
        client=connect(self,port)
        request(client,11,1,b"direct\0")
        response(self,client,11,payload=b"direct\0")

    def test_worker_posts_result_through_loop(self):
        _,port=self.service("--max-connections",64)
        client=connect(self,port)
        request(client,12,2,b"worker\xff")
        response(self,client,12,payload=b"worker\xff")

    def test_timer_does_not_block_immediate_callback(self):
        _,port=self.service("--max-connections",64)
        client=connect(self,port)
        request(client,20,3,struct.pack("!I",100)+b"later")
        request(client,21,1,b"now")
        response(self,client,21,payload=b"now")
        response(self,client,20,payload=b"later")

    def test_disconnected_worker_results_do_not_reach_reused_connections(self):
        _,port=self.service("--max-connections",64)
        for identity in range(32):
            old=connect(self,port)
            request(old,identity+100,2,b"stale-result")
            old.close()
        current=connect(self,port)
        request(current,900,5)
        response(self,current,900,payload=b"")
        request(current,901,1,b"new-owner")
        response(self,current,901,payload=b"new-owner")

    def test_barrier_follows_every_prior_worker_result(self):
        _,port=self.service("--max-connections",64)
        client=connect(self,port)
        for identity in range(10):
            request(client,identity,2,str(identity).encode())
        request(client,99,5)
        seen={}
        for _ in range(10):
            body=receive_frame(client)
            identity,status=struct.unpack("!IB",body[:5])
            self.assertEqual(status,0)
            self.assertNotIn(identity,seen)
            self.assertIn(identity,range(10))
            self.assertEqual(body[5:],str(identity).encode())
            seen[identity]=True
        response(self,client,99,payload=b"")

    def test_unknown_handler_returns_error_without_releasing_live_connection(self):
        _,port=self.service("--max-connections",64)
        client=connect(self,port)
        request(client,1,255)
        response(self,client,1,status=1)
        request(client,2,1,b"still-live")
        response(self,client,2,payload=b"still-live")

    def test_shutdown_wakes_waiting_workers_and_closes_loop_connections(self):
        service,port=self.service("--max-connections",64)
        client=connect(self,port)
        os.kill(service.process.pid,signal.SIGTERM)
        self.assertEqual(service.process.wait(timeout=3),0)
        self.assertEqual(client.recv(1),b"")


if __name__ == "__main__":
    unittest.main(verbosity=2)
