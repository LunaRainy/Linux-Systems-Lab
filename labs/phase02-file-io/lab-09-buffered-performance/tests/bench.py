"""Measured sequential I/O only. Does not clear host caches or invent syscall counts."""
import argparse
import json
import platform
from pathlib import Path
import statistics
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', required=True, type=Path)
    parser.add_argument('--bytes', type=int, default=8*1024*1024)
    args = parser.parse_args()
    if not 1 <= args.bytes <= 64*1024*1024:
        parser.error('--bytes must be 1..64 MiB')
    rows = []
    with tempfile.TemporaryDirectory(prefix='lsl09-bench-') as directory:
        source = Path(directory)/'input'
        data = (bytes(range(256))*((args.bytes+255)//256))[:args.bytes]
        source.write_bytes(data)
        expected = sum(data) % (2**64)
        for mode in ('sys', 'stdio', 'pread'):
            for size in (64, 1024, 16384, 65536):
                measurements = []
                for _ in range(5):
                    result = subprocess.run([str(args.binary.resolve()),mode,str(source),str(size)], capture_output=True, timeout=60, check=True)
                    record = json.loads(result.stdout)
                    if record['bytes'] != len(data) or record['checksum'] != expected:
                        raise ValueError('checksum/size mismatch: refuse performance result')
                    measurements.append(record)
                wall = [m['wall_ns'] for m in measurements]
                median = statistics.median(wall)
                rows.append(dict(mode=mode, buffer=size, repeats=5, wall_ns_median=median,
                                 wall_ns_min=min(wall), wall_ns_max=max(wall),
                                 throughput_bytes_s=len(data)*1e9/median if median else None,
                                 cpu_ns_median=statistics.median(m['cpu_ns'] for m in measurements),
                                 rss_kib_peak=max(m['rss_kib'] for m in measurements),
                                 api_calls_median=statistics.median(m['calls'] for m in measurements)))
    print(json.dumps(dict(environment=platform.platform(), cache='uncontrolled/warm repeated reads',
                          kernel_syscalls='not measured; use strace -c separately', rows=rows), indent=2))


if __name__ == '__main__':
    main()
