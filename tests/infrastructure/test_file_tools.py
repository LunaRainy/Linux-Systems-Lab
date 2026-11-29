"""Test measurement-tool decisions with controlled peers; never certify a learner."""
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT/relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


bench = load('io_bench', 'labs/phase02-file-io/lab-09-buffered-performance/tests/bench.py')
large = load('large_copy', 'labs/phase02-file-io/lab-07-reliable-copy/tests/large.py')
locality = load('locality_bench', 'labs/phase06-memory/lab-30-cache-locality/tests/bench.py')


class IOMeasurementTests(unittest.TestCase):
    def run_tool(self, record=None, size='4096', error=None):
        def peer(command, **kwargs):
            if error:
                raise error
            data = Path(command[2]).read_bytes()
            result = dict(bytes=len(data), checksum=sum(data), wall_ns=100000,
                          cpu_ns=50000, rss_kib=10000, calls=3)
            result.update(record or {})
            return subprocess.CompletedProcess(command, 0, json.dumps(result).encode(), b'')
        output = io.StringIO()
        with patch.object(sys, 'argv', ['bench', '--binary', '/fake/peer', '--bytes', size]), patch.object(bench.subprocess, 'run', side_effect=peer) as run, patch.object(bench.platform, 'platform', return_value='controlled test environment'), redirect_stdout(output):
            bench.main()
        return json.loads(output.getvalue()), run.call_count

    def test_repeats_and_environment_are_recorded(self):
        report, count = self.run_tool()
        self.assertEqual(count, 60)
        self.assertEqual(len(report['rows']), 12)
        self.assertEqual({x['buffer'] for x in report['rows']}, {64,1024,16384,65536})
        self.assertTrue(all(x['repeats'] == 5 for x in report['rows']))
        self.assertTrue(all(x['throughput_bytes_s'] == 40960000 for x in report['rows']))
        self.assertIn('not measured', report['kernel_syscalls'])

    def test_bad_checksum_cannot_produce_performance_claim(self):
        with self.assertRaisesRegex(ValueError, 'refuse performance'):
            self.run_tool(dict(checksum=-1))

    def test_bad_byte_count_cannot_produce_performance_claim(self):
        with self.assertRaisesRegex(ValueError, 'refuse performance'):
            self.run_tool(dict(bytes=1))

    def test_process_failure_propagates(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_tool(error=subprocess.CalledProcessError(77, 'peer'))

    def test_zero_clock_resolution_does_not_divide_by_zero(self):
        report, _ = self.run_tool(dict(wall_ns=0))
        self.assertTrue(all(x['throughput_bytes_s'] is None for x in report['rows']))

    def test_invalid_resource_limit_rejected_before_start(self):
        with self.assertRaises(SystemExit):
            self.run_tool(size='0')


class LargeCopyToolTests(unittest.TestCase):
    def run_tool(self, rss=1000, stdout=b'', destination_size=1024**3, hashes=(b'a', b'a')):
        def peer(command, **kwargs):
            with Path(command[-1]).open('wb') as destination:
                destination.truncate(destination_size)
            Path(command[4]).write_text(str(rss))
            return subprocess.CompletedProcess(command, 0, stdout, b'')
        with patch.object(sys, 'argv', ['large', '--binary', '/fake/peer']), patch.object(large.subprocess, 'run', side_effect=peer), patch.object(large, 'digest', side_effect=hashes), redirect_stdout(io.StringIO()):
            large.main()

    def test_valid_measurement_accepted(self):
        self.run_tool()

    def test_rss_limit_enforced(self):
        with self.assertRaisesRegex(ValueError, 'exceeds'):
            self.run_tool(rss=65537)

    def test_corrupt_copy_rejected(self):
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            self.run_tool(hashes=(b'a', b'b'))

    def test_truncated_copy_rejected(self):
        with self.assertRaisesRegex(ValueError, 'byte count'):
            self.run_tool(destination_size=10)

    def test_success_stream_contract_checked(self):
        with self.assertRaisesRegex(ValueError, 'clean standard streams'):
            self.run_tool(stdout=b'incorrect')

    def test_streaming_digest_matches_independent_known_value(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'empty'
            path.write_bytes(b'')
            self.assertEqual(large.digest(path).hex(), 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')


class LocalityMeasurementTests(unittest.TestCase):
    def measure(self, incorrect=False, failure=False):
        def peer(command, **kwargs):
            if failure:
                raise subprocess.CalledProcessError(77, command)
            size, repeats = int(command[3]), int(command[4])
            row = dict(checksum=0 if incorrect else sum(i%256 for i in range(size))*repeats,
                       operations=size*repeats, wall_ns=1000, cpu_ns=500)
            return subprocess.CompletedProcess(command, 0, json.dumps(row).encode(), b'')
        output = io.StringIO()
        with patch.object(sys, 'argv', ['bench', '--binary', '/fake/peer']), patch.object(locality.subprocess, 'run', side_effect=peer) as run, patch.object(locality.platform, 'platform', return_value='controlled test environment'), redirect_stdout(output):
            locality.main()
        return json.loads(output.getvalue()), run.call_count

    def test_four_scales_and_five_repeats_record_variation(self):
        result, calls = self.measure()
        self.assertEqual(calls, 60)
        self.assertEqual({r['elements'] for r in result['rows']}, {1024,4096,16384,65536})
        self.assertTrue(all(r['repeats'] == 5 and r['wall_ns_median'] == 1000 for r in result['rows']))
        self.assertIn('not measured', result['hardware_counters'])

    def test_incorrect_result_prevents_performance_claim(self):
        with self.assertRaisesRegex(ValueError, 'refuse to report'):
            self.measure(incorrect=True)

    def test_process_failure_is_not_zero_latency(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.measure(failure=True)


if __name__ == '__main__':
    unittest.main()
