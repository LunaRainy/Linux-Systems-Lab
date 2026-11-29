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

class MetadataAcceptance(Base):
    def listing(self,path): return json.loads(self.success(['ls',path]))
    def test_sorted_listing_with_exact_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); (base/'z').write_bytes(b'hello'); (base/'a').mkdir()
            result=self.listing(base); self.assertEqual([x['name'] for x in result],['a','z'])
            for item in result:
                stat=(base/item['name']).lstat(); self.assertEqual((item['size'],item['blocks'],item['mode']),(stat.st_size,stat.st_blocks,stat.st_mode&0o777))
            self.assertEqual([x['type'] for x in result],['directory','file'])
    def test_empty_directory_has_no_dot_entries(self):
        with tempfile.TemporaryDirectory() as tmp: self.assertEqual(self.listing(tmp),[])
    def test_symlink_loop_is_an_entry_not_recursion(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); (base/'loop').symlink_to(base,target_is_directory=True)
            self.assertEqual(self.listing(base)[0]['type'],'symlink')
            result=json.loads(self.success(['du',base])); self.assertEqual(result['entries'],2)
    def test_du_independent_logical_and_allocated_sums(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); (base/'sub').mkdir(); (base/'sub/a').write_bytes(b'123'); (base/'b').write_bytes(b'45')
            paths=[base,base/'sub',base/'sub/a',base/'b']; stats=[p.lstat() for p in paths]
            self.assertEqual(json.loads(self.success(['du',base])),dict(logical_bytes=sum(s.st_size for s in stats),allocated_bytes=sum(s.st_blocks*512 for s in stats),entries=4))
    def test_sparse_file_metadata_is_not_size_equals_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'sparse'
            with path.open('wb') as stream: stream.truncate(8*1024*1024)
            item=self.listing(tmp)[0]; stat=path.lstat()
            self.assertEqual((item['size'],item['blocks']),(stat.st_size,stat.st_blocks))
    def test_missing_and_denied_directories_are_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp); self.error(['ls',base/'missing'],1); denied=base/'denied'; denied.mkdir(); denied.chmod(0)
            try: self.error(['du',denied],1)
            finally: denied.chmod(0o700)
    def test_usage_and_non_directory_listing(self):
        for args in ([],['unknown','x'],['ls']): self.error(args,2)
        with self.files(b'x') as (source,_): self.error(['ls',source],1)

    def test_utf8_names_are_json_escaped_and_byte_sorted(self):
        names = ['z', 'a"line\nbreak', '中文', 'é']
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for name in names:
                (base / name).write_bytes(b'x')
            self.assertEqual([item['name'] for item in self.listing(base)],
                             sorted(names, key=lambda item: item.encode('utf-8')))

    def test_depth_limit_reports_incomplete_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            current = base
            for _ in range(129):
                current = current / 'd'
                current.mkdir()
            self.error(['du', base], 1)

if __name__ == '__main__':
    unittest.main()
