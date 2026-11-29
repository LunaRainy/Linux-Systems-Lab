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

class CopyAcceptance(Base):
    def test_binary_digest_across_block_boundaries(self):
        data=bytes(range(256))*513+b'\0end'
        with self.files(data) as (source,destination):
            self.success(['--buffer','127',source,destination], b'')
            self.assertEqual(hashlib.sha256(destination.read_bytes()).digest(),hashlib.sha256(data).digest())
    def test_empty_copy_creates_empty_destination(self):
        with self.files(b'') as (source,destination):
            self.success([source,destination],b''); self.assertEqual(destination.read_bytes(),b'')
    def test_existing_destination_requires_explicit_authority(self):
        with self.files(b'new') as (source,destination):
            destination.write_bytes(b'old'); self.error([source,destination],1)
            self.assertEqual(destination.read_bytes(),b'old')
            self.success(['--force',source,destination],b''); self.assertEqual(destination.read_bytes(),b'new')
    def test_aliases_rejected_before_truncation(self):
        with self.files(b'preserve') as (source,destination):
            os.link(source,destination); self.error(['--force',source,destination],1)
            self.assertEqual(source.read_bytes(),b'preserve')
            destination.unlink(); destination.symlink_to(source)
            self.error(['--force',source,destination],1); self.assertEqual(source.read_bytes(),b'preserve')
    def test_invalid_buffer_and_arity(self):
        for args in ([],['--buffer','0','a','b'],['--buffer','1048577','a','b'],['--buffer','x','a','b'],['a']): self.error(args,2)
    def test_missing_source_does_not_create_destination(self):
        with self.files(b'x') as (source,destination):
            source.unlink(); self.error([source,destination],1); self.assertFalse(destination.exists())
    def test_destination_directory_and_denied_source(self):
        with self.files(b'x') as (source,destination):
            self.error([source,source.parent],1); source.chmod(0)
            try: self.error([source,destination],1)
            finally: source.chmod(0o600)

if __name__ == '__main__':
    unittest.main()
