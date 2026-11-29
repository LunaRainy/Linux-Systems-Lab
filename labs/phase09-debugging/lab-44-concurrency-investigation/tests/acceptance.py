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

    def ids(self,mode,n):
        result=json.loads(self.output(mode,n))
        self.assertEqual((result['mode'],result['completed'],result['joined']),(mode,n,2))
        self.assertEqual(sorted(result['ids']),list(range(n)))
    def test_race_repair_under_unique_id_load(self): self.ids('race',100000)
    def test_deadlock_repair_preserves_progress(self): self.ids('deadlock',4097)
    def test_condition_shutdown_without_tasks(self): self.ids('condition',0)
    def test_condition_many_tasks_with_no_missing_wakeup(self): self.ids('condition',100000)
    def test_thread_parameter_lifetime_survives_workload(self): self.ids('lifetime',4097)
    def test_invalid_mode_and_work_limits(self):
        for args in ((),('bad',1),('race',-1),('race',100001),('condition','1x')): self.invalid(*args)
    def test_repeated_creation_and_shutdown(self):
        for _ in range(8): self.ids('lifetime',31)

if __name__=="__main__": unittest.main()
