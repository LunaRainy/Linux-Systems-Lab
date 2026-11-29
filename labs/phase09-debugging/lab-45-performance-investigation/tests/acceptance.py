import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

BINARY=str(Path(os.environ['LSL_BINARY']).resolve())
class Acceptance(unittest.TestCase):
    def call(self,*args,**kwargs):
        return subprocess.run([BINARY,*map(str,args)],capture_output=True,timeout=12,**kwargs)
    def output(self,*args):
        result=self.call(*args)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stderr,b'')
        return result.stdout
    def invalid(self,*args):
        result=self.call(*args)
        self.assertEqual(result.returncode,2,result.stderr)
        self.assertEqual(result.stdout,b'')
        self.assertTrue(result.stderr)

    def measured(self,kind,variant,size=8192,repeats=5):
        result=json.loads(self.output(kind,variant,size,repeats))
        self.assertEqual((result['kind'],result['variant'],result['size'],result['repeats']), (kind,variant,size,repeats))
        self.assertEqual(result['checksum'],sum(i%251 for i in range(size)))
        return result
    def test_results_match_independent_workload_oracle(self):
        self.measured('cpu','baseline');self.measured('cpu','optimized')
    def test_raw_samples_and_summary_are_consistent(self):
        import statistics
        result=self.measured('cache','optimized',10000,5)
        samples=result['samples_ns'];self.assertEqual(len(samples),5)
        self.assertTrue(all(type(item) is int and item>=0 for item in samples))
        self.assertEqual((result['median_ns'],result['min_ns'],result['max_ns']), (statistics.median(samples),min(samples),max(samples)))
    def test_minimum_repetition_and_resource_limits(self):
        for args in (('cpu','baseline',0,5),('cpu','baseline',1000001,5),('cpu','baseline',10,4),('cpu','baseline',10,21)):
            self.invalid(*args)
    def test_invalid_kind_variant_and_arity(self):
        for args in ((),('bad','baseline',10,5),('cpu','bad',10,5),('cpu','baseline','1x',5)):
            self.invalid(*args)
    def test_allocation_and_lock_paths_preserve_same_work(self):
        self.measured('allocation','optimized',4097)
        self.measured('lock','optimized',4097)
    def test_wait_path_has_bounded_completion(self):
        self.measured('wait','optimized',4097)
    def test_syscall_optimization_reduces_real_reads(self):
        counts=[]
        with tempfile.TemporaryDirectory() as directory:
            for variant in ('baseline','optimized'):
                trace=Path(directory)/variant
                checked=subprocess.run(['strace','-e','trace=read','-o',str(trace),BINARY,'syscall',variant,'8192','5'],capture_output=True,timeout=20)
                self.assertEqual(checked.returncode,0,checked.stderr)
                result=json.loads(checked.stdout)
                self.assertEqual(result['checksum'],sum(i%251 for i in range(8192)))
                counts.append(sum(line.startswith('read(') for line in trace.read_text().splitlines()))
        self.assertLess(counts[1],counts[0],'actual reads must decrease for this specific repair')

if __name__=="__main__": unittest.main()
