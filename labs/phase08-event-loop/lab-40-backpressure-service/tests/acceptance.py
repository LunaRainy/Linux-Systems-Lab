#!/usr/bin/env python3
"""Strict Lab 40 acceptance, not a claim that the supplied stub is solved."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY", ROOT/"build/debug/bin/lab40")).resolve())
SANITIZED=any(part in ("asan","tsan") for part in Path(BINARY).parts)

class Acceptance(unittest.TestCase):
    def service(self, *args):
        return start(self, BINARY, "--port", 0, *args)

    def fails(self, *args):
        result=run_bounded([BINARY,*map(str,args)],sanitized=SANITIZED)
        self.assertNotEqual(result.returncode,77,"unimplemented is not an accepted validation error")
        self.assertGreater(result.returncode,0)
        self.assertTrue(result.stderr)

    def stats(self, client):
        request(client,0xFFFFFFFE,2)
        return json.loads(response(self,client,0xFFFFFFFE))

    def wait_stats(self, client, predicate):
        deadline=time.monotonic()+3
        last={}
        while time.monotonic()<deadline:
            last=self.stats(client)
            if predicate(last):
                return last
        self.fail(f"state predicate did not become true: {last}")

    def test_128_live_clients_return_10000_correct_responses(self):
        _,port=self.service("--max-connections",128,"--workers",4,"--queue",128)
        clients=[connect(self,port) for _ in range(128)]
        barrier=threading.Barrier(128,timeout=5)
        def exchange(index):
            barrier.wait()
            count=10000//128+(1 if index<10000%128 else 0)
            for number in range(count):
                payload=struct.pack("!II",index,number)+b"\0echo"
                request(clients[index],number,1,payload)
                response(self,clients[index],number,payload=payload)
            return count
        with ThreadPoolExecutor(max_workers=128) as executor:
            self.assertEqual(sum(executor.map(exchange,range(128))),10000)

    def test_full_queue_rejects_without_accepting_or_losing_prior_work(self):
        _,port=self.service("--workers",1,"--queue",1,"--task-timeout-ms",5000)
        first,queued,excess,control=[connect(self,port) for _ in range(4)]
        request(first,1,3,struct.pack("!I",1000)+b"running")
        self.wait_stats(control,lambda s:s["running"]==1)
        request(queued,2,3,struct.pack("!I",1)+b"queued")
        self.wait_stats(control,lambda s:s["queued"]==1)
        request(excess,3,3,struct.pack("!I",1)+b"reject")
        response(self,excess,3,status=1)
        response(self,first,1,payload=b"running")
        response(self,queued,2,payload=b"queued")
        stats=self.stats(control)
        self.assertEqual(stats["accepted"],2)
        self.assertGreaterEqual(stats["rejected"],1)

    def test_timeout_has_one_response_and_late_result_is_discarded(self):
        _,port=self.service("--workers",1,"--task-timeout-ms",50)
        client,control=connect(self,port),connect(self,port)
        request(client,10,3,struct.pack("!I",200)+b"late")
        response(self,client,10,status=2)
        self.wait_stats(control,lambda s:s["running"]==0 and s["queued"]==0)
        request(client,11,1,b"after-timeout")
        response(self,client,11,payload=b"after-timeout")

    def test_idle_timeout_reclaims_connection(self):
        _,port=self.service("--idle-ms",100)
        client=connect(self,port)
        self.assertEqual(client.recv(1),b"")

    def test_slow_reader_does_not_block_healthy_client_and_buffers_are_bounded(self):
        _,port=self.service("--socket-buffer",4096,"--buffer-limit",262144)
        slow=connect(self,port)
        slow.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,1024)
        slow.setblocking(False)
        packet=frame(struct.pack("!IB",1,1)+b"x"*4096)*512
        offset=0
        while offset<len(packet):
            try:
                count=slow.send(packet[offset:])
            except (BlockingIOError,ConnectionResetError,BrokenPipeError):
                break
            if count==0:
                break
            offset+=count
        healthy=connect(self,port)
        request(healthy,4,1,b"responsive")
        response(self,healthy,4,payload=b"responsive")
        stats=self.stats(healthy)
        self.assertLessEqual(stats["recv_buffer_high_water"],262144)
        self.assertLessEqual(stats["send_buffer_high_water"],262144)

    def test_1000_malformed_frames_do_not_end_service(self):
        service,port=self.service()
        for number in range(1000):
            client=connect(self,port)
            client.sendall(struct.pack("!I",0 if number%2 else 65537))
            try:
                self.assertEqual(client.recv(1),b"")
            except ConnectionResetError:
                pass
            client.close()
        healthy=connect(self,port)
        request(healthy,1,1,b"survived")
        response(self,healthy,1,payload=b"survived")
        self.assertIsNone(service.process.poll())

    def test_connection_churn_returns_descriptors_to_stable_baseline(self):
        service,port=self.service()
        control=connect(self,port)
        request(control,1,1,b"warmup")
        response(self,control,1,payload=b"warmup")
        self.wait_stats(control,lambda s:s["connections"]==1)
        baseline=len(list(Path(f"/proc/{service.process.pid}/fd").iterdir()))
        for identity in range(100):
            client=connect(self,port)
            request(client,identity,1,b"churn")
            response(self,client,identity,payload=b"churn")
            client.close()
        self.wait_stats(control,lambda s:s["connections"]==1)
        self.assertEqual(len(list(Path(f"/proc/{service.process.pid}/fd").iterdir())),baseline)

    def test_sigterm_drains_short_accepted_work_before_closing(self):
        service,port=self.service("--grace-ms",2000)
        client,control=connect(self,port),connect(self,port)
        request(client,8,3,struct.pack("!I",100)+b"drain")
        self.wait_stats(control,lambda s:s["running"]==1)
        os.kill(service.process.pid,signal.SIGTERM)
        response(self,client,8,payload=b"drain")
        self.assertEqual(service.process.wait(timeout=3),0)
        self.assertEqual(client.recv(1),b"")

    def test_invalid_connection_limit_is_rejected(self):
        self.fails("--port",0,"--max-connections",0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
