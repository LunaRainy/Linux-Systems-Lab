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


import contextlib
import selectors
import signal
import time

class SessionAcceptance(Acceptance):
    @contextlib.contextmanager
    def session(self):
        process=subprocess.Popen([BINARY,'session'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE,start_new_session=True)
        try:
            ready=self.line(process)
            self.assertEqual(ready,dict(event='ready',pid=process.pid))
            yield process
            if process.poll() is None:
                process.stdin.write(b'quit\n');process.stdin.flush()
                self.assertEqual(self.line(process),dict(event='bye'))
                out,err=process.communicate(timeout=5)
                self.assertEqual((process.returncode,out,err),(0,b'',b''))
        finally:
            if process.poll() is None:
                os.killpg(process.pid,signal.SIGKILL)
            process.communicate(timeout=5)
    def line(self,process):
        selector=selectors.DefaultSelector();selector.register(process.stdout,selectors.EVENT_READ)
        line=b'';deadline=time.monotonic()+5
        try:
            while b'\n' not in line:
                remaining=deadline-time.monotonic()
                self.assertGreater(remaining,0,'partial response timed out')
                self.assertTrue(selector.select(remaining),'no response before deadline')
                chunk=os.read(process.stdout.fileno(),1)
                self.assertTrue(chunk,'EOF before complete response; learner core may be unimplemented')
                line+=chunk;self.assertLessEqual(len(line),65536)
        finally: selector.close()
        return json.loads(line)
    def send(self,process,text):
        process.stdin.write(text.encode()+b'\n');process.stdin.flush()
        return self.line(process)
    def test_same_process_fd_baseline_is_restored(self):
        with self.session() as process:
            before=len(list(Path(f'/proc/{process.pid}/fd').iterdir()))
            self.assertEqual(self.send(process,'fd 1000'),dict(event='fd',iterations=1000))
            self.assertEqual(len(list(Path(f'/proc/{process.pid}/fd').iterdir())),before)
            self.send(process,'fd 1000')
            self.assertEqual(len(list(Path(f'/proc/{process.pid}/fd').iterdir())),before)
    def test_reopen_has_independent_offset_and_no_fd_growth(self):
        with self.session() as process:
            before=len(list(Path(f'/proc/{process.pid}/fd').iterdir()))
            self.assertEqual(self.send(process,'reopen 73'),dict(event='reopen',observed='a'*73))
            self.assertEqual(len(list(Path(f'/proc/{process.pid}/fd').iterdir())),before)
    def test_pipe_eof_is_not_left_blocked(self):
        with self.session() as process:
            self.assertEqual(self.send(process,'pipe-eof'),dict(event='pipe-eof',bytes=0))
    def test_all_owned_children_are_reaped(self):
        with self.session() as process:
            self.assertEqual(self.send(process,'children 100'),dict(event='children',exited=100))
            children=Path(f'/proc/{process.pid}/task/{process.pid}/children').read_text().strip()
            self.assertEqual(children,'')
    def test_scan_checksum_and_batched_syscall_count(self):
        with tempfile.TemporaryDirectory() as directory:
            trace=Path(directory)/'trace'
            checked=subprocess.run(['strace','-e','trace=read','-o',str(trace),BINARY,'session'],input=b'scan 8192\nquit\n',capture_output=True,timeout=15)
            self.assertEqual(checked.returncode,0,checked.stderr)
            rows=[json.loads(line) for line in checked.stdout.splitlines()]
            self.assertEqual(rows[1],dict(event='scan',bytes=8192,checksum=sum(i%251 for i in range(8192))))
            reads=sum(line.startswith('read(') for line in trace.read_text().splitlines())
            self.assertLess(reads,128,'per-byte reading is not an acceptable repair')
    def test_invalid_command_reports_usage_failure(self):
        result=self.call('session',input=b'fd -1\n')
        self.assertEqual(result.returncode,2,result.stderr)
        self.assertTrue(result.stderr)

if __name__=="__main__": unittest.main()
