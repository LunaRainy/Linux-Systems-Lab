import contextlib
import importlib.util
import io
import json
import os
import runpy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests"))
import lab
import check_example
import support


class MetadataTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "labs/phase01-toolchain/lab-01-test"
        self.path.mkdir(parents=True)
        self.meta = dict(schema_version=1, id="01", phase="01", title="测试", slug="test", prerequisites=[], example="examples/lab01.c", example_expected="ok", tests=[f"test_case{i}" for i in range(6)], capabilities=[])
        for relative in lab.REQUIRED:
            target = self.path / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("# fixture\n", encoding="utf-8")
        (self.path / "include").mkdir()
        (self.path / "fixtures").mkdir()
        (self.root / "examples").mkdir()
        (self.root / "examples/lab01.c").write_text("int main(void) { return 0; }\n")
        (self.path / "tests/acceptance.py").write_text("\n".join(f"def {name}():\n    assert True\n" for name in self.meta["tests"]))
        self.write_meta()

    def write_meta(self):
        (self.path / "lab.json").write_text(json.dumps(self.meta), encoding="utf-8")

    def test_valid_available_audit(self):
        self.assertEqual(list(lab.audit(self.root)), ["01"])

    def test_complete_rejects_missing_labs(self):
        with self.assertRaisesRegex(ValueError, "实际1"):
            lab.audit(self.root, complete=True)

    def test_phase_requires_five_labs(self):
        with self.assertRaisesRegex(ValueError, "5个实验"):
            lab.audit(self.root, phase="01")

    def test_empty_catalog_rejected(self):
        with self.assertRaisesRegex(ValueError, "没有实验"):
            lab.audit(self.root / "empty")

    def test_duplicate_id_rejected(self):
        duplicate = self.root / "labs/phase01-toolchain/lab-01-duplicate"
        duplicate.mkdir()
        (duplicate / "lab.json").write_text(json.dumps(self.meta))
        with self.assertRaisesRegex(ValueError, "重复"):
            lab.catalog(self.root)

    def test_missing_field_reported(self):
        del self.meta["title"]
        self.write_meta()
        with self.assertRaisesRegex(ValueError, "缺少字段 title"):
            lab.audit(self.root)

    def test_schema_and_phase_rejected(self):
        self.meta.update(schema_version=2, phase="02")
        self.write_meta()
        with self.assertRaisesRegex(ValueError, "schema_version"):
            lab.audit(self.root)

    def test_missing_required_assets(self):
        (self.path / "TASK.md").unlink()
        (self.path / "include").rmdir()
        with self.assertRaisesRegex(ValueError, "TASK.md"):
            lab.audit(self.root)

    def test_future_dependency_rejected(self):
        self.meta["prerequisites"] = ["02"]
        self.write_meta()
        with self.assertRaisesRegex(ValueError, "前置关系"):
            lab.audit(self.root)

    def test_missing_example_rejected(self):
        self.meta["example"] = "elsewhere.c"
        self.write_meta()
        with self.assertRaisesRegex(ValueError, "示例不存在"):
            lab.audit(self.root)

    def test_tests_must_match_manifest(self):
        self.meta["tests"].append("test_not_defined")
        self.write_meta()
        with self.assertRaisesRegex(ValueError, "测试名"):
            lab.audit(self.root)

    def test_insufficient_test_methods_rejected(self):
        (self.path / "tests/acceptance.py").write_text("def test_one(): pass")
        with self.assertRaisesRegex(ValueError, "少于6"):
            lab.audit(self.root)

    def test_phase_filter_ignores_other_phase(self):
        with self.assertRaisesRegex(ValueError, "Phase 02"):
            lab.audit(self.root, phase="02")


class CommandTests(unittest.TestCase):
    def setUp(self):
        self.output = contextlib.ExitStack()
        self.output.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.output.enter_context(contextlib.redirect_stderr(io.StringIO()))
        self.addCleanup(self.output.close)
        self.meta = dict(path=ROOT, title="fixture", prerequisites=[], phase="01", capabilities=["asan", "tsan", "valgrind", "debug", "bench"], valgrind_probe=dict(args=[],stdin=''))
        self.output.enter_context(patch.object(lab, "catalog", return_value={"01": self.meta}))
        self.run = self.output.enter_context(patch.object(lab, "run"))
        self.build = self.output.enter_context(patch.object(lab, "build"))

    def test_identifier_bounds(self):
        self.assertEqual(lab.identifier("7"), "07")
        for invalid in ("", "0", "51", "abc", "-1", "1.0"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                lab.identifier(invalid)

    def test_list(self):
        self.assertEqual(lab.main(["list"]), 0)

    def test_info(self):
        self.assertEqual(lab.main(["info", "--lab", "01"]), 0)
        self.meta["prerequisites"] = ["00"]
        self.assertEqual(lab.main(["info", "--lab", "01"]), 0)

    def test_missing_lab_argument(self):
        self.assertEqual(lab.main(["build"]), 1)

    def test_missing_lab_content(self):
        self.assertEqual(lab.main(["build", "--lab", "02"]), 1)

    def test_build(self):
        self.assertEqual(lab.main(["build", "--lab", "1"]), 0)
        self.build.assert_called_once_with("debug", "lab01")

    def test_run(self):
        self.assertEqual(lab.main(["run", "--lab", "1"]), 0)
        self.assertEqual(self.run.call_args.args[0][0].name, "lab01")

    def test_test_routes_to_acceptance(self):
        self.assertEqual(lab.main(["test", "--lab", "01"]), 0)
        self.assertIn("LSL_BINARY", self.run.call_args.kwargs["env"])

    def test_sanitizers_separate(self):
        for preset in ("asan", "tsan"):
            self.assertEqual(lab.main([preset, "--lab", "01"]), 0)
            self.assertEqual(self.build.call_args.args[0], preset)

    def test_unsupported_capability_fails(self):
        self.meta["capabilities"] = []
        self.assertEqual(lab.main(["tsan", "--lab", "01"]), 1)
        self.build.assert_not_called()

    def test_debug_dispatch(self):
        self.assertEqual(lab.main(["debug", "--lab", "01"]), 0)
        self.assertEqual(self.run.call_args.args[0][0], "gdb")

    def test_debug_selects_isolated_fault_target(self):
        self.meta['debug_cases']=[dict(id='fault-one',target='fault_one'),dict(id='fault-two',target='fault_two')]
        self.assertEqual(lab.main(['debug','--lab','01']),0)
        self.build.assert_called_with('debug','fault_one')
        self.assertEqual(lab.main(['debug','--lab','01','--case','fault-two']),0)
        self.build.assert_called_with('debug','fault_two')
        self.assertEqual(self.run.call_args.args[0][-1],'fault-two')
        self.assertEqual(self.run.call_args.args[0][-2].name,'reproduce.py')

    def test_debug_unknown_case_rejected(self):
        self.meta['debug_cases']=[dict(id='fault-one',target='fault_one')]
        self.assertEqual(lab.main(['debug','--lab','01','--case','bad']),1)
        self.build.assert_not_called()

    def test_valgrind_separate_build(self):
        self.assertEqual(lab.main(["valgrind", "--lab", "01", "--preset", "asan"]), 1)
        self.assertEqual(lab.main(["valgrind", "--lab", "01"]), 0)
        self.assertEqual(self.run.call_args.args[0][0], "valgrind")

    def test_valgrind_missing_driver_is_explicit_error(self):
        del self.meta['valgrind_probe']
        self.assertEqual(lab.main(['valgrind', '--lab', '01']), 1)
        self.run.assert_not_called()

    def test_valgrind_invalid_driver_types_rejected(self):
        for probe in ({},dict(args=[3]),dict(args=[],stdin=3)):
            self.meta['valgrind_probe'] = probe
            self.assertEqual(lab.main(['valgrind','--lab','01']),1)
        self.run.assert_not_called()

    def test_valgrind_input_and_temporary_outputs(self):
        self.meta['valgrind_probe'] = dict(args=['--source','{tmp}/input','{tmp}/output'],stdin='dump\n')
        self.assertEqual(lab.main(['valgrind','--lab','01']),0)
        self.assertEqual(self.run.call_args.kwargs['input'],b'dump\n')
        self.assertFalse(self.run.call_args.kwargs['cwd'].exists(),'probe directory must be cleaned')

    def test_benchmark_missing_is_error(self):
        self.assertEqual(lab.main(["bench", "--lab", "01"]), 1)

    def test_benchmark_dispatch(self):
        with patch.object(Path, "is_file", return_value=True):
            self.assertEqual(lab.main(["bench", "--lab", "01"]), 0)
        self.build.assert_called_with("release", "lab01")

    def test_verify_requires_valid_phase(self):
        for value in ([], ["--phase", "11"], ["--phase", "x"]):
            self.assertEqual(lab.main(["verify"] + value), 1)

    def test_verify_dispatch(self):
        with patch.object(lab, "audit") as audit:
            self.assertEqual(lab.main(["verify", "--phase", "1"]), 0)
            audit.assert_called_once_with(phase="01")
        self.assertIn("--no-tests=error", self.run.call_args.args[0])

    def test_infrastructure_and_acceptance_labels(self):
        for name in ("infrastructure", "acceptance"):
            self.assertEqual(lab.main([name]), 0)
            expected='^infrastructure$' if name=='infrastructure' else '^(acceptance|capstone-acceptance)$'
            self.assertIn(expected, self.run.call_args.args[0])

    def test_capstone_dispatch(self):
        self.assertEqual(lab.main(["capstone"]), 0)
        self.assertEqual(lab.main(["test-capstone"]), 0)
        self.assertIn("capstone-acceptance", self.run.call_args.args[0])

    def test_audit_dispatch_and_error(self):
        with patch.object(lab, "audit") as audit:
            self.assertEqual(lab.main(["audit", "--complete", "--phase", "1"]), 0)
            audit.assert_called_once_with(complete=True, phase="01")
        with patch.object(lab, "audit", side_effect=ValueError("broken")):
            self.assertEqual(lab.main(["audit"]), 1)

    def test_doctor_dispatch(self):
        with patch.object(lab, "doctor") as doctor:
            self.assertEqual(lab.main(["doctor"]), 0)
            doctor.assert_called_once()

    def test_doctor_linux_valid(self):
        with patch.object(lab.shutil, "which", return_value="/bin/tool"), patch.object(lab.platform, "system", return_value="Linux"):
            lab.doctor()

    def test_doctor_missing_tools(self):
        with patch.object(lab.shutil, "which", return_value=None), patch.object(lab.platform, "system", return_value="Windows"), self.assertRaises(ValueError):
            lab.doctor()

    def test_subprocess_failure_is_nonzero(self):
        self.build.side_effect = subprocess.CalledProcessError(77, "fixture")
        self.assertEqual(lab.main(["run", "--lab", "01"]), 1)


class ExecutionTests(unittest.TestCase):
    def test_normal_and_sanitized_resource_policies(self):
        with patch.object(support.os, 'setsid'), patch.object(support.resource, 'setrlimit') as set_limit:
            support.limits()
            limits = dict(call.args for call in set_limit.call_args_list)
            self.assertLessEqual(limits[support.resource.RLIMIT_AS][0], 512*1024*1024)
            self.assertLessEqual(limits[support.resource.RLIMIT_CPU][1], 16)
            set_limit.reset_mock()
            support.limits(sanitized=True)
            self.assertNotIn(support.resource.RLIMIT_AS, dict(call.args for call in set_limit.call_args_list))

    def test_cmake_command(self):
        with patch.object(lab, "run") as run:
            lab.build("debug")
            self.assertEqual(run.call_count, 2)
            self.assertNotIn("--target", run.call_args.args[0])
            lab.build("release", "lab07")
            self.assertIn("lab07", run.call_args.args[0])

    def test_run_sets_timeout_and_checks_return(self):
        with patch.object(subprocess, "run") as execute:
            lab.run(["echo", "ok"])
            self.assertTrue(execute.call_args.kwargs["check"])
            self.assertEqual(execute.call_args.kwargs["timeout"], 900)

    def test_example_success_and_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            metadata = Path(directory) / "lab.json"
            metadata.write_text(json.dumps(dict(id="01", example_expected="OK")))
            with patch.object(sys, "argv", ["check", "--metadata", str(metadata), "--binary", "/bin/echo"]), patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "OK", "")):
                self.assertEqual(check_example.main(), 0)
            with patch.object(sys, "argv", ["check", "--metadata", str(metadata), "--binary", "/bin/false"]), patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "error")):
                self.assertEqual(check_example.main(), 1)

    def test_example_cli_entry_returns_success(self):
        with tempfile.TemporaryDirectory() as directory:
            metadata = Path(directory)/'lab.json'
            metadata.write_text(json.dumps(dict(id='01', example_expected='entry')))
            with patch.object(sys, 'argv', ['check', '--metadata', str(metadata), '--binary', '/fake/peer']), patch.object(subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, 'entry', '')):
                with self.assertRaises(SystemExit) as result:
                    runpy.run_path(str(ROOT/'tools/check_example.py'), run_name='__main__')
                self.assertEqual(result.exception.code, 0)

    @unittest.skipUnless(sys.platform == "linux", "Linux resource/process group integration")
    def test_bounded_success_and_timeout(self):
        result = support.run_bounded([sys.executable, "-c", "print('bounded')"])
        self.assertEqual(result.stdout, b"bounded\n")
        with self.assertRaises(subprocess.TimeoutExpired):
            support.run_bounded([sys.executable, "-c", "import signal; signal.pause()"], timeout=0.1)


if __name__ == "__main__":
    unittest.main()
