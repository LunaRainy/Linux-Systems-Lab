import ctypes
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
import time
import unittest

BINARY = Path(os.environ['LSL_BINARY']).resolve()
# Linux-only test containment. Orphans from a faulty learner program become this
# test's children, rather than escaping to the host init. This is process-local.
if ctypes.CDLL(None, use_errno=True).prctl(36, 1, 0, 0, 0) == -1:
    raise OSError(ctypes.get_errno(), 'PR_SET_CHILD_SUBREAPER')

def children_of(pid):
    try:
        return {int(value) for value in Path('/proc',str(pid),'task',str(pid),'children').read_text().split()}
    except (FileNotFoundError, ProcessLookupError):
        return set()

def cleanup_tree(process, baseline=()):
    # Snapshot only descendants of this test's Popen child, including new job groups.
    owned = []
    adopted = children_of(os.getpid()) - set(baseline) - {process.pid}
    pending = [process.pid, *adopted]
    while pending and len(owned) < 128:
        parent = pending.pop()
        try:
            children = children_of(parent)
        except (FileNotFoundError, ProcessLookupError):
            continue
        for pid in children:
            try:
                identity = Path('/proc', str(pid), 'stat').read_text().rsplit(')',1)[1].split()[19]
            except (FileNotFoundError, ProcessLookupError):
                continue
            owned.append((pid, identity))
            pending.append(pid)
    for pid, identity in reversed(owned):
        try:
            current = Path('/proc', str(pid), 'stat').read_text().rsplit(')',1)[1].split()[19]
            if current == identity:
                os.kill(pid, signal.SIGKILL)
        except (FileNotFoundError, ProcessLookupError):
            pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    for pid in adopted:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    for pid in children_of(os.getpid()) - set(baseline) - {process.pid}:
        try:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)
        except (ProcessLookupError, ChildProcessError):
            pass

def execute(*args, input=None, cwd=None, env=None, pass_fds=(), timeout=8):
    baseline = children_of(os.getpid())
    process = subprocess.Popen([str(BINARY), *map(str, args)], stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=cwd, env=env,
        pass_fds=pass_fds, start_new_session=True)
    try:
        output, error = process.communicate(input=input, timeout=timeout)
    except BaseException:
        cleanup_tree(process, baseline)
        process.communicate()
        raise
    leftovers = children_of(os.getpid()) - baseline
    if leftovers:
        cleanup_tree(process, baseline)
        raise AssertionError('learner program left unreaped descendants: '+repr(leftovers))
    return subprocess.CompletedProcess(process.args, process.returncode, output, error)

class Acceptance(unittest.TestCase):
    def shell(self, text, cwd=None):
        return execute('--batch', input=text.encode(), cwd=cwd)

    def test_empty_input_exits_successfully(self):
        result = self.shell('\n  \n')
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0,b'',b''))

    def test_cd_updates_shell_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.shell('cd '+directory+'\npwd\nexit 0\n')
            self.assertEqual((result.returncode, result.stdout), (0, (directory+'\n').encode()))

    def test_external_arguments_and_exit_builtin(self):
        result = self.shell('/usr/bin/printf %s hello\nexit 4\n')
        self.assertEqual((result.returncode, result.stdout), (4,b'hello'))

    def test_three_stage_pipeline(self):
        result = self.shell('/usr/bin/printf abc | /usr/bin/tr a-z A-Z | /usr/bin/wc -c\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), b'3')

    def test_file_redirection_input_and_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source, target = Path(directory)/'in', Path(directory)/'out'
            source.write_bytes(b'binary\x00data\n')
            result = self.shell('/bin/cat < '+str(source)+' > '+str(target)+'\n')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(target.read_bytes(), b'binary\x00data\n')

    def test_missing_command_reports_error_and_continues(self):
        result = self.shell('/nonexistent/lsl-shell-command\n/bin/echo alive\nexit 0\n')
        self.assertEqual((result.returncode, result.stdout), (0,b'alive\n'))
        self.assertTrue(result.stderr)

    def test_redirection_failure_is_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.shell('/bin/echo x > '+directory+'/absent/out\n')
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)

    def test_pipeline_child_exec_failure_is_diagnosed(self):
        result = self.shell('/nonexistent/lsl-pipeline | /bin/cat\nexit 0\n')
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stderr)

    def test_background_wait_reaps_before_next_command(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory)/'marker'
            helper = Path(directory)/'child.py'
            helper.write_text('from pathlib import Path; Path('+repr(str(marker))+').write_text("done")')
            result = self.shell(sys.executable+' '+str(helper)+' &\nwait\n/bin/cat '+str(marker)+'\n')
            self.assertEqual((result.returncode, result.stdout), (0,b'done'))

    def test_sigint_foreground_handshake_keeps_shell_alive(self):
        with tempfile.TemporaryDirectory() as directory:
            helper = Path(directory)/'ready.py'
            helper.write_text('import os,signal; print("READY", os.getpid(), flush=True); signal.pause()')
            baseline = children_of(os.getpid())
            process = subprocess.Popen([str(BINARY),'--batch'], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
            child_pid = None
            try:
                process.stdin.write((sys.executable+' '+str(helper)+'\n/bin/echo survived\nexit 0\n').encode())
                process.stdin.flush()
                with selectors.DefaultSelector() as selector:
                    selector.register(process.stdout, selectors.EVENT_READ)
                    self.assertTrue(selector.select(3), 'foreground child did not become ready')
                    ready = process.stdout.readline().split()
                self.assertEqual(len(ready), 2, 'missing READY/PID handshake; stderr may report NOT_IMPLEMENTED')
                self.assertEqual(ready[0], b'READY')
                child_pid = int(ready[1])
                os.kill(process.pid, signal.SIGINT)
                output, error = process.communicate(timeout=5)
                self.assertEqual(process.returncode, 0, error)
                self.assertEqual(output, b'survived\n')
            finally:
                if process.poll() is None:
                    cleanup_tree(process, baseline)
                    process.communicate()
                if children_of(os.getpid()) - baseline:
                    cleanup_tree(process, baseline)

if __name__ == '__main__':
    unittest.main()
