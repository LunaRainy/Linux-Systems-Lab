"""Safety/diagnostic plumbing tests; no faulty learner program runs in CI."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("fault_reproduce", ROOT / "debugging/reproduce.py")
fault = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fault)
spec = importlib.util.spec_from_file_location("performance_bench", ROOT / "labs/phase09-debugging/lab-45-performance-investigation/tests/bench.py")
bench = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bench)


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.case = dict(next(iter(fault.catalog().values())))

    def temporary_catalog(self, entries):
        temporary = tempfile.TemporaryDirectory(prefix="lsl-catalog-")
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        (root / "debugging").mkdir()
        (root / self.case["source"]).parent.mkdir(parents=True, exist_ok=True)
        (root / self.case["source"]).write_text("int main(void){return 0;}\n")
        (root / "debugging/cases.json").write_text(json.dumps(entries))
        return root

    def test_every_real_case_has_unique_existing_source_and_limits(self):
        entries = fault.catalog()
        self.assertGreaterEqual(len(entries), 25)
        self.assertEqual(len({case["source"] for case in entries.values()}), len(entries))
        self.assertTrue(all(case["max_processes"] <= 4 for case in entries.values()))

    def test_empty_and_incomplete_entries_rejected(self):
        for entries in ([], [{}], ["bad"]):
            with self.subTest(entries=entries), self.assertRaises(ValueError):
                fault.catalog(self.temporary_catalog(entries))

    def test_duplicate_invalid_id_and_escape_rejected(self):
        for updates in ({"id": "../escape"}, {"source": "../escape.c"}, {"tool": "shell"}):
            with self.subTest(updates=updates):
                entry = dict(self.case, **updates)
                root = self.temporary_catalog([entry])
                with self.assertRaises(ValueError):
                    fault.catalog(root)
        root = self.temporary_catalog([self.case, self.case])
        with self.assertRaises(ValueError):
            fault.catalog(root)

    def test_all_resource_limits_require_positive_integers(self):
        for key in ("timeout_seconds", "max_memory_mib", "max_threads", "max_processes", "max_output_kib"):
            root = self.temporary_catalog([dict(self.case, **{key: 0})])
            with self.subTest(key=key), self.assertRaises(ValueError):
                fault.catalog(root)


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.case = dict(next(iter(fault.catalog().values())))

    def test_limits_preserve_sanitizer_virtual_reservation(self):
        with patch.object(fault.resource, "setrlimit") as setter:
            fault.child_limits(True, self.case)
            self.assertNotIn(fault.resource.RLIMIT_AS, [args[0] for args, _ in setter.call_args_list])
            setter.reset_mock()
            fault.child_limits(False, self.case)
            self.assertIn(fault.resource.RLIMIT_AS, [args[0] for args, _ in setter.call_args_list])

    def test_owned_usage_ignores_missing_pids_and_tracks_descendants_once(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for pid, rss, child in ((10, 12, "20 20"), (20, 5, "999")):
                base = root / str(pid)
                (base / "task" / str(pid)).mkdir(parents=True)
                (base / "status").write_text(f"VmRSS:\t{rss} kB\n")
                (base / "task" / str(pid) / "children").write_text(child)
            self.assertEqual(fault.owned_usage(10, root), (17, 2, 2))
            (root / "20/status").write_text("Name: exited\n")
            self.assertEqual(fault.owned_usage(20, root), (0, 1, 1))

    def test_safe_owned_process_output_is_collected(self):
        result = fault.observe([sys.executable, "-c", "print('OBSERVATION: safe')"], self.case)
        self.assertEqual(result["returncode"], 0)
        self.assertEqual(result["termination"], "exit")
        self.assertIn(b"OBSERVATION: safe", result["stdout"])

    def test_timeout_and_output_limits_terminate_owned_process(self):
        result = fault.observe([sys.executable, "-c", "import time;time.sleep(3)"], dict(self.case, timeout_seconds=1))
        self.assertEqual(result["termination"], "timeout")
        result = fault.observe([sys.executable, "-c", "print('X'*100000)"], dict(self.case, max_output_kib=1))
        self.assertEqual(result["termination"], "output-limit")

    def test_setsid_orphan_is_adopted_identity_checked_and_reaped(self):
        code = """import os,time
child=os.fork()
if child==0:
    os.setsid()
    print(os.getpid(),flush=True)
    time.sleep(20)
    os._exit(0)
os._exit(0)
"""
        result = fault.observe([sys.executable, "-c", code], dict(self.case, timeout_seconds=1))
        self.assertEqual(result["termination"], "timeout")
        child = int(result["stdout"].strip())
        self.assertFalse((Path("/proc") / str(child)).exists(), "owned setsid descendant survived")
        self.assertFalse(fault.direct_children(), "owned/adopted children were not reaped")

    def test_reused_pid_is_never_signaled(self):
        with patch.object(fault, "process_identity", return_value=99), patch.object(fault.os, "kill") as kill:
            fault.signal_owned(123, 98)
            fault.signal_owned(123, None)
            kill.assert_not_called()
        self.assertIsNone(fault.process_identity(2147483647))
        with patch.object(fault, "process_identity", return_value=1), patch.object(fault.os, "kill", side_effect=ProcessLookupError):
            fault.signal_owned(123, 1)

    def test_proc_exit_races_are_treated_as_disappearing_owned_processes(self):
        with patch.object(Path, "read_text", side_effect=ProcessLookupError):
            self.assertIsNone(fault.process_identity(123))
            self.assertEqual(fault.owned_usage(123), (0,0,0))

    def test_launch_failure_restores_orchestrator_state(self):
        with self.assertRaises(FileNotFoundError):
            fault.observe(["/nonexistent/lsl-fault-executable"], self.case)
        self.assertFalse(fault.direct_children())

    def test_subreaper_setup_error_is_not_ignored(self):
        with patch.object(fault.ctypes, "CDLL", return_value=SimpleNamespace(prctl=lambda *args: -1)):
            with self.assertRaises(OSError):
                fault.set_subreaper(True)

    def test_preexisting_children_are_not_claimed(self):
        with patch.object(fault, "direct_children", return_value={999}):
            with self.assertRaisesRegex(ValueError, "pre-existing"):
                fault.observe(["unused"], self.case)

    def test_resident_resource_limit_is_not_diagnostic_success(self):
        result = fault.observe([sys.executable, "-c", "import time;time.sleep(3)"], dict(self.case, max_memory_mib=1), True)
        self.assertEqual(result["termination"], "resource-limit")
        self.assertFalse(fault.diagnostic(self.case, "plain", result))

    def test_each_tool_requires_actual_evidence(self):
        base = dict(stdout=b"", stderr=b"", returncode=0, termination="exit")
        cases = (("asan", b"ERROR: AddressSanitizer: heap-buffer-overflow"),
                 ("ubsan", b"runtime error: signed overflow"),
                 ("tsan", b"WARNING: ThreadSanitizer: data race"),
                 ("gdb", b"Program received signal SIGSEGV"))
        for tool, evidence in cases:
            with self.subTest(tool=tool):
                self.assertTrue(fault.diagnostic(self.case, tool, dict(base, stderr=evidence)))
                self.assertFalse(fault.diagnostic(self.case, tool, base))
        self.assertFalse(fault.diagnostic(self.case, "gdb", dict(base, stderr=b"Program received signal\nA fatal error internal to GDB")))
        self.assertFalse(fault.diagnostic(self.case, "tsan", dict(base, stderr=b"FATAL: ThreadSanitizer: unexpected memory mapping")))
        self.assertFalse(fault.diagnostic(self.case, "plain", dict(base, termination="output-limit")))

    def test_special_faults_and_expected_timeouts(self):
        base = dict(stdout=b"", stderr=b"", returncode=0, termination="exit")
        self.assertTrue(fault.diagnostic(dict(self.case, expected="timeout"), "plain", dict(base, termination="timeout")))
        self.assertFalse(fault.diagnostic(dict(self.case, expected="timeout"), "plain", base))
        self.assertTrue(fault.diagnostic(dict(self.case, id="f42-leak"), "valgrind", dict(base, stderr=b"definitely lost: 64 bytes")))
        self.assertFalse(fault.diagnostic(dict(self.case, id="f42-leak"), "valgrind", dict(base, stderr=b"definitely lost: 0 bytes")))
        self.assertTrue(fault.diagnostic(dict(self.case, id="f43-fd-leak"), "valgrind", dict(base, stderr=b"FILE DESCRIPTORS: 4 open\nOpen file descriptor 3")))
        self.assertTrue(fault.diagnostic(self.case, "plain", dict(base, stdout=b"OBSERVATION: result")))


class CommandTests(unittest.TestCase):
    def test_listing_and_bad_selection(self):
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(fault.main(["--list"]), 0)
        self.assertIn("f42-heap", output.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fault.main(["unknown"]), 1)

    def test_missing_tool_and_compile_failure_are_errors(self):
        with patch.object(fault.shutil, "which", return_value=None), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fault.main(["f41-null"]), 1)
        with patch.object(fault, "observe", return_value=dict(returncode=1, termination="exit", stdout=b"", stderr=b"compiler failed")), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fault.main(["f45-cpu"]), 1)

    def test_tool_commands_and_evidence_classification(self):
        evidence = b"OBSERVATION: test\nERROR: AddressSanitizer:\nruntime error:\nWARNING: ThreadSanitizer: data race\nProgram received signal"
        response = dict(stdout=evidence, stderr=b"", returncode=0, termination="exit", peak_rss_kib=0)
        for tool in fault.TOOLS:
            with self.subTest(tool=tool), patch.object(fault.shutil, "which", return_value="/tool"), patch.object(fault.subprocess, "run", return_value=SimpleNamespace(returncode=0)), patch.object(fault, "observe", return_value=response) as observe, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(fault.main(["f45-cpu", "--tool", tool]), 0)
                self.assertTrue(observe.called)
        response = dict(response, stdout=b"no evidence")
        with patch.object(fault.subprocess, "run", return_value=SimpleNamespace(returncode=0)), patch.object(fault, "observe", return_value=response), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fault.main(["f45-cpu"]), 1)

    def test_existing_binary_is_reused_only_without_sanitizer(self):
        response = dict(stdout=b"OBSERVATION: test", stderr=b"", returncode=0, termination="exit", peak_rss_kib=0)
        with tempfile.NamedTemporaryFile() as binary, patch.object(fault, "observe", return_value=response) as observe, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(fault.main(["f45-cpu", "--binary", binary.name]), 0)
            self.assertEqual(observe.call_count, 1)
            self.assertEqual(fault.main(["f45-cpu", "--tool", "asan", "--binary", binary.name]), 1)


class PerformanceRecordTests(unittest.TestCase):
    def valid(self):
        return dict(kind="cpu", variant="baseline", size=3, repeats=5, checksum=3,
                    samples_ns=[1,2,3,4,5], median_ns=3, min_ns=1, max_ns=5)

    def test_independent_workload_and_sample_summary(self):
        bench.validate(self.valid(), "cpu", "baseline", 3)

    def test_invalid_identity_checksum_samples_and_summary(self):
        for updates in ({"size": 4}, {"checksum": 4}, {"samples_ns": [1]},
                        {"samples_ns": [1,2,-1,4,5]}, {"median_ns": 99}):
            with self.subTest(updates=updates), self.assertRaises(ValueError):
                bench.validate(dict(self.valid(), **updates), "cpu", "baseline", 3)

    def test_benchmark_driver_preserves_all_raw_workload_rows(self):
        def completed(command, **kwargs):
            kind, variant, size, repeats = command[1:]
            size, repeats = int(size), int(repeats)
            record = dict(kind=kind, variant=variant, size=size, repeats=repeats,
                          checksum=sum(index % 251 for index in range(size)), samples_ns=[1,2,3,4,5],
                          median_ns=3, min_ns=1, max_ns=5)
            return SimpleNamespace(stdout=json.dumps(record).encode())
        with patch.object(sys, "argv", ["bench", "--binary", "/unused/test-fixture"]), patch.object(bench.platform, "platform", return_value="unit-test-environment"), patch.object(bench.subprocess, "run", side_effect=completed), contextlib.redirect_stdout(io.StringIO()) as output:
            bench.main()
        record = json.loads(output.getvalue())
        self.assertEqual(len(record["rows"]), 48)
        self.assertTrue(all(len(row["samples_ns"]) == 5 for row in record["rows"]))

    def test_benchmark_driver_rejects_incorrect_work_before_reporting(self):
        with patch.object(sys, "argv", ["bench", "--binary", "/unused/test-fixture"]), patch.object(bench.subprocess, "run", return_value=SimpleNamespace(stdout=json.dumps(self.valid()).encode())), self.assertRaises(ValueError):
            bench.main()


if __name__ == "__main__":
    unittest.main()
