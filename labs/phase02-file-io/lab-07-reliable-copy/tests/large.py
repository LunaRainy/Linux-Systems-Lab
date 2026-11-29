"""Opt-in 1 GiB acceptance, separate from ordinary bounded tests. Needs ~2 GiB disk."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile


def digest(path):
    checksum = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024*1024), b''):
            checksum.update(block)
    return checksum.digest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True, help='Release-built lab07')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix='lsl07-large-') as directory:
        base = Path(directory)
        source, destination = base/'source', base/'destination'
        with source.open('wb') as stream:
            stream.truncate(1024**3)
            stream.seek(1234567)
            stream.write(bytes(range(256)))
        result = subprocess.run(['/usr/bin/time','-f','%M','-o',str(base/'rss'),
                                 str(args.binary.resolve()),str(source),str(destination)],
                                capture_output=True, timeout=300, check=True)
        if result.stdout or result.stderr:
            raise ValueError('successful copy must have clean standard streams')
        if source.stat().st_size != destination.stat().st_size or digest(source) != digest(destination):
            raise ValueError('1 GiB byte count or SHA-256 mismatch')
        rss = int((base/'rss').read_text().strip())
        if rss > 64*1024:
            raise ValueError(f'RSS {rss} KiB exceeds 64 MiB')
        print(f'1 GiB SHA-256 verified; actual peak RSS={rss} KiB')


if __name__ == '__main__':
    main()
