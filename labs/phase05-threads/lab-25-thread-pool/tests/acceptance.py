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

    def check_run(self, threads, capacity, tasks):
        result=self.result('run',threads,capacity,tasks)
        self.assertEqual((result['submitted'],result['accepted'],result['completed']), (tasks,tasks,tasks))
        self.assertEqual((result['rejected'],result['discarded'],result['joined']), (0,0,threads))
        self.assertEqual(sorted(result['ids']),list(range(tasks)))
    def test_required_one_hundred_thousand_unique_jobs(self):
        self.check_run(4,128,100000)
    def test_single_worker_capacity_one_has_bounded_backpressure(self):
        self.check_run(1,1,4097)
    def test_maximum_workers_empty_shutdown(self):
        self.check_run(32,1,0)
    def test_invalid_limits_are_not_resource_allocations(self):
        for args in ((),('run',0,1,1),('run',33,1,1),('run',1,0,1),('run',1,4097,1),('run',1,1,100001)):
            self.invalid(*args)
    def test_repeated_pool_creation_has_no_old_job_state(self):
        for _ in range(8): self.check_run(3,2,31)
    def test_queue_full_rejection_and_drain_ownership(self):
        self.api(POOL_PROBE.replace('POLICY','LAB25_DRAIN').replace('COMPLETED','2').replace('DISCARDED','0'),'pool.c')
    def test_discard_only_skips_queued_jobs_and_cleans_once(self):
        self.api(POOL_PROBE.replace('POLICY','LAB25_DISCARD').replace('COMPLETED','1').replace('DISCARDED','1'),'pool.c')

POOL_PROBE = '#include "pool.h"\n#include <errno.h>\n#include <pthread.h>\n#include <semaphore.h>\n#include <stdatomic.h>\n#include <sched.h>\nstatic sem_t started, release_work, close_started;\nstatic atomic_int ran, cleaned;\nstatic lab25_pool *pool;\nstatic void blocked(void *unused) { (void)unused; atomic_fetch_add(&ran,1); sem_post(&started); while(sem_wait(&release_work)!=0 && errno==EINTR) {} }\nstatic void quick(void *unused) { (void)unused; atomic_fetch_add(&ran,1); }\nstatic void dispose(void *unused) { (void)unused; atomic_fetch_add(&cleaned,1); }\nstatic void *closer(void *unused) {\n    (void)unused; sem_post(&close_started);\n    int result=lab25_pool_close(pool,POLICY);\n    return result==0 ? NULL : (void*)&pool;\n}\nint main(void) {\n    atomic_init(&ran,0); atomic_init(&cleaned,0);\n    if(sem_init(&started,0,0)!=0 || sem_init(&release_work,0,0)!=0 || sem_init(&close_started,0,0)!=0) return 1;\n    pool=lab25_pool_create(1,1); if(pool==NULL) return 2;\n    struct lab25_job first={blocked,dispose,NULL}, second={quick,dispose,NULL};\n    if(lab25_pool_submit(pool,first,1)!=0) return 3;\n    while(sem_wait(&started)!=0) if(errno!=EINTR) return 4;\n    if(lab25_pool_submit(pool,second,0)!=0) return 5;\n    if(lab25_pool_submit(pool,second,0)!=-1 || errno!=EAGAIN) return 6;\n    pthread_t thread; if(pthread_create(&thread,NULL,closer,NULL)!=0) return 7;\n    while(sem_wait(&close_started)!=0) if(errno!=EINTR) return 8;\n    /* Observe closed admission via nonblocking submit before unblocking worker.\n     * Each failed EAGAIN remains caller-owned. EPIPE proves close has started. */\n    for(;;) {\n        if(lab25_pool_submit(pool,second,0)==0) return 9;\n        if(errno==EPIPE) break;\n        if(errno!=EAGAIN) return 10;\n        sched_yield();\n    }\n    if(sem_post(&release_work)!=0) return 11;\n    void *status=NULL; if(pthread_join(thread,&status)!=0 || status!=NULL) return 12;\n    struct lab25_stats stats;\n    if(lab25_pool_stats(pool,&stats)!=0 || stats.accepted!=2 || stats.completed!=COMPLETED || stats.discarded!=DISCARDED || stats.queued!=0 || stats.running!=0 || stats.joined!=1) return 13;\n    if(atomic_load(&ran)!=COMPLETED || atomic_load(&cleaned)!=2) return 14;\n    if(lab25_pool_close(pool,POLICY)!=0) return 15;\n    lab25_pool_destroy(pool);\n    if(sem_destroy(&started)!=0 || sem_destroy(&release_work)!=0 || sem_destroy(&close_started)!=0) return 16;\n    return 0;\n}'

if __name__ == "__main__":
    unittest.main()
