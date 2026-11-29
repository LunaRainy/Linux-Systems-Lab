#!/usr/bin/env python3
"""Independent strict Lab 49 learner acceptance, not infrastructure completion."""
import json
import math
import os
import signal
import socket
import struct
import sys
import tempfile
import time
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/"tests"))
sys.path.insert(0,str(ROOT/"labs/phase04-ipc-signals/tests"))
sys.path.insert(0,str(ROOT/"labs/phase08-event-loop/tests"))
from support import run_bounded
from session import Session
from network import connect,frame,exact,receive_frame
BINARY=str(Path(os.environ.get("LSL_BINARY",ROOT/"build/debug/bin/lab49")).resolve())
SANITIZED=any(part in ("asan","tsan") for part in Path(BINARY).parts)

class Acceptance(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory=Path(self.temp.name)

    def run_lab(self,*args,timeout=10):
        return run_bounded([BINARY,*map(str,args)],cwd=self.directory,timeout=timeout,sanitized=SANITIZED)

    def ok(self,result):
        self.assertEqual(result.returncode,0,result.stderr.decode(errors="replace"))

    def fails(self,result,code=2):
        self.assertEqual(result.returncode,code,"wrong error code or unimplemented core: "+result.stderr.decode(errors="replace"))
        self.assertTrue(result.stderr)

    def service(self,*args):
        service=Session([BINARY,"--port","0","--workers","2","--max-connections","16",*map(str,args)])
        self.addCleanup(service.close)
        pieces=service.line().split()
        self.assertEqual(pieces[:2],[b"READY",b"127.0.0.1"])
        self.assertEqual(len(pieces),3)
        return service,int(pieces[2])

    def command(self,client,opcode,payload=b""):
        client.sendall(frame(bytes([opcode])+payload))
        body=receive_frame(client)
        self.assertGreaterEqual(len(body),1)
        self.assertEqual(body[0],0)
        return body[1:]

    def stats(self,client):
        return json.loads(self.command(client,5))

    def test_stats_have_independent_task_and_network_byte_accounting(self):
        _,port=self.service()
        client=connect(self,port)
        self.assertEqual(self.command(client,2,b"ok"),b"ok")
        data=self.stats(client)
        self.assertEqual(data["current_connections"],1);self.assertEqual(data["total_connections"],1)
        self.assertEqual(data["accepted_tasks"],1);self.assertEqual(data["completed_tasks"],1)
        self.assertEqual(data["failed_tasks"],0);self.assertEqual(data["rejected_tasks"],0);self.assertEqual(data["timed_out_tasks"],0)
        self.assertEqual(data["bytes_received"],12);self.assertEqual(data["bytes_sent"],7)
        self.assertGreaterEqual(data["uptime_ms"],0)
        self.assertEqual(len(data["workers"]),2)
        self.assertTrue(all(state in ("idle","busy","stopping","stopped") for state in data["workers"]))
        self.assertEqual(data["latency_us"]["count"],1)
        self.assertLessEqual(data["latency_us"]["min"],data["latency_us"]["max"])

    def test_malformed_connection_does_not_abort_service(self):
        service,port=self.service()
        bad=connect(self,port);bad.sendall(struct.pack("!I",0))
        try:self.assertEqual(bad.recv(1),b"")
        except ConnectionResetError:pass
        client=connect(self,port)
        self.assertEqual(self.command(client,1),b"PONG")
        self.assertIsNone(service.process.poll())

    def test_pipelined_requests_preserve_receive_order(self):
        _,port=self.service()
        client=connect(self,port)
        first=b"x"*32768
        client.sendall(frame(b"\x02"+first)+frame(b"\x02second"))
        self.assertEqual(receive_frame(client),b"\x00"+first)
        self.assertEqual(receive_frame(client),b"\x00second")

    def test_repeated_connections_restore_descriptor_baseline(self):
        service,port=self.service()
        control=connect(self,port)
        self.assertEqual(self.command(control,2,b"warmup"),b"warmup")
        baseline=len(list(Path(f"/proc/{service.process.pid}/fd").iterdir()))
        for _ in range(50):
            client=connect(self,port)
            self.assertEqual(self.command(client,2,b"churn"),b"churn")
            client.close()
        deadline=time.monotonic()+3
        while self.stats(control)["current_connections"]!=1:
            self.assertLess(time.monotonic(),deadline,"closed clients were not reclaimed")
        self.assertEqual(len(list(Path(f"/proc/{service.process.pid}/fd").iterdir())),baseline)
        data=self.stats(control)
        self.assertEqual(data["total_connections"],51)
        self.assertEqual(data["completed_tasks"],51)

    def test_idle_connection_is_reclaimed_within_declared_timeout(self):
        _,port=self.service("--idle-ms",100)
        client=connect(self,port)
        self.assertEqual(client.recv(1),b"")
        control=connect(self,port)
        data=self.stats(control)
        self.assertEqual(data["current_connections"],1,"expired connection remains in live accounting")
        self.assertEqual(data["total_connections"],2)
        self.assertEqual(data["accepted_tasks"],0,"idle expiry and STATS do not enqueue work")
        self.assertEqual(data["completed_tasks"],0)

    def test_sigterm_closes_idle_connection_and_returns_normal_exit(self):
        service,port=self.service("--grace-ms",500)
        client=connect(self,port)
        os.kill(service.process.pid,signal.SIGTERM)
        self.assertEqual(service.process.wait(timeout=3),0)
        self.assertEqual(client.recv(1),b"")

    def test_invalid_grace_is_rejected_before_listening(self):
        self.fails(self.run_lab("--port",0,"--grace-ms",0))


if __name__=="__main__":
    unittest.main(verbosity=2)
