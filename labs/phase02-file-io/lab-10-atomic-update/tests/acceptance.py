import contextlib
import hashlib
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import tempfile
import time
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

class AtomicUpdateAcceptance(Base):
    def test_create_new_target_and_secure_permissions(self):
        with self.files(b'new\0binary') as (source,target):
            self.success([source,target],b''); self.assertEqual(target.read_bytes(),b'new\0binary'); self.assertEqual(target.stat().st_mode&0o777,0o600)
    def test_replace_existing_without_leftover_temporary_files(self):
        with self.files(b'new') as (source,target):
            target.write_bytes(b'old'); self.success([source,target],b''); self.assertEqual(target.read_bytes(),b'new')
            self.assertEqual(sorted(p.name for p in target.parent.iterdir()),['destination','source'])
    def test_empty_update_and_input_preserved(self):
        with self.files(b'') as (source,target):
            target.write_bytes(b'old'); self.success([source,target],b''); self.assertEqual(target.read_bytes(),b''); self.assertEqual(source.read_bytes(),b'')
    def test_input_failure_preserves_original_target(self):
        with self.files(b'new') as (source,target):
            source.unlink(); target.write_bytes(b'old'); self.error([source,target],1); self.assertEqual(target.read_bytes(),b'old')
    def test_target_symlink_is_replaced_not_followed(self):
        with self.files(b'new') as (source,target):
            other=target.parent/'other'; other.write_bytes(b'keep'); target.symlink_to(other)
            self.success([source,target],b''); self.assertFalse(target.is_symlink()); self.assertEqual(other.read_bytes(),b'keep')
    def test_kill_at_checkpoints_yields_old_or_complete_new(self):
        for stage,expected in [('written',b'old'),('file-synced',b'old'),('renamed',b'new'),('dir-synced',b'new')]:
            with self.files(b'new') as (source,target):
                target.write_bytes(b'old')
                with subprocess.Popen([BINARY,'--checkpoint',stage,str(source),str(target)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True) as process:
                    try:
                        selector=selectors.DefaultSelector(); selector.register(process.stderr,selectors.EVENT_READ)
                        try:
                            deadline=time.monotonic()+5
                            line=b''
                            while b'\n' not in line:
                                remaining=deadline-time.monotonic()
                                self.assertGreater(remaining,0,'partial checkpoint timed out')
                                self.assertTrue(selector.select(timeout=remaining),'no checkpoint handshake')
                                chunk=os.read(process.stderr.fileno(),1024)
                                self.assertTrue(chunk,'EOF before checkpoint')
                                line+=chunk
                                self.assertLessEqual(len(line),4096,'checkpoint too long')
                            self.assertEqual(line,f'CHECKPOINT {stage}\n'.encode())
                        finally: selector.close()
                    finally:
                        try: os.killpg(process.pid,signal.SIGKILL)
                        except ProcessLookupError: pass
                        process.communicate(timeout=5)
                self.assertEqual(target.read_bytes(),expected)
    def test_cleanup_does_not_follow_symlinks_or_remove_unrelated_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); (base/'.lsl-update-old').write_bytes(b'x'); (base/'keep').write_bytes(b'k'); (base/'.lsl-update-link').symlink_to(base/'keep')
            self.success(['cleanup',base],b''); self.assertFalse((base/'.lsl-update-old').exists()); self.assertTrue((base/'.lsl-update-link').is_symlink()); self.assertEqual((base/'keep').read_bytes(),b'k')
    def test_invalid_checkpoint_or_arity(self):
        for args in ([],['--checkpoint','bad','a','b'],['a']): self.error(args,2)

if __name__ == '__main__':
    unittest.main()
