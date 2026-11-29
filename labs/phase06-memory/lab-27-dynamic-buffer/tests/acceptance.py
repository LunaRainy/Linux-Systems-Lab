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

class BufferAcceptance(Base):
    def script(self,text,*args): return [json.loads(x) for x in self.ok(args,text.encode()).splitlines()]
    def test_empty_container_and_empty_input(self):
        self.assertEqual(self.ok([],b''),b''); self.assertEqual(self.script('dump\n')[-1],dict(size=0,capacity=0,data=[]))
    def test_growth_preserves_old_elements(self):
        rows=self.script(''.join(f'append {i}\n' for i in range(9)))
        self.assertEqual(rows[-1],dict(size=9,capacity=16,data=list(range(9))))
    def test_resize_zero_initializes_new_slots(self):
        rows=self.script('append 7\nresize 4\nset 2 -8\nresize 1\nresize 3\n')
        self.assertEqual(rows[-1]['data'],[7,0,0]); self.assertEqual(rows[-1]['capacity'],4)
    def test_get_and_pop_follow_size(self):
        rows=self.script('append 11\nappend 12\nget 1\npop\n')
        self.assertEqual(rows[-2]['value'],12); self.assertEqual(rows[-1]['data'],[11])
    def test_bounds_and_numeric_overflow(self):
        for text in ('get 0\n','pop\n','resize 65537\n','append 1000000001\n','resize 18446744073709551615\n','bad\n'): self.err([],2,text.encode())
    def test_realloc_failure_preserves_previous_ownership(self):
        result=self.call(['--fail-alloc','2'],b'append 1\nappend 2\nappend 3\nappend 4\nappend 5\n')
        self.assertEqual(result.returncode,1); self.assertTrue(result.stderr)
        failure=json.loads(result.stdout.splitlines()[-1]); self.assertEqual(failure,dict(error='ENOMEM',data=[1,2,3,4]))
    def test_repeated_create_and_destroy_under_instrumentation(self):
        for _ in range(32): self.assertEqual(self.script('resize 32\nresize 0\ndump\n')[-1]['data'],[])

if __name__ == '__main__':
    unittest.main()
