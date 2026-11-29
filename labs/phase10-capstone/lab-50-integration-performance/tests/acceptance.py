#!/usr/bin/env python3
"""Independent strict Lab 50 learner acceptance, not infrastructure completion."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY",ROOT/"build/debug/bin/lab50")).resolve())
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

    def samples(self,text):
        path=self.directory/"latencies.txt";path.write_text(text)
        return path

    def test_known_synthetic_sample_verifies_math_without_claiming_a_benchmark(self):
        path=self.samples("1\n2\n3\n4\n100\n")
        original=path.read_bytes()
        result=self.run_lab("--samples",path,"--requests",5,"--failures",0,"--elapsed-ms",1000)
        self.ok(result)
        data=json.loads(result.stdout)
        self.assertEqual(data["requests"],5);self.assertEqual(data["successes"],5);self.assertEqual(data["failures"],0)
        self.assertEqual(data["failure_rate"],0);self.assertEqual(data["throughput_rps"],5)
        self.assertEqual(data["latency_ms"],dict(mean=22,p50=3,p95=100,p99=100,max=100))
        self.assertFalse(data["targets_met"])
        self.assertEqual(path.read_bytes(),original)

    def test_zero_successes_has_null_percentiles_not_fabricated_zero_latency(self):
        result=self.run_lab("--samples",self.samples(""),"--requests",4,"--failures",4,"--elapsed-ms",1000)
        self.ok(result);data=json.loads(result.stdout)
        self.assertEqual(data["successes"],0);self.assertEqual(data["failure_rate"],1);self.assertEqual(data["throughput_rps"],0)
        self.assertEqual(data["latency_ms"],dict(mean=None,p50=None,p95=None,p99=None,max=None))
        self.assertFalse(data["targets_met"])

    def test_nonfinite_or_negative_latency_is_a_controlled_input_error(self):
        for sample in ("-1\n","nan\n","inf\n"):
            with self.subTest(sample=sample):
                result=self.run_lab("--samples",self.samples(sample),"--requests",1,"--failures",0,"--elapsed-ms",1000)
                self.fails(result);self.assertEqual(result.stdout,b"")

    def test_sample_count_must_equal_total_minus_failures(self):
        result=self.run_lab("--samples",self.samples("1\n2\n"),"--requests",4,"--failures",1,"--elapsed-ms",1000)
        self.fails(result);self.assertEqual(result.stdout,b"")

    def test_zero_duration_does_not_divide_by_zero(self):
        result=self.run_lab("--samples",self.samples("1\n"),"--requests",1,"--failures",0,"--elapsed-ms",0)
        self.fails(result);self.assertEqual(result.stdout,b"")

    def test_explicit_target_check_fails_while_preserving_actual_metrics(self):
        result=self.run_lab("--samples",self.samples("100\n"),"--requests",1,"--failures",0,"--elapsed-ms",1000,"--require-targets")
        self.assertEqual(result.returncode,1)
        data=json.loads(result.stdout)
        self.assertFalse(data["targets_met"])
        self.assertEqual(data["throughput_rps"],1)
        self.assertEqual(data["latency_ms"]["p95"],100)

    def test_reference_targets_can_pass_for_valid_synthetic_statistics(self):
        result=self.run_lab("--samples",self.samples("1\n"*10),"--requests",10,"--failures",0,"--elapsed-ms",1,"--require-targets")
        self.ok(result)
        data=json.loads(result.stdout)
        self.assertTrue(data["targets_met"])
        self.assertEqual(data["throughput_rps"],10000)
        self.assertEqual(data["latency_ms"]["p95"],1)


if __name__=="__main__":
    unittest.main(verbosity=2)
