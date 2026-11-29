#!/usr/bin/env python3
"""Independent strict Lab 47 learner acceptance, not infrastructure completion."""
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
BINARY=str(Path(os.environ.get("LSL_BINARY",ROOT/"build/debug/bin/lab47")).resolve())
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

    def decode(self,data,chunk=1):
        path=self.directory/"frames.bin";path.write_bytes(data)
        return self.run_lab("--decode",path,"--chunk",chunk)

    def records(self,result):
        self.ok(result)
        return [json.loads(line) for line in result.stdout.splitlines()]

    def test_fragmented_binary_body_preserves_opcode_and_payload(self):
        self.assertEqual(self.records(self.decode(frame(b"\x02\0\xff"))),[dict(opcode=2,payload_hex="00ff")])

    def test_coalesced_frames_emit_independent_ordered_records(self):
        result=self.decode(frame(b"\x02one")+frame(b"\x03two")+frame(b"\x04three"),chunk=8192)
        self.assertEqual(self.records(result),[dict(opcode=2,payload_hex="6f6e65"),dict(opcode=3,payload_hex="74776f"),dict(opcode=4,payload_hex="7468726565")])

    def test_maximum_body_includes_opcode_in_length(self):
        payload=b"x"*65535
        self.assertEqual(self.records(self.decode(frame(b"\x02"+payload),chunk=8192)),[dict(opcode=2,payload_hex=payload.hex())])

    def test_empty_file_is_valid_zero_frames(self):
        result=self.decode(b"")
        self.ok(result);self.assertEqual(result.stdout,b"")

    def test_opcode_only_control_frames_have_zero_payload(self):
        result=self.decode(frame(b"\x01")+frame(b"\x05"),chunk=1)
        self.assertEqual(self.records(result),[dict(opcode=1,payload_hex=""),dict(opcode=5,payload_hex="")])

    def test_invalid_lengths_are_rejected_before_body_allocation(self):
        for length in (0,65537):
            with self.subTest(length=length):
                result=self.decode(struct.pack("!I",length))
                self.fails(result);self.assertIn(b"BAD_LENGTH",result.stderr)

    def test_partial_header_at_eof_reports_truncated(self):
        result=self.decode(b"\x00\x00")
        self.fails(result);self.assertIn(b"TRUNCATED",result.stderr)

    def test_partial_body_at_eof_is_not_emitted_as_complete(self):
        result=self.decode(struct.pack("!I",5)+b"\x02x")
        self.fails(result);self.assertIn(b"TRUNCATED",result.stderr)
        self.assertEqual(result.stdout,b"")

    def test_unknown_opcode_is_distinct_from_bad_length(self):
        result=self.decode(frame(b"\xff"))
        self.fails(result);self.assertIn(b"BAD_OPCODE",result.stderr)

    def test_ping_payload_violates_command_argument_contract(self):
        result=self.decode(frame(b"\x01unexpected"))
        self.fails(result);self.assertIn(b"BAD_ARGUMENT",result.stderr)


if __name__=="__main__":
    unittest.main(verbosity=2)
