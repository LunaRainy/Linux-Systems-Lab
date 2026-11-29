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

    def test_bidirectional_stress_completes_with_conserved_total(self):
        self.assertEqual(self.result('--rounds',100000), dict(balances=[1000000,1000000],total=2000000,completed=200000,threads_joined=2))
    def test_empty_transfer_run_still_reclaims_threads(self):
        result=self.result('--rounds',0)
        self.assertEqual((result['completed'],result['threads_joined'],result['total']), (0,2,2000000))
    def test_invalid_rounds_and_syntax(self):
        for args in ((),('--rounds',-1),('--rounds',100001),('--rounds','1x'),('--unknown',1)):
            self.invalid(*args)
    def test_repeated_runs_have_no_persistent_balance_state(self):
        for _ in range(8):
            self.assertEqual(self.result('--rounds',127)['balances'],[1000000,1000000])
    def test_same_account_rejected_without_recursive_locking(self):
        self.api(r'''#include "accounts.h"
#include <errno.h>
int main(void) {
    struct lab24_accounts a; if(lab24_init(&a,10)!=0) return 1;
    if(lab24_transfer(&a,0,0,1)!=-1 || errno!=EINVAL) return 2;
    if(a.item[0].balance!=10 || a.item[1].balance!=10) return 3;
    return lab24_destroy(&a)==0 ? 0:4;
}''','accounts.c')
    def test_insufficient_funds_and_overflow_preserve_balances(self):
        self.api(r'''#include "accounts.h"
#include <errno.h>
int main(void) {
    struct lab24_accounts a; if(lab24_init(&a,10)!=0) return 1;
    if(lab24_transfer(&a,0,1,11)!=-1 || errno!=EAGAIN) return 2;
    if(a.item[0].balance!=10 || a.item[1].balance!=10) return 3;
    a.item[1].balance=UINT64_MAX;
    if(lab24_transfer(&a,0,1,1)!=-1 || errno!=EOVERFLOW) return 4;
    if(a.item[0].balance!=10 || a.item[1].balance!=UINT64_MAX) return 5;
    return lab24_destroy(&a)==0 ? 0:6;
}''','accounts.c')

if __name__ == "__main__":
    unittest.main()
