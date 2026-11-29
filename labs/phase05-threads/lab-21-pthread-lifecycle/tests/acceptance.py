import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

LAB = Path(__file__).resolve().parents[1]
BINARY = str(Path(os.environ['LSL_BINARY']).resolve())

class Acceptance(unittest.TestCase):
    def call(self, *args):
        return subprocess.run([BINARY, *map(str, args)], capture_output=True, timeout=15)
    def result(self, *args):
        completed = self.call(*args)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(completed.stderr, b'')
        return json.loads(completed.stdout)
    def invalid(self, *args):
        completed = self.call(*args)
        self.assertEqual(completed.returncode, 2, completed.stderr)
        self.assertEqual(completed.stdout, b'')
        self.assertTrue(completed.stderr)
    def api(self, text, *sources):
        with tempfile.TemporaryDirectory(prefix='lsl-thread-api-') as directory:
            base = Path(directory)
            source = base/'probe.c'
            source.write_text(text, encoding='utf-8')
            command = [os.environ.get('CC', 'gcc'), '-std=c17', '-D_POSIX_C_SOURCE=200809L',
                       '-Wall', '-Wextra', '-Wpedantic', '-I', str(LAB/'include'), str(source)]
            command += [str(LAB/'src'/name) for name in sources]
            command += ['-pthread', '-o', str(base/'probe')]
            compiled = subprocess.run(command, capture_output=True, timeout=25)
            self.assertEqual(compiled.returncode, 0, compiled.stderr)
            checked = subprocess.run([str(base/'probe')], capture_output=True, timeout=10)
            self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_joined_tasks_are_partitioned_exactly_once(self):
        self.assertEqual(self.result('join', 8, 100000), dict(submitted=100000, completed=100000,
                         sum=4999950000, threads=8, live_threads=0))
    def test_detached_tasks_complete_before_shared_storage_expires(self):
        self.assertEqual(self.result('detach', 4, 4097), dict(submitted=4097, completed=4097,
                         sum=8390656, threads=4, live_threads=0))
    def test_empty_workload_still_reclaims_workers(self):
        result = self.result('join', 3, 0)
        self.assertEqual((result['completed'], result['sum'], result['threads'], result['live_threads']), (0,0,3,0))
    def test_more_workers_than_tasks(self):
        result = self.result('join', 32, 3)
        self.assertEqual((result['submitted'],result['completed'],result['sum'],result['live_threads']), (3,3,3,0))
    def test_invalid_thread_task_and_mode_inputs(self):
        for args in ((), ('bad',1,2), ('join',0,1), ('join',33,1), ('join',1,100001), ('join','1x',1)):
            self.invalid(*args)
    def test_repeated_independent_invocations_finish_cleanly(self):
        for _ in range(12):
            result = self.result('detach',2,17)
            self.assertEqual((result['completed'],result['sum'],result['live_threads']), (17,136,0))
    def test_null_api_arguments_are_rejected(self):
        self.api(r'''#include "lab21.h"
#include <errno.h>
#include <stddef.h>
int main(void) {
    struct lab21_result result = {0};
    if (lab21_run(NULL, &result) != -1 || errno != EINVAL) return 1;
    struct lab21_options options = {LAB21_JOIN, 1, 1};
    if (lab21_run(&options, NULL) != -1 || errno != EINVAL) return 2;
    return 0;
}''', 'worker.c')

if __name__ == "__main__":
    unittest.main()
