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

class DescriptorAcceptance(Base):
    def test_binary_stream_has_no_encoding_transform(self):
        with self.files(bytes(range(256))*129) as (source, _):
            self.success(['read', source], bytes(range(256))*129)
    def test_empty_file_is_clean_eof(self):
        with self.files(b'') as (source, _): self.success(['read', source], b'')
    def test_seek_slice_and_eof_clamping(self):
        with self.files(b'0123456789') as (source, _):
            self.success(['slice', source, '3', '4'], b'3456')
            self.success(['slice', source, '8', '9'], b'89')
    def test_zero_length_does_not_emit_bytes(self):
        with self.files(b'abc') as (source, _): self.success(['slice', source, '1', '0'], b'')
    def test_invalid_numbers_and_arity(self):
        for args in ([], ['slice','x','-1','2'], ['slice','x','0','1048577'], ['slice','x','0','1x'], ['slice','x',str(2**64),'1']): self.error(args, 2)
    def test_open_failures_preserve_error_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.error(['read', Path(tmp)/'missing'], 1)
            denied=Path(tmp)/'denied'; denied.write_bytes(b'x'); denied.chmod(0)
            try: self.error(['read', denied], 1)
            finally: denied.chmod(0o600)
    def test_repeated_reads_preserve_source(self):
        with self.files(b'unchanged') as (source, _):
            for _ in range(20): self.success(['read', source], b'unchanged')
            self.assertEqual(source.read_bytes(), b'unchanged')

if __name__ == '__main__':
    unittest.main()
