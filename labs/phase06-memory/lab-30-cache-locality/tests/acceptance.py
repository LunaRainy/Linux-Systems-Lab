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

class LocalityAcceptance(Base):
    def test_access_orders_have_identical_independent_checksum(self):
        for mode in ('sequential','random','stride'):
            row=json.loads(self.ok(['access',mode,'4096','3'])); self.assertEqual((row['checksum'],row['operations']),(sum(i%256 for i in range(4096))*3,12288))
    def test_four_working_sets_preserve_semantics(self):
        for size in (1024,4096,16384,65536): self.assertEqual(json.loads(self.ok(['access','stride',str(size),'1']))['checksum'],size//256*32640)
    def test_repeated_access_scales_work_not_content(self):
        a=json.loads(self.ok(['access','sequential','1024','1'])); b=json.loads(self.ok(['access','sequential','1024','5'])); self.assertEqual(b['checksum'],a['checksum']*5)
    def test_layouts_and_joined_threads_count_exactly(self):
        for layout in ('packed','padded'):
            row=json.loads(self.ok(['counters',layout,'8','100000'])); self.assertEqual((row['checksum'],row['operations']),(800000,800000))
    def test_time_fields_nonnegative_without_speed_claim(self):
        row=json.loads(self.ok(['access','random','1024','1']))
        for key in ('wall_ns','cpu_ns'): self.assertIsInstance(row[key],int); self.assertGreaterEqual(row[key],0)
    def test_invalid_limits_modes_and_arity(self):
        for args in ([],['access','bad','1024','1'],['access','stride','1025','1'],['access','random','1024','0'],['counters','packed','9','1'],['counters','padded','2','1000001']): self.err(args,2)

if __name__ == '__main__':
    unittest.main()
