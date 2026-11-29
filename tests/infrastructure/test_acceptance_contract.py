import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
import check_acceptance as contract


class AcceptanceContractTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.lab=Path(self.temp.name); (self.lab/'src').mkdir()
        (self.lab/'src/main.c').write_text('/* TODO(LAB-01) */ NOT_IMPLEMENTED')
        (self.lab/'lab.json').write_text(json.dumps(dict(id='01',tests=['test_'+str(i) for i in range(6)])))
        self.result=dict(passed=False,returncode=1,timed_out=False,test_count=6,output='FAIL: test_core\nAssertionError: 77 != 0')
        self.stack=contextlib.ExitStack(); self.addCleanup(self.stack.close)
        self.stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
        self.stack.enter_context(patch.object(contract.check_skeleton,'check'))
        self.executor=self.stack.enter_context(patch.object(contract,'run_acceptance',return_value=self.result))

    def test_untouched_core_requires_real_negative_acceptance(self):
        contract.check(self.lab,Path('/fake/binary'))
        self.executor.assert_called_once()

    def test_false_positive_acceptance_is_rejected(self):
        self.result.update(passed=True,returncode=0)
        with self.assertRaisesRegex(ValueError,'incorrectly passed'): contract.check(self.lab,Path('/fake'))

    def test_framework_error_is_not_valid_unimplemented_state(self):
        self.result['output']='ERROR: import failure NOT_IMPLEMENTED'
        with self.assertRaisesRegex(ValueError,'harness error'): contract.check(self.lab,Path('/fake'))

    def test_no_explicit_todo_diagnostic_rejected(self):
        self.result['output']='segmentation fault'
        with self.assertRaises(ValueError): contract.check(self.lab,Path('/fake'))

    def test_assertion_need_not_repeat_captured_stderr(self):
        self.result['output']="FAIL: test_core\nAssertionError: 77 != 0; payload b'ERROR:'"
        contract.check(self.lab,Path('/fake'))

    def test_incomplete_and_timed_out_suites_rejected(self):
        self.result['test_count']=0
        with self.assertRaisesRegex(ValueError,'omitted'): contract.check(self.lab,Path('/fake'))
        self.result.update(test_count=6,timed_out=True)
        with self.assertRaises(ValueError): contract.check(self.lab,Path('/fake'))

    def test_changed_source_must_pass_its_tests(self):
        (self.lab/'src/main.c').write_text('int main(void){return 0;}')
        with self.assertRaisesRegex(ValueError,'failed strict'): contract.check(self.lab,Path('/fake'))
        self.result.update(passed=True,returncode=0,output='OK')
        contract.check(self.lab,Path('/fake'))

    def test_cli_success_and_failure_exit_codes(self):
        self.assertEqual(contract.main(['--lab-dir',str(self.lab),'--binary','/fake']),0)
        self.result['timed_out']=True
        self.assertEqual(contract.main(['--lab-dir',str(self.lab),'--binary','/fake']),1)


if __name__=='__main__': unittest.main()
