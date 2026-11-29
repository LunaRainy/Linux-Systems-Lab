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
    def run_ok(self, count):
        directory = tempfile.TemporaryDirectory(prefix='lsl11-')
        self.addCleanup(directory.cleanup)
        output = Path(directory.name) / 'output.bin'
        result = execute('--children', count, '--output', output)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout), output.read_bytes()

    def test_child_identity_and_parent_relation(self):
        data, _ = self.run_ok(1)
        child = data['children'][0]
        self.assertGreater(child['pid'], 0)
        self.assertNotEqual(child['pid'], data['parent_pid'])
        self.assertEqual(child['ppid'], data['parent_pid'])

    def test_private_memory_copy_values(self):
        data, _ = self.run_ok(4)
        self.assertEqual(data['parent_value'], 7)
        self.assertEqual([(c['before'], c['after']) for c in data['children']], [(7,8),(7,9),(7,10),(7,11)])

    def test_synchronized_shared_output_offset(self):
        data, output = self.run_ok(5)
        self.assertEqual(output, b'ABCDE')
        self.assertEqual(data['shared_offset'], 5)

    def test_all_children_reaped_at_maximum_bound(self):
        data, output = self.run_ok(64)
        self.assertEqual(data['reaped'], 64)
        self.assertEqual(len({c['pid'] for c in data['children']}), 64)
        self.assertEqual(output, bytes(65+i%26 for i in range(64)))
        self.assertTrue(all(not Path('/proc', str(c['pid'])).exists() for c in data['children']))

    def test_invalid_count_rejected_without_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'output'
            result = execute('--children', '0', '--output', path)
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)
            self.assertFalse(path.exists())

    def test_missing_parent_directory_reports_io_error(self):
        with tempfile.TemporaryDirectory() as directory:
            result = execute('--children', '2', '--output', Path(directory)/'absent'/'out')
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)

    def test_existing_destination_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'out'
            path.write_bytes(b'preserve')
            result = execute('--children', '2', '--output', path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(path.read_bytes(), b'preserve')

    def test_partial_fork_failure_removes_incomplete_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'out'
            result = execute('--children', '4', '--output', path, '--fail-fork-at', '3')
            self.assertEqual(result.returncode, 2)
            self.assertTrue(result.stderr)
            self.assertFalse(path.exists())

if __name__ == '__main__':
    unittest.main()
