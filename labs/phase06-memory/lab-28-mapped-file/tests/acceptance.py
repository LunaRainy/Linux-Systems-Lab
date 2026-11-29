import contextlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import unittest
BINARY=str(Path(os.environ['LSL_BINARY']).resolve())
class Base(unittest.TestCase):
    def call(self,args,data=None): return subprocess.run([BINARY,*map(str,args)],input=data,capture_output=True,timeout=30)
    def ok(self,args,data=None):
        result=self.call(args,data); self.assertEqual(result.returncode,0,result.stderr); self.assertEqual(result.stderr,b''); return result.stdout
    def err(self,args,code,data=None):
        result=self.call(args,data); self.assertEqual(result.returncode,code,result.stderr); self.assertTrue(result.stderr)
    @contextlib.contextmanager
    def file(self,data):
        with tempfile.TemporaryDirectory(prefix='lsl-memory-') as tmp:
            path=Path(tmp)/'input'; path.write_bytes(data); yield path

class MappingAcceptance(Base):
    def test_unaligned_cross_page_binary_read(self):
        data=bytes(range(256))*40
        with self.file(data) as source: self.assertEqual(self.ok(['read',source,'4093','4102','4096']),data[4093:8195])
    def test_segmented_read_and_source_preservation(self):
        data=bytes(range(256))*129
        with self.file(data) as source:
            self.assertEqual(self.ok(['read',source,'1',str(len(data)-1),'4096']),data[1:]); self.assertEqual(source.read_bytes(),data)
    def test_zero_length_empty_file(self):
        with self.file(b'') as source: self.assertEqual(self.ok(['read',source,'0','0','4096']),b'')
    def test_outside_file_and_missing_input(self):
        with self.file(b'abc') as source:
            self.err(['read',source,'2','2','4096'],1); self.err(['read',source.parent/'missing','0','1','4096'],1)
    def test_arithmetic_and_alignment_validation(self):
        for args in ([],['read','x','0','1','3'],['read','x',str(2**64-1),'2','4096'],['patch','shared','x','0','256']): self.err(args,2)
    def test_private_patch_does_not_change_file(self):
        with self.file(b'abc') as source:
            self.assertEqual(self.ok(['patch','private',source,'1','90']),b'Z'); self.assertEqual(source.read_bytes(),b'abc')
    def test_shared_patch_is_observable_through_separate_read(self):
        with self.file(b'abc') as source:
            self.assertEqual(self.ok(['patch','shared',source,'1','0']),b'\0'); self.assertEqual(source.read_bytes(),b'a\0c')

if __name__ == '__main__':
    unittest.main()
