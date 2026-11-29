import contextlib
import json
import os
from pathlib import Path
import random
import subprocess
import tempfile
import unittest
BINARY=str(Path(os.environ['LSL_BINARY']).resolve())
class Base(unittest.TestCase):
    def call(self,args,data=None): return subprocess.run([BINARY,*map(str,args)],input=data,capture_output=True,timeout=30)
    def ok(self,args,data=None):
        result=self.call(args,data); self.assertEqual(result.returncode,0,result.stderr); self.assertEqual(result.stderr,b''); return result.stdout
    def err(self,args,code,data=None):
        result=self.call(args,data); self.assertEqual(result.returncode,code,result.stderr); self.assertTrue(result.stderr)
    @contextlib.contextmanager
    def file(self,data):
        with tempfile.TemporaryDirectory(prefix='lsl-memory-') as tmp:
            path=Path(tmp)/'input'; path.write_bytes(data); yield path

class BufferAcceptance(Base):
    def script(self,text,*args): return [json.loads(x) for x in self.ok(args,text.encode()).splitlines()]
    def test_empty_container_and_empty_input(self):
        self.assertEqual(self.ok([],b''),b''); self.assertEqual(self.script('dump\n')[-1],dict(size=0,capacity=0,data=[]))
    def test_growth_preserves_old_elements(self):
        rows=self.script(''.join(f'append {i}\n' for i in range(9)))
        self.assertEqual(rows[-1],dict(size=9,capacity=16,data=list(range(9))))
    def test_resize_zero_initializes_new_slots(self):
        rows=self.script('append 7\nresize 4\nset 2 -8\nresize 1\nresize 3\n')
        self.assertEqual(rows[-1]['data'],[7,0,0]); self.assertEqual(rows[-1]['capacity'],4)
    def test_get_and_pop_follow_size(self):
        rows=self.script('append 11\nappend 12\nget 1\npop\n')
        self.assertEqual(rows[-2]['value'],12); self.assertEqual(rows[-1]['data'],[11])
    def test_bounds_and_numeric_overflow(self):
        for text in ('get 0\n','pop\n','resize 65537\n','append 1000000001\n','resize 18446744073709551615\n','bad\n'): self.err([],2,text.encode())
    def test_realloc_failure_preserves_previous_ownership(self):
        result=self.call(['--fail-alloc','2'],b'append 1\nappend 2\nappend 3\nappend 4\nappend 5\n')
        self.assertEqual(result.returncode,1); self.assertTrue(result.stderr)
        failure=json.loads(result.stdout.splitlines()[-1]); self.assertEqual(failure,dict(error='ENOMEM',data=[1,2,3,4]))
    def test_repeated_create_and_destroy_under_instrumentation(self):
        for _ in range(32): self.assertEqual(self.script('resize 32\nresize 0\ndump\n')[-1]['data'],[])

    def test_binary_buffer_api_growth_failure_and_ownership(self):
        lab=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory(prefix='lsl-buffer-api-') as directory:
            base=Path(directory);source=base/'probe.c';binary=base/'probe'
            source.write_text(r'''#include "lab27.h"
#include <errno.h>
#include <string.h>
int main(void) {
    struct lab27_buffer buffer={0};
    if(lab27_buffer_init(&buffer,NULL)!=0) return 1;
    if(lab27_buffer_append(&buffer,NULL,0)!=0 || buffer.size!=0) return 2;
    const unsigned char first[]={0,255,7};
    unsigned char next[2057]; memset(next,91,sizeof next);
    if(lab27_buffer_append(&buffer,first,sizeof first)!=0 ||
       lab27_buffer_append(&buffer,next,sizeof next)!=0) return 3;
    if(buffer.size!=2060 || memcmp(buffer.data,first,sizeof first)!=0 ||
       memcmp(buffer.data+sizeof first,next,sizeof next)!=0) return 4;
    size_t old_size=buffer.size,old_capacity=buffer.capacity;
    unsigned char *old_data=buffer.data;
    if(lab27_buffer_reserve(&buffer,LAB27_BUFFER_MAX+1U)!=-1 || errno!=E2BIG ||
       buffer.data!=old_data || buffer.size!=old_size || buffer.capacity!=old_capacity) return 5;
    lab27_buffer_destroy(&buffer);
    if(buffer.data!=NULL || buffer.size!=0 || buffer.capacity!=0) return 6;
    struct lab27_alloc_plan failure={0,1};
    if(lab27_buffer_init(&buffer,&failure)!=0) return 7;
    if(lab27_buffer_append(&buffer,first,sizeof first)!=-1 || errno!=ENOMEM ||
       buffer.data!=NULL || buffer.size!=0 || buffer.capacity!=0) return 8;
    lab27_buffer_destroy(&buffer);
    return 0;
}
''',encoding='utf-8')
            compiled=subprocess.run([os.environ.get('CC','gcc'),'-std=c17','-Wall','-Wextra','-Wpedantic','-I',str(lab/'include'),str(source),str(lab/'src/module.c'),'-o',str(binary)],capture_output=True,timeout=20)
            self.assertEqual(compiled.returncode,0,compiled.stderr)
            result=subprocess.run([str(binary)],capture_output=True,timeout=8)
            self.assertEqual(result.returncode,0,'binary buffer API contract failed: '+str(result))

if __name__ == '__main__':
    unittest.main()
