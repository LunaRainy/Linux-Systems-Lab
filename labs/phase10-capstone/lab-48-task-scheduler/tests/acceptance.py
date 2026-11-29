#!/usr/bin/env python3
"""Independent strict Lab 48 learner acceptance, not infrastructure completion."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY",ROOT/"build/debug/bin/lab48")).resolve())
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

    def workload(self,*args,timeout=10):
        result=self.run_lab(*args,timeout=timeout)
        self.ok(result)
        return json.loads(result.stdout)

    def test_100000_tasks_have_unique_complete_results_and_wide_multiplication(self):
        data=self.workload("--workers",4,"--capacity",128,"--jobs",100000,"--mode","drain","--delay-ms",0,"--timeout-ms",1000,timeout=45)
        expected=list(range(100000))
        self.assertEqual(sorted(data["accepted_ids"]),expected)
        self.assertEqual(sorted(data["completed_ids"]),expected)
        self.assertEqual(data["rejected_ids"],[]);self.assertEqual(data["timed_out_ids"],[])
        results=sorted(data["results"],key=lambda r:r["id"])
        self.assertEqual(results,[dict(id=n,value=n*n) for n in expected])
        self.assertLessEqual(data["max_queue_depth"],128)
        self.assertEqual(data["workers_joined"],4)

    def test_gate_controlled_full_queue_rejects_exact_unaccepted_ids(self):
        data=self.workload("--workers",2,"--capacity",2,"--jobs",8,"--mode","reject","--delay-ms",0,"--timeout-ms",1000)
        self.assertEqual(sorted(data["accepted_ids"]),[0,1,2,3])
        self.assertEqual(sorted(data["completed_ids"]),[0,1,2,3])
        self.assertEqual(sorted(data["rejected_ids"]),[4,5,6,7])
        self.assertEqual(data["max_queue_depth"],2)
        self.assertEqual(data["workers_joined"],2)

    def test_cooperative_timeout_has_one_terminal_state_per_task(self):
        data=self.workload("--workers",2,"--capacity",2,"--jobs",4,"--mode","timeout","--delay-ms",200,"--timeout-ms",20)
        self.assertEqual(sorted(data["accepted_ids"]),[0,1,2,3])
        self.assertEqual(sorted(data["timed_out_ids"]),[0,1,2,3])
        self.assertEqual(data["completed_ids"],[]);self.assertEqual(data["results"],[])
        self.assertEqual(data["rejected_ids"],[])
        self.assertEqual(data["workers_joined"],2)

    def test_empty_shutdown_wakes_and_joins_every_waiting_worker(self):
        data=self.workload("--workers",4,"--capacity",2,"--jobs",0,"--mode","drain","--delay-ms",0,"--timeout-ms",1000)
        for field in ("accepted_ids","completed_ids","rejected_ids","timed_out_ids","results"):
            self.assertEqual(data[field],[])
        self.assertEqual(data["workers_joined"],4)

    def test_invalid_worker_count_is_not_a_silent_noop(self):
        self.fails(self.run_lab("--workers",0,"--capacity",2,"--jobs",1,"--mode","drain","--delay-ms",0,"--timeout-ms",1000))

    def test_partial_thread_creation_failure_rolls_back_without_hanging(self):
        result=self.run_lab("--workers",4,"--capacity",2,"--jobs",10,"--mode","drain","--delay-ms",0,"--timeout-ms",1000,"--fail-thread",3)
        self.fails(result,code=3)
        self.assertIn(b"THREAD_CREATE",result.stderr)
        self.assertEqual(result.stdout,b"")


if __name__=="__main__":
    unittest.main(verbosity=2)
