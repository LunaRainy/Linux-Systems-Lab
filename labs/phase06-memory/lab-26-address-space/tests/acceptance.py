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

class AddressAcceptance(Base):
    def describe(self,*args): return json.loads(self.ok(['describe',*args]))
    def region(self,result,address):
        found=[r for r in result['maps'] if r['start']<=address<r['end']]
        self.assertEqual(len(found),1); return found[0]
    def test_objects_live_in_reported_writable_regions(self):
        result=self.describe()
        for name in ('data','bss','heap','stack','anon'):
            self.assertIn('w',self.region(result,result['objects'][name])['perms'])
    def test_zero_initialized_and_initialized_values(self):
        values=self.describe()['values']; self.assertEqual((values['data'],values['bss'],values['stack']),(17,0,23))
    def test_map_ranges_and_permissions(self):
        regions=self.describe()['maps']; self.assertGreater(len(regions),3)
        for before,after in zip(regions,regions[1:]): self.assertLessEqual(before['end'],after['start'])
        for row in regions:
            self.assertLess(row['start'],row['end']); self.assertRegex(row['perms'],r'^[r-][w-][x-][ps]$'); self.assertGreaterEqual(row['offset'],0)
    def test_executable_and_shared_library_mappings(self):
        regions=self.describe()['maps']; self.assertTrue(any('x' in r['perms'] and Path(BINARY).name in r['path'] for r in regions))
        self.assertTrue(any('libc.so' in r['path'] for r in regions))
    def test_anonymous_mapping_size_and_page_relationship(self):
        result=self.describe('--anonymous','65537'); address=result['objects']['anon']; page=result['page_size']
        self.assertGreater(page,0); self.assertEqual(address%page,0); self.assertGreaterEqual(self.region(result,address)['end']-address,65537)
    def test_invalid_sizes_and_arguments(self):
        for args in ([],['other'],['describe','--anonymous','0'],['describe','--anonymous','1048577'],['describe','--anonymous','x']): self.err(args,2)

if __name__ == '__main__':
    unittest.main()
