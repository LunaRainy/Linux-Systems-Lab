"""Repeat locality measurements, verifying content before reporting any timing."""
import argparse
import json
from pathlib import Path
import platform
import statistics
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', required=True, type=Path)
    args = parser.parse_args()
    rows = []
    for size in (1024,4096,16384,65536):
        for mode in ('sequential','random','stride'):
            measurements = []
            for _ in range(5):
                result = subprocess.run([str(args.binary.resolve()),'access',mode,str(size),'10'], capture_output=True, check=True, timeout=30)
                record = json.loads(result.stdout)
                if record['checksum'] != sum(i%256 for i in range(size))*10 or record['operations'] != size*10:
                    raise ValueError('content mismatch; refuse to report performance')
                measurements.append(record)
            wall = [r['wall_ns'] for r in measurements]
            rows.append(dict(mode=mode,elements=size,repeats=5,wall_ns_median=statistics.median(wall),
                             wall_ns_min=min(wall),wall_ns_max=max(wall),
                             cpu_ns_median=statistics.median(r['cpu_ns'] for r in measurements)))
    print(json.dumps(dict(environment=platform.platform(),build='caller must supply Release binary',
                          hardware_counters='not measured; perf stat optional, never adjust host settings',rows=rows),indent=2))


if __name__=='__main__':
    main()
