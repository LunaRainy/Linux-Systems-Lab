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

    def check_ids(self, result, tasks, count):
        self.assertEqual((result['accepted'],result['consumed'],len(result['ids'])), (count,count,count))
        self.assertEqual(len(set(result['ids'])), count)
        self.assertTrue(all(type(item) is int and 0 <= item < tasks for item in result['ids']))
        self.assertIs(result['closed'],True)
        self.assertEqual(result['waiting_threads'],0)
    def test_required_unique_task_load(self):
        result=self.result(4,4,128,100000)
        self.check_ids(result,100000,100000)
        self.assertEqual(sorted(result['ids']),list(range(100000)))
    def test_capacity_one_with_multiple_waiters(self):
        self.check_ids(self.result(8,8,1,4097),4097,4097)
    def test_empty_queue_closure_wakes_consumers(self):
        self.check_ids(self.result(2,8,1,0),0,0)
    def test_early_close_drains_accepted_tasks(self):
        self.check_ids(self.result(4,3,2,1000,'--close-after',17),1000,17)
    def test_close_before_first_submission(self):
        self.check_ids(self.result(3,3,1,100,'--close-after',0),100,0)
    def test_invalid_limits_and_options(self):
        for args in ((),(0,1,1,1),(1,17,1,1),(1,1,0,1),(1,1,4097,1),(1,1,1,1000001),(1,1,1,3,'--close-after',4)):
            self.invalid(*args)
    def test_closed_queue_api_preserves_out_and_rejects_push(self):
        self.api(r'''#include "queue.h"
#include <errno.h>
int main(void) {
    lab23_queue *q=lab23_queue_create(1); if(q==0) return 1;
    if(lab23_queue_push(q,91)!=0 || lab23_queue_close(q)!=0 || lab23_queue_close(q)!=0) return 2;
    uint64_t value=0; if(lab23_queue_pop(q,&value)!=1 || value!=91) return 3;
    value=123; if(lab23_queue_pop(q,&value)!=0 || value!=123) return 4;
    if(lab23_queue_push(q,5)!=-1 || errno!=EPIPE) return 5;
    lab23_queue_destroy(q); return 0;
}''', 'queue.c')

if __name__ == "__main__":
    unittest.main()
