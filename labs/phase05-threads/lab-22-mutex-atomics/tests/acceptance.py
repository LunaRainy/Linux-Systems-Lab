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

    def test_mutex_prevents_lost_updates_under_required_load(self):
        self.assertEqual(self.result('mutex',8,100000), dict(mode='mutex',counter=800000,expected=800000,threads_joined=8))
    def test_atomic_rmw_preserves_required_total(self):
        self.assertEqual(self.result('atomic',8,100000), dict(mode='atomic',counter=800000,expected=800000,threads_joined=8))
    def test_zero_iterations_still_joins_all_workers(self):
        result = self.result('mutex',7,0)
        self.assertEqual((result['counter'],result['expected'],result['threads_joined']), (0,0,7))
    def test_invalid_values_and_total_work_limit(self):
        for args in ((),('mutex',0,1),('atomic',33,1),('atomic',32,1000000),('mutex',1,'3x')):
            self.invalid(*args)
    def test_unsafe_version_is_not_a_normal_service_mode(self):
        self.invalid('unsafe',8,100000)
    def test_repeated_initialization_does_not_retain_old_counter(self):
        for _ in range(10):
            self.assertEqual(self.result('atomic',3,17)['counter'],51)
    def test_invalid_api_preserves_output(self):
        self.api(r'''#include "lab22.h"
#include <errno.h>
int main(void) {
    uint64_t output = 123;
    if (lab22_count(LAB22_MUTEX, 0, 1, &output) != -1 || errno != EINVAL || output != 123) return 1;
    if (lab22_count((enum lab22_mode)99, 1, 1, &output) != -1 || errno != EINVAL || output != 123) return 2;
    return 0;
}''', 'counter.c')

if __name__ == "__main__":
    unittest.main()
