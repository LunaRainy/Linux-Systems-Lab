import contextlib
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import tempfile
import unittest

BINARY = str(Path(os.environ['LSL_BINARY']).resolve())

class Base(unittest.TestCase):
    def call(self,args):
        return subprocess.run([BINARY,*map(str,args)],capture_output=True,timeout=8)
    def success(self,args,expected=None):
        result=self.call(args)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stderr,b'')
        if expected is not None: self.assertEqual(result.stdout,expected)
        return result.stdout
    def error(self,args,code):
        result=self.call(args)
        self.assertEqual(result.returncode,code,result.stderr)
        self.assertEqual(result.stdout,b'')
        self.assertTrue(result.stderr)
    @contextlib.contextmanager
    def files(self,data):
        with tempfile.TemporaryDirectory(prefix='lsl-file-') as tmp:
            source=Path(tmp)/'source'; source.write_bytes(data)
            yield source,Path(tmp)/'destination'

class BufferedAcceptance(Base):
    def measure(self,mode,path,buffer): return json.loads(self.success([mode,path,str(buffer)]))
    def test_modes_compute_same_independent_checksum(self):
        data=bytes(range(256))*11
        with self.files(data) as (source,_):
            for mode in ('sys','stdio','pread'):
                result=self.measure(mode,source,127); self.assertEqual((result['bytes'],result['checksum']),(len(data),sum(data)))
    def test_empty_file_counts_eof_call(self):
        with self.files(b'') as (source,_):
            result=self.measure('sys',source,4096); self.assertEqual((result['bytes'],result['checksum'],result['calls']),(0,0,1))
    def test_unbuffered_call_accounting(self):
        with self.files(b'abcdefghij') as (source,_):
            self.assertEqual(self.measure('sys',source,3)['calls'],5)
            self.assertEqual(self.measure('pread',source,10)['calls'],2)
    def test_measurement_fields_have_correct_domains(self):
        with self.files(b'abc'*100) as (source,_):
            result=self.measure('stdio',source,8)
            for key in ('wall_ns','cpu_ns','rss_kib','calls'): self.assertIsInstance(result[key],int); self.assertGreaterEqual(result[key],0)
            self.assertGreater(result['rss_kib'],0)
    def test_four_buffer_sizes_do_not_change_result(self):
        with self.files(b'123456789') as (source,_):
            for size in (1,64,4096,65536): self.assertEqual(self.measure('pread',source,size)['checksum'],477)
    def test_invalid_mode_buffer_and_arity(self):
        for args in ([],['bad','x','1'],['sys','x','0'],['sys','x','1048577'],['sys','x','2x']): self.error(args,2)
    def test_io_failure_is_not_a_zero_byte_success(self):
        with tempfile.TemporaryDirectory() as tmp: self.error(['sys',Path(tmp)/'missing','4096'],1)

if __name__ == '__main__':
    unittest.main()
