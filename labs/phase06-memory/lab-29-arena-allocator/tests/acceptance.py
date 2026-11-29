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

class ArenaAcceptance(Base):
    def test_payload_survives_neighbor_split_and_merge(self):
        rows=self.script('alloc 1 64\nwrite 1 7\nalloc 2 128\nwrite 2 9\nalloc 3 17\nfree 2\nalloc 4 32\nwrite 4 3\nchecksum 1\nfree 3\nfree 4\nchecksum 1\n')
        self.assertEqual(rows[8],dict(id=1,checksum=448))
        self.assertEqual(rows[-1],dict(id=1,checksum=448))
    def script(self,commands,arena=65536): return [json.loads(x) for x in self.ok([str(arena)],commands.encode()).splitlines()]
    def test_alignment_and_nonoverlap_independent_intervals(self):
        rows=self.script('alloc 1 1\nalloc 2 17\nalloc 3 65\n')
        spans=[]
        for row in rows:
            self.assertEqual(row['offset']%16,0)
            self.assertGreaterEqual(row['offset'],32); self.assertLessEqual(row['offset']+row['size'],65536)
            self.assertTrue(all(row['offset']+row['size']<=start or row['offset']>=end for start,end in spans)); spans.append((row['offset'],row['offset']+row['size']))
    def test_first_fit_reuses_freed_block(self):
        rows=self.script('alloc 1 64\nalloc 2 64\nfree 1\nalloc 3 32\n')
        self.assertEqual(rows[0]['offset'],rows[-1]['offset'])
    def test_coalescing_recovers_full_arena(self):
        rows=self.script('alloc 1 1000\nalloc 2 1000\nfree 1\nfree 2\nalloc 3 65504\n')
        self.assertEqual(rows[-1]['size'],65504)
    def test_capacity_failure_does_not_destroy_existing_allocation(self):
        rows=self.script('alloc 1 65504\nalloc 2 1\nstats\n')
        self.assertEqual(rows[1],dict(error='ENOMEM')); self.assertEqual(rows[2],dict(live_blocks=1,requested_bytes=65504,arena_bytes=65536))
    def test_invalid_id_size_and_duplicate_free(self):
        for text in ('free 1\n','alloc 1 0\n','alloc 1 1\nalloc 1 2\n','alloc 1 1\nfree 1\nfree 1\n'): self.err(['65536'],2,text.encode())
    def test_seeded_100000_operations_check_every_interval(self):
        rng=random.Random(2026); commands=[]; active={}; expected=[]; next_id=1
        for _ in range(100000):
            if active and (len(active)>=32 or rng.randrange(2)==0):
                key=rng.choice(list(active)); commands.append(f'free {key}'); expected.append(('free',key,0)); del active[key]
            else:
                size=rng.randint(1,128); key=next_id; next_id+=1; active[key]=size; commands.append(f'alloc {key} {size}'); expected.append(('alloc',key,size))
        for key in active: commands.append(f'free {key}'); expected.append(('free',key,0))
        rows=self.script('\n'.join(commands)+'\n'); self.assertEqual(len(rows),len(expected)); live={}
        for row,(kind,key,size) in zip(rows,expected):
            if kind=='free': self.assertEqual(row,dict(freed=key)); del live[key]
            else:
                self.assertEqual((row['id'],row['size']),(key,size)); offset=row['offset']; self.assertEqual(offset%16,0); self.assertGreaterEqual(offset,32); self.assertLessEqual(offset+size,65536)
                self.assertTrue(all(offset+size<=a or offset>=b for a,b in live.values())); live[key]=(offset,offset+size)
        self.assertEqual(live,{})

if __name__ == '__main__':
    unittest.main()
