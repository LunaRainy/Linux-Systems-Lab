#!/usr/bin/env python3
"""Independent strict Lab 46 learner acceptance, not infrastructure completion."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY",ROOT/"build/debug/bin/lab46")).resolve())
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

    def config(self,text="[server]\n"):
        path=self.directory/"config.ini"
        path.write_text(text)
        return path

    def expected(self):
        return dict(host="127.0.0.1",port=9090,workers=4,max_connections=128,queue_capacity=128,max_frame=65536,recv_limit=262144,send_limit=262144,idle_timeout_ms=60000,task_timeout_ms=5000,shutdown_grace_ms=5000)

    def test_valid_configuration_is_published_and_logged_once(self):
        log=self.directory/"service.log"
        result=self.run_lab("--config",self.config(),"--log",log)
        self.ok(result)
        self.assertEqual(json.loads(result.stdout),self.expected())
        self.assertEqual([json.loads(line) for line in log.read_text().splitlines()],[dict(level="INFO",event="configured",workers=4)])

    def test_cli_override_wins_after_file_parsing(self):
        log=self.directory/"service.log"
        result=self.run_lab("--config",self.config("[server]\nworkers=2\n"),"--log",log,"--override-workers",8)
        self.ok(result)
        expected=self.expected();expected["workers"]=8
        self.assertEqual(json.loads(result.stdout),expected)
        self.assertEqual(json.loads(log.read_text())["workers"],8)

    def test_invalid_configuration_has_no_log_side_effect(self):
        log=self.directory/"service.log"
        result=self.run_lab("--config",self.config("[server]\nworkers=0\n"),"--log",log)
        self.fails(result)
        self.assertIn(b"CONFIG",result.stderr)
        self.assertEqual(result.stdout,b"")
        self.assertFalse(log.exists())

    def test_log_open_error_is_reported_instead_of_publishing_success(self):
        result=self.run_lab("--config",self.config(),"--log",self.directory)
        self.fails(result,code=3)
        self.assertIn(b"LOG",result.stderr)
        self.assertEqual(result.stdout,b"")

    def test_append_preserves_existing_log_records(self):
        log=self.directory/"service.log"
        prior=b'{"event":"prior"}\n'
        log.write_bytes(prior)
        result=self.run_lab("--config",self.config(),"--log",log)
        self.ok(result)
        self.assertTrue(log.read_bytes().startswith(prior))
        self.assertEqual(len(log.read_text().splitlines()),2)

    def test_help_has_no_configuration_or_logging_requirement(self):
        result=self.run_lab("--help")
        self.ok(result)
        self.assertIn(b"Usage",result.stdout)
        self.assertEqual(list(self.directory.iterdir()),[])

    def test_unknown_argument_fails_without_creating_files(self):
        result=self.run_lab("--unknown")
        self.fails(result)
        self.assertIn(b"ARGUMENT",result.stderr)
        self.assertEqual(list(self.directory.iterdir()),[])


if __name__=="__main__":
    unittest.main(verbosity=2)
