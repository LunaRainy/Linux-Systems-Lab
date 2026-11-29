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

    def test_heap_boundary_and_rejection(self):
        self.assertEqual(self.output('heap',7),b'7\n'); self.invalid('heap',8)
    def test_stack_buffer_exact_capacity(self):
        self.assertEqual(self.output('stack','x'*15),b'x'*15+b'\n'); self.invalid('stack','x'*16)
    def test_lifetime_result_is_read_while_owned(self):
        self.assertEqual(self.output('lifetime',1000000),b'1000001\n')
    def test_release_has_one_observable_completion(self):
        self.assertEqual(self.output('release'),b'released\n')
    def test_integer_overflow_is_rejected(self):
        self.assertEqual(self.output('integer',2147483646),b'2147483647\n'); self.invalid('integer',2147483647)
    def test_leak_workload_is_bounded_and_releases(self):
        self.assertEqual(self.output('leak',64),b'blocks=64\n'); self.invalid('leak',65)
    def test_dynamic_memory_checker_on_release_and_leak_paths(self):
        import shutil
        symbols=subprocess.run(['nm','-D',BINARY],capture_output=True,timeout=5)
        asan=b'__asan_init' in symbols.stdout
        for args in (('release',),('leak','64'),('lifetime','13')):
            if asan:
                env=dict(os.environ,ASAN_OPTIONS='detect_leaks=1:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1')
                checked=self.call(*args,env=env)
            else:
                self.assertIsNotNone(shutil.which('valgrind'),'Valgrind is required for this Debug memory acceptance')
                checked=subprocess.run(['valgrind','--error-exitcode=99','--leak-check=full','--errors-for-leak-kinds=definite,indirect',BINARY,*args],capture_output=True,timeout=30)
            self.assertEqual(checked.returncode,0,checked.stderr)

if __name__=="__main__": unittest.main()
