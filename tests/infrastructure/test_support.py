import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import support


class BoundedProcessTests(unittest.TestCase):
    def run_python(self,code,**kwargs):
        return support.run_bounded([sys.executable,'-c',code],**kwargs)

    def test_binary_input_and_separate_streams(self):
        data=bytes(range(256))*4096
        result=self.run_python("import sys; d=sys.stdin.buffer.read(); sys.stdout.buffer.write(d); sys.stderr.write('diagnostic')",input=data)
        self.assertEqual((result.returncode,result.stdout,result.stderr),(0,data,b'diagnostic'))

    def test_empty_input_closes_pipe(self):
        result=self.run_python('import sys; print(len(sys.stdin.buffer.read()))',input=b'',sanitized=True)
        self.assertEqual(result.stdout,b'0\n')

    def test_closed_stdin_does_not_deadlock_large_parent_write(self):
        result=self.run_python("import os; os.close(0); print('done')",input=b'x'*1024*1024)
        self.assertEqual((result.returncode,result.stdout),(0,b'done\n'))

    def test_stdout_budget_rejects_unbounded_capture(self):
        with self.assertRaises(support.OutputLimitExceeded):
            self.run_python("print('x'*1000000)",max_output=1024)

    def test_combined_stdout_stderr_budget(self):
        with self.assertRaises(support.OutputLimitExceeded):
            self.run_python("import sys; sys.stdout.write('x'*600); sys.stderr.write('y'*600)",max_output=1024)

    def test_no_output_wait_has_real_deadline(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_python('import signal; signal.pause()',timeout=0.1)

    def test_closed_output_does_not_disable_deadline(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            self.run_python('import os,signal; os.close(1); os.close(2); signal.pause()',timeout=0.1)

    def test_nonblocking_read_race_is_retried(self):
        original=os.read; triggered=False
        def read(fd,count):
            nonlocal triggered
            if not triggered and not os.get_blocking(fd):
                triggered=True
                raise BlockingIOError()
            return original(fd,count)
        with patch.object(support.os,'read',side_effect=read):
            result=self.run_python("print('ready')")
        self.assertEqual(result.stdout,b'ready\n')

    def test_nonblocking_write_race_is_retried(self):
        original=os.write; triggered=False
        def write(fd,data):
            nonlocal triggered
            if not triggered and not os.get_blocking(fd):
                triggered=True
                raise BlockingIOError()
            return original(fd,data)
        with patch.object(support.os,'write',side_effect=write):
            result=self.run_python('import sys; sys.stdout.buffer.write(sys.stdin.buffer.read())',input=b'x'*100000)
        self.assertEqual(result.stdout,b'x'*100000)

    def test_invalid_limits_fail_before_creating_child(self):
        for kwargs in (dict(timeout=0),dict(max_output=0),dict(timeout=float('nan')),dict(max_output=1.5)):
            with self.assertRaises(ValueError): self.run_python('pass',**kwargs)
        with self.assertRaises(TypeError): self.run_python('pass',input='text')

    def test_selector_setup_failure_still_reaps_created_child(self):
        created=[]; original=subprocess.Popen
        def start(*args,**kwargs):
            process=original(*args,**kwargs); created.append(process); return process
        with patch.object(support.subprocess,'Popen',side_effect=start), patch.object(support.selectors,'DefaultSelector',side_effect=OSError('injected EMFILE')):
            with self.assertRaises(OSError): self.run_python('import signal; signal.pause()')
        self.assertEqual(len(created),1)
        self.assertIsNotNone(created[0].poll())


if __name__=='__main__': unittest.main()
