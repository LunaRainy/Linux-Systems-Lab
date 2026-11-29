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
    def test_stdout_and_success_exit(self):
        result = execute('--', '/usr/bin/printf', 'hello')
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, b'hello', b''))

    def test_argument_with_spaces_preserved(self):
        result = execute('--', '/usr/bin/printf', '<%s>', 'hello world')
        self.assertEqual((result.returncode, result.stdout), (0, b'<hello world>'))

    def test_environment_inherited(self):
        environment = dict(os.environ, LSL_EXEC_PROBE='inherited-value')
        result = execute('--', sys.executable, '-c', 'import os; print(os.environ["LSL_EXEC_PROBE"])', env=environment)
        self.assertEqual((result.returncode, result.stdout), (0, b'inherited-value\n'))

    def test_child_nonzero_exit_is_preserved(self):
        result = execute('--', sys.executable, '-c', 'raise SystemExit(42)')
        self.assertEqual(result.returncode, 42)

    def test_missing_command_returns_127_with_diagnostic(self):
        result = execute('--', '/nonexistent/lsl-command-12')
        self.assertEqual(result.returncode, 127)
        self.assertTrue(result.stderr)

    def test_nonexecutable_file_returns_126(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'no-exec'
            path.write_text('data')
            path.chmod(0o600)
            result = execute('--', path)
            self.assertEqual(result.returncode, 126)
            self.assertTrue(result.stderr)

    def test_cloexec_closes_only_selected_inherited_fd(self):
        with tempfile.TemporaryFile() as selected, tempfile.TemporaryFile() as other:
            selected_fd, other_fd = selected.fileno(), other.fileno()
            code = 'import os,sys; print(int(os.path.exists("/proc/self/fd/"+sys.argv[1])), int(os.path.exists("/proc/self/fd/"+sys.argv[2])))'
            result = execute('--close-fd', selected_fd, '--', sys.executable, '-c', code,
                             selected_fd, other_fd, pass_fds=(selected_fd, other_fd))
            self.assertEqual((result.returncode, result.stdout), (0, b'0 1\n'))

    def test_missing_command_is_usage_error(self):
        result = execute('--')
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr)

    def test_signaled_command_status_mapping(self):
        result = execute('--', sys.executable, '-c', 'import os,signal; os.kill(os.getpid(), signal.SIGTERM)')
        self.assertEqual(result.returncode, 128 + signal.SIGTERM)

if __name__ == '__main__':
    unittest.main()
