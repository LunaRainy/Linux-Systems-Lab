"""Collect actual comparable samples; unimplemented or wrong programs fail."""
import argparse
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess


def validate(record, kind, variant, size):
    if (record["kind"], record["variant"], record["size"], record["repeats"]) != (kind, variant, size, 5):
        raise ValueError("benchmark identity/workload mismatch")
    if record["checksum"] != sum(index % 251 for index in range(size)):
        raise ValueError("wrong result; refuse performance claim")
    samples = record["samples_ns"]
    if len(samples) != 5 or any(type(value) is not int or value < 0 for value in samples):
        raise ValueError("five real nonnegative samples required")
    if (record["median_ns"], record["min_ns"], record["max_ns"]) != (statistics.median(samples), min(samples), max(samples)):
        raise ValueError("summary differs from raw samples")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    args = parser.parse_args()
    rows = []
    for kind in ("cpu", "syscall", "allocation", "lock", "cache", "wait"):
        for size in (64, 1024, 16384, 65536):
            for variant in ("baseline", "optimized"):
                result = subprocess.run([str(args.binary.resolve()), kind, variant, str(size), "5"],
                                        capture_output=True, timeout=30, check=True)
                record = json.loads(result.stdout)
                validate(record, kind, variant, size)
                rows.append(record)
    print(json.dumps(dict(environment=platform.platform(), logical_cpus=os.cpu_count(),
                          memory=Path("/proc/meminfo").read_text().splitlines()[0],
                          build_requirement="Release; record actual compiler/options in report",
                          perf="not automatically measured; report supported counters separately",
                          rows=rows), indent=2))


if __name__ == "__main__":
    main()
