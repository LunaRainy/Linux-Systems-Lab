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
    def checked_lines(self, *args):
        result = execute(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.decode().splitlines()

    def test_normal_zero_exit_decoded(self):
        self.assertEqual(self.checked_lines('--exit', 0), ['EXIT 0','REAPED 1','REMAINING 0'])

    def test_maximum_exit_value_decoded(self):
        self.assertEqual(self.checked_lines('--exit', 255), ['EXIT 255','REAPED 1','REMAINING 0'])

    def test_signal_not_reported_as_normal_exit(self):
        self.assertEqual(self.checked_lines('--signal', 15), ['SIGNAL 15','REAPED 1','REMAINING 0'])

    def test_mixed_status_order_preserved(self):
        self.assertEqual(self.checked_lines('--exit', 3, '--signal', 9, '--exit', 7),
                         ['EXIT 3','SIGNAL 9','EXIT 7','REAPED 3','REMAINING 0'])

    def test_hundred_children_reaped(self):
        lines = self.checked_lines('--repeat', 100, '--exit', 0)
        self.assertEqual(lines, ['EXIT 0']*100 + ['REAPED 100','REMAINING 0'])

    def test_out_of_range_exit_rejected(self):
        result = execute('--exit', 256)
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout, b'')

    def test_empty_task_list_rejected(self):
        result = execute()
        self.assertEqual(result.returncode, 2)
        self.assertTrue(result.stderr)

    def test_total_process_budget_enforced(self):
        result = execute('--repeat', 100, '--exit', 0, '--exit', 1)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b'')

if __name__ == '__main__':
    unittest.main()
