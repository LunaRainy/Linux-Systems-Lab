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

    def test_valid_index_uses_fixed_fixture(self):
        self.assertEqual(self.output('index',2),b'30\n')
    def test_index_boundaries_rejected_without_data(self):
        self.invalid('index',4); self.invalid('index',-1)
    def test_recursive_base_case_and_bounded_depth(self):
        self.assertEqual(self.output('factorial',0),b'1\n')
        self.assertEqual(self.output('factorial',12),b'479001600\n')
        self.invalid('factorial',13)
    def test_argument_shape_and_utf8_length(self):
        self.assertEqual(self.output('argument','a 中'),b'5\n')
        self.assertEqual(self.output('argument',''),b'0\n')
    def test_missing_and_extra_arguments(self):
        for args in ((),('argument',),('index',1,2),('factorial','1x')): self.invalid(*args)
    def test_argument_limit_and_repeatability(self):
        self.invalid('argument','x'*4097)
        for _ in range(8): self.assertEqual(self.output('index',0),b'10\n')
    def test_null_lookup_api_preserves_output(self):
        lab=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/'check.c'; executable=Path(directory)/'check'
            source.write_text('#include "repair.h"\n#include <errno.h>\nint main(void){int value=91; return lab41_lookup(0,1,0,&value)==-1 && errno==EINVAL && value==91 ? 0:1;}\n')
            built=subprocess.run([os.environ.get('CC','gcc'),'-std=c17','-I',str(lab/'include'),str(source),str(lab/'src/repair.c'),'-o',str(executable)],capture_output=True,timeout=20)
            self.assertEqual(built.returncode,0,built.stderr)
            checked=subprocess.run([str(executable)],capture_output=True,timeout=5)
            self.assertEqual(checked.returncode,0,checked.stderr)

if __name__=="__main__": unittest.main()
