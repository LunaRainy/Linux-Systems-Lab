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
    def session(self, commands, timeout=8):
        result = execute(input=commands.encode(), timeout=timeout)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.decode().splitlines(), result.stderr

    def test_successful_job_starts_exits_and_finishes(self):
        lines, _ = self.session('start ok 0 10 500 /bin/true\nwait\nquit\n')
        self.assertTrue(any(line.startswith('START ok ') and line.endswith(' 1') for line in lines))
        self.assertIn('EXIT ok exit 0', lines)
        self.assertIn('DONE ok 1', lines)
        self.assertEqual(lines[-2:], ['IDLE','BYE'])

    def test_failed_job_has_finite_restarts_and_minimum_interval(self):
        started = time.monotonic()
        lines, _ = self.session('start bad 2 100 500 /bin/false\nwait\nquit\n')
        elapsed = time.monotonic() - started
        starts = [line for line in lines if line.startswith('START bad ')]
        self.assertEqual(len(starts), 3)
        self.assertIn('RESTART bad 2', lines)
        self.assertIn('RESTART bad 3', lines)
        self.assertIn('DONE bad 3', lines)
        self.assertGreaterEqual(elapsed, 0.18)

    def test_timeout_stops_only_owned_task(self):
        lines, _ = self.session('start slow 0 10 100 /bin/sleep 30\nwait\nquit\n')
        self.assertIn('TIMEOUT slow', lines)
        self.assertEqual(lines[-2:], ['IDLE','BYE'])
        pids = [int(line.split()[2]) for line in lines if line.startswith('START slow ')]
        self.assertTrue(pids)
        self.assertTrue(all(not Path('/proc',str(pid)).exists() for pid in pids))

    def test_explicit_stop_and_status(self):
        lines, _ = self.session('start hold 2 100 5000 /bin/sleep 30\nstatus hold\nstop hold\nstatus hold\nquit\n')
        self.assertIn('STATUS hold running 1', lines)
        self.assertIn('STOP hold', lines)
        self.assertIn('STATUS hold stopped 1', lines)
        self.assertEqual(sum(line.startswith('START hold ') for line in lines), 1)

    def test_two_jobs_are_managed_independently(self):
        lines, _ = self.session('start a 0 10 500 /bin/true\nstart b 0 10 500 /bin/false\nwait\nstatus a\nstatus b\nquit\n')
        self.assertIn('STATUS a done 1', lines)
        self.assertIn('STATUS b done 1', lines)
        self.assertIn('EXIT b exit 1', lines)

    def test_invalid_resource_configuration_rejected(self):
        lines, errors = self.session('start bad 99 0 0 /bin/true\nquit\n')
        self.assertFalse(any(line.startswith('START') for line in lines))
        self.assertIn(b'ERROR', errors)
        self.assertEqual(lines, ['BYE'])

    def test_quit_reaps_active_children(self):
        lines, _ = self.session('start owned 0 10 5000 /bin/sleep 30\nquit\n')
        pids = [int(line.split()[2]) for line in lines if line.startswith('START owned ')]
        self.assertEqual(len(pids), 1)
        self.assertEqual(lines[-1], 'BYE')
        self.assertFalse(Path('/proc',str(pids[0])).exists())

    def test_unknown_task_status_reports_error_without_crash(self):
        lines, errors = self.session('status missing\nquit\n')
        self.assertEqual(lines, ['BYE'])
        self.assertIn(b'ERROR', errors)

if __name__ == '__main__':
    unittest.main()
