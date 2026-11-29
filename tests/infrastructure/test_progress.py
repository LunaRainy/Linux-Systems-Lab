"""Progress state and provenance tests, isolated from a learner's personal files."""

import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("lsl_progress", ROOT / "tools" / "progress.py")
progress = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(progress)


class ProgressTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="lsl-progress-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.lab = self.make_lab("01", [])
        self.make_lab("02", ["01"])
        self.binary = self.root / "binary"
        self.binary.write_bytes(b"compiled student program\x00")
        self.report = self.root / "personal-report.md"
        self.report.write_text("# 我的实验报告\n我记录了实际复现和验证证据。\n", encoding="utf-8")
        self.outcome = {"passed": True, "returncode": 0, "test_count": 6,
                        "timed_out": False, "duration_seconds": 0.01, "output": "verified\n"}
        self.executor = mock.Mock(side_effect=lambda *args: self.outcome.copy())
        self.store = progress.ProgressStore(self.root, self.executor)

    def make_lab(self, number, prerequisites, phase="01"):
        lab = self.root / "labs" / f"phase{phase}-tools" / f"lab-{number}-fixture"
        for name in ("src", "include", "tests", "fixtures"):
            (lab / name).mkdir(parents=True)
        metadata = {"id": number, "phase": phase, "title": f"实验 {number}",
                    "prerequisites": prerequisites}
        (lab / "lab.json").write_text(json.dumps(metadata), encoding="utf-8")
        (lab / "CMakeLists.txt").write_text("# Build contract\n", encoding="utf-8")
        (lab / "src" / "main.c").write_text("int main(void) {return 77;}\n", encoding="utf-8")
        (lab / "tests" / "acceptance.py").write_text("# Test fixture\n", encoding="utf-8")
        return lab

    def passed(self):
        return self.store.check("01", self.binary)

    def ready(self):
        self.passed()
        self.store.confirm("01", "knowledge", True)
        self.store.confirm("01", "debug", True)
        self.store.report("01", self.report, True)

    def test_normalizes_lab_identifiers(self):
        self.assertEqual(progress.lab_id(7), "07")
        self.assertEqual(progress.lab_id("07"), "07")

    def test_rejects_invalid_identifiers(self):
        for value in ("", "00", "51", "001", "-1", "../01", True, "1.0"):
            with self.subTest(value=value), self.assertRaises(progress.ProgressError):
                progress.lab_id(value)

    def test_read_only_startup_creates_no_fake_progress(self):
        self.assertEqual(self.store.status("01")["status"], "NOT_STARTED")
        self.assertFalse((self.root / "progress").exists())
        self.assertEqual(self.store.summary()["completed"], 0)

    def test_unknown_lab_is_explicit_error(self):
        with self.assertRaisesRegex(progress.ProgressError, "尚不存在"):
            self.store.start("50")

    def test_start_persists_timestamp_and_state(self):
        self.assertEqual(self.store.start("01")["status"], "IN_PROGRESS")
        loaded = progress.ProgressStore(self.root)
        self.assertTrue(loaded.status("01")["started_at"].endswith("+00:00"))

    def test_start_keeps_existing_start_time(self):
        first = self.store.start("01")["started_at"]
        self.assertEqual(self.store.start("01")["started_at"], first)

    def test_success_records_real_executor_evidence(self):
        result = self.passed()
        self.executor.assert_called_once_with(self.lab, self.binary, 120)
        self.assertEqual(result["binary_sha256"], progress.sha256_file(self.binary))
        self.assertEqual(self.store.status("01")["status"], "TEST_PASSED")

    def test_failure_cannot_be_completed(self):
        self.outcome["passed"] = False
        self.passed()
        self.assertEqual(self.store.status("01")["status"], "TEST_FAILED")
        with self.assertRaisesRegex(progress.ProgressError, "尚未通过"):
            self.store.complete("01")

    def test_missing_binary_is_not_test_success(self):
        with self.assertRaisesRegex(progress.ProgressError, "先构建"):
            self.store.check("01", self.root / "missing")
        self.executor.assert_not_called()

    def test_timeout_range_is_bounded(self):
        for timeout in (0, 3601, -1, float("nan")):
            with self.subTest(timeout=timeout), self.assertRaises(progress.ProgressError):
                self.store.check("01", self.binary, timeout)

    def test_missing_acceptance_is_not_success(self):
        (self.lab / "tests" / "acceptance.py").unlink()
        with self.assertRaisesRegex(progress.ProgressError, "缺少"):
            self.passed()

    def test_invalid_executor_result_rejected(self):
        self.executor.side_effect = lambda *args: {"passed": "yes"}
        with self.assertRaisesRegex(progress.ProgressError, "无效证据"):
            self.passed()

    def test_source_change_during_check_does_not_record(self):
        def changing_executor(*unused):
            (self.lab / "src" / "main.c").write_text("changed during execution")
            return self.outcome
        self.executor.side_effect = changing_executor
        with self.assertRaisesRegex(progress.ProgressError, "发生变化"):
            self.passed()
        self.assertFalse(self.store.path.exists())

    def test_binary_change_during_check_does_not_record(self):
        def changing_executor(*unused):
            self.binary.write_bytes(b"recompiled during test")
            return self.outcome
        self.executor.side_effect = changing_executor
        with self.assertRaisesRegex(progress.ProgressError, "发生变化"):
            self.passed()

    def test_student_source_change_marks_old_test_stale(self):
        self.ready()
        self.store.complete("01")
        (self.lab / "src" / "main.c").write_text("int main(void){return 0;}")
        status = self.store.status("01")
        self.assertEqual(status["status"], "IN_PROGRESS")
        self.assertTrue(status["test_stale"])
        self.assertEqual(self.store.summary()["completed"], 0)

    def test_shared_header_change_invalidates_test(self):
        include = self.root / "include"
        include.mkdir()
        header = include / "public.h"
        header.write_text("old")
        self.passed()
        header.write_text("new")
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_phase_shared_acceptance_helper_change_marks_result_stale(self):
        helper=self.lab.parent/"tests"/"helper.py"
        helper.parent.mkdir()
        helper.write_text("expected = 1\n")
        self.passed()
        saved=self.store.path.read_bytes()
        helper.write_text("expected = 2\n")
        self.assertTrue(self.store.status("01")["test_stale"])
        self.assertEqual(self.store.path.read_bytes(),saved)

    def test_root_test_support_change_marks_result_stale(self):
        helper=self.root/"tests"/"support.py"
        helper.parent.mkdir()
        helper.write_text("OUTPUT_LIMIT = 1024\n")
        self.passed()
        helper.write_text("OUTPUT_LIMIT = 2048\n")
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_root_detection_tool_change_marks_result_stale(self):
        helper=self.root/"tools"/"check_contract.py"
        helper.parent.mkdir()
        helper.write_text("required_cases = 6\n")
        self.passed()
        helper.write_text("required_cases = 7\n")
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_phase10_capstone_shared_source_change_marks_result_stale(self):
        self.make_lab("46",[],phase="10")
        helper=self.root/"capstone"/"src"/"config.c"
        helper.parent.mkdir(parents=True)
        helper.write_text("int limit = 128;\n")
        store=progress.ProgressStore(self.root,self.executor)
        store.check("46",self.binary)
        helper.write_text("int limit = 256;\n")
        self.assertTrue(store.status("46")["test_stale"])

    def test_phase10_capstone_shared_config_change_marks_result_stale(self):
        self.make_lab("46",[],phase="10")
        config=self.root/"capstone"/"config.ini"
        config.parent.mkdir()
        config.write_text("[server]\nworkers=4\n")
        store=progress.ProgressStore(self.root,self.executor)
        store.check("46",self.binary)
        config.write_text("[server]\nworkers=8\n")
        self.assertTrue(store.status("46")["test_stale"])

    def test_capstone_changes_do_not_invalidate_unrelated_phase01(self):
        helper=self.root/"capstone"/"src"/"config.c"
        helper.parent.mkdir(parents=True)
        helper.write_text("int limit = 128;\n")
        self.passed()
        helper.write_text("int limit = 256;\n")
        self.assertFalse(self.store.status("01")["test_stale"])

    def test_test_change_invalidates_test(self):
        self.passed()
        (self.lab / "tests" / "acceptance.py").write_text("new tests")
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_cmake_change_invalidates_test(self):
        self.passed()
        (self.lab / "CMakeLists.txt").write_text("new build inputs")
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_binary_replaced_invalidates_test(self):
        self.passed()
        self.binary.write_bytes(b"different executable")
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_binary_deleted_invalidates_test(self):
        self.passed()
        self.binary.unlink()
        self.assertTrue(self.store.status("01")["test_stale"])

    def test_report_edit_does_not_invalidate_core_test(self):
        self.passed()
        (self.lab / "report.md").write_text("My report changes", encoding="utf-8")
        self.assertFalse(self.store.status("01")["test_stale"])

    def test_python_cache_does_not_invalidate_core_test(self):
        self.passed()
        cache = self.lab / "tests" / "__pycache__"
        cache.mkdir()
        (cache / "acceptance.pyc").write_bytes(b"cache")
        self.assertFalse(self.store.status("01")["test_stale"])

    def test_confirmation_requires_explicit_learner_action(self):
        self.passed()
        with self.assertRaisesRegex(progress.ProgressError, "显式"):
            self.store.confirm("01", "knowledge", False)
        self.assertFalse(self.store.status("01")["knowledge_confirmed"])

    def test_confirmation_requires_passed_core_tests(self):
        with self.assertRaisesRegex(progress.ProgressError, "尚未通过"):
            self.store.confirm("01", "debug", True)

    def test_confirmation_rejects_unknown_kind(self):
        with self.assertRaisesRegex(progress.ProgressError, "类型"):
            self.store.confirm("01", "inferred", True)

    def test_knowledge_confirmation_moves_to_review_pending(self):
        self.passed()
        status = self.store.confirm("01", "knowledge", True)
        self.assertEqual(status["status"], "REVIEW_PENDING")
        self.assertTrue(status["knowledge_confirmed"])
        self.assertFalse(status["debug_confirmed"])

    def test_completion_requires_both_human_checks(self):
        self.passed()
        self.store.confirm("01", "knowledge", True)
        with self.assertRaisesRegex(progress.ProgressError, "调试任务"):
            self.store.complete("01")

    def test_completion_requires_report(self):
        self.passed()
        self.store.confirm("01", "knowledge", True)
        self.store.confirm("01", "debug", True)
        with self.assertRaisesRegex(progress.ProgressError, "报告"):
            self.store.complete("01")

    def test_report_requires_learner_confirmation(self):
        with self.assertRaisesRegex(progress.ProgressError, "本人完成"):
            self.store.report("01", self.report, False)

    def test_missing_report_is_clear_error(self):
        with self.assertRaisesRegex(progress.ProgressError, "无法读取报告"):
            self.store.report("01", self.root / "missing.md", True)

    def test_empty_report_cannot_be_confirmed(self):
        self.report.write_text("  \n")
        with self.assertRaisesRegex(progress.ProgressError, "不能为空"):
            self.store.report("01", self.report, True)

    def test_report_cannot_bypass_test_failure(self):
        with self.assertRaisesRegex(progress.ProgressError, "尚未通过"):
            self.store.report("01", self.report, True)

    def test_completion_records_time_and_next_recommendation(self):
        self.ready()
        status = self.store.complete("01")
        self.assertEqual(status["status"], "COMPLETED")
        self.assertTrue(status["completed_at"].endswith("+00:00"))
        summary = self.store.summary()
        self.assertEqual((summary["completed"], summary["total"], summary["percent"]), (1, 2, 50))
        self.assertEqual(summary["recommended_next"], "02")

    def test_changed_confirmed_report_revokes_completion(self):
        self.ready()
        self.store.complete("01")
        self.report.write_text("revised findings")
        self.assertEqual(self.store.status("01")["status"], "REVIEW_PENDING")
        with self.assertRaisesRegex(progress.ProgressError, "报告"):
            self.store.complete("01")

    def test_recheck_resets_old_human_confirmations(self):
        self.ready()
        self.store.complete("01")
        self.passed()
        status = self.store.status("01")
        self.assertEqual(status["status"], "TEST_PASSED")
        self.assertFalse(status["knowledge_confirmed"])

    def test_note_is_saved_as_personal_text(self):
        self.store.note("01", "现象：输出被缓冲。\n下一步用 strace 验证。")
        loaded = progress.ProgressStore(self.root)
        self.assertIn("strace", loaded.data["labs"]["01"]["notes"][0]["text"])
        self.assertEqual(loaded.status("01")["status"], "IN_PROGRESS")

    def test_empty_note_is_rejected(self):
        with self.assertRaisesRegex(progress.ProgressError, "不能为空"):
            self.store.note("01", "\n ")

    def test_export_json_contains_actual_evidence(self):
        self.passed()
        exported = json.loads(self.store.export())
        self.assertEqual(exported["completed"], 0)
        self.assertEqual(exported["evidence"]["01"]["test"]["test_count"], 6)

    def test_export_markdown_contains_status_and_notes(self):
        self.store.note("01", "本人的观察")
        exported = self.store.export("markdown")
        self.assertIn("IN_PROGRESS", exported)
        self.assertIn("本人的观察", exported)
        self.assertIn("0 / 2", exported)

    def test_export_rejects_unsupported_format(self):
        with self.assertRaisesRegex(progress.ProgressError, "导出格式"):
            self.store.export("html")

    def test_corrupt_json_is_preserved(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text("{invalid", encoding="utf-8")
        with self.assertRaisesRegex(progress.ProgressError, "未覆盖"):
            progress.ProgressStore(self.root)
        self.assertEqual(self.store.path.read_text(), "{invalid")

    def test_bad_schema_is_not_silently_reset(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 99, "labs": {}}')
        with self.assertRaisesRegex(progress.ProgressError, "schema"):
            progress.ProgressStore(self.root)

    def test_nonobject_progress_is_rejected(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text("[]")
        with self.assertRaises(progress.ProgressError):
            progress.ProgressStore(self.root)

    def test_bad_labs_collection_is_rejected(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 1, "labs": []}')
        with self.assertRaisesRegex(progress.ProgressError, "labs"):
            progress.ProgressStore(self.root)

    def test_invalid_test_evidence_rejected_on_reload(self):
        self.store.start("01")
        data = self.store.data
        data["labs"]["01"]["test"] = {"passed": "forged"}
        self.store.path.write_text(json.dumps(data))
        with self.assertRaisesRegex(progress.ProgressError, "测试证据"):
            progress.ProgressStore(self.root)

    def test_invalid_record_id_rejected_on_reload(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 1, "labs": {"1": {}}}')
        with self.assertRaisesRegex(progress.ProgressError, "条目"):
            progress.ProgressStore(self.root)

    def test_invalid_notes_rejected_on_reload(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 1, "labs": {"01": {"notes": 5}}}')
        with self.assertRaisesRegex(progress.ProgressError, "笔记"):
            progress.ProgressStore(self.root)

    def test_invalid_note_entry_rejected_on_reload(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 1, "labs": {"01": {"notes": [5]}}}')
        with self.assertRaisesRegex(progress.ProgressError, "笔记条目"):
            progress.ProgressStore(self.root)

    def test_invalid_timestamp_rejected_on_reload(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 1, "labs": {"01": {"started_at": false}}}')
        with self.assertRaisesRegex(progress.ProgressError, "时间格式"):
            progress.ProgressStore(self.root)

    def test_invalid_report_evidence_rejected_on_reload(self):
        self.store.path.parent.mkdir()
        self.store.path.write_text('{"schema": 1, "labs": {"01": {"report": {"confirmed": true}}}}')
        with self.assertRaisesRegex(progress.ProgressError, "报告证据"):
            progress.ProgressStore(self.root)

    def test_concurrent_writer_lock_is_not_overwritten(self):
        self.store.path.parent.mkdir()
        self.store.lock_path.write_text("another writer")
        with self.assertRaisesRegex(progress.ProgressError, "正在写入"):
            self.store.start("01")
        self.assertEqual(self.store.lock_path.read_text(), "another writer")

    def test_two_stores_do_not_lose_previous_writes(self):
        other = progress.ProgressStore(self.root)
        self.store.note("01", "first writer")
        other.note("02", "second writer")
        loaded = progress.ProgressStore(self.root)
        self.assertEqual(set(loaded.data["labs"]), {"01", "02"})

    def test_failed_atomic_replace_preserves_original(self):
        self.store.start("01")
        original = self.store.path.read_bytes()
        with mock.patch.object(progress.os, "replace", side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                self.store.note("01", "not persisted")
        self.assertEqual(self.store.path.read_bytes(), original)
        self.assertFalse(self.store.lock_path.exists())
        self.assertEqual(list(self.store.path.parent.glob(".progress.json.*")), [])

    def test_fingerprint_read_error_is_clear(self):
        with mock.patch.object(Path, "open", side_effect=OSError("denied")):
            with self.assertRaisesRegex(progress.ProgressError, "无法读取"):
                progress.sha256_file(self.binary)

    def test_malformed_metadata_is_error(self):
        (self.lab / "lab.json").write_text("invalid")
        with self.assertRaisesRegex(progress.ProgressError, "元数据"):
            progress.ProgressStore(self.root)

    def test_duplicate_metadata_id_is_error(self):
        duplicate = self.root / "labs" / "phase02-file" / "lab-01-duplicate"
        duplicate.mkdir(parents=True)
        (duplicate / "lab.json").write_bytes((self.lab / "lab.json").read_bytes())
        with self.assertRaisesRegex(progress.ProgressError, "重复"):
            progress.ProgressStore(self.root)

    def test_invalid_title_is_error(self):
        item = json.loads((self.lab / "lab.json").read_text())
        item["title"] = " "
        (self.lab / "lab.json").write_text(json.dumps(item))
        with self.assertRaisesRegex(progress.ProgressError, "title"):
            progress.ProgressStore(self.root)

    def test_invalid_phase_is_error(self):
        item = json.loads((self.lab / "lab.json").read_text())
        item["phase"] = "x"
        (self.lab / "lab.json").write_text(json.dumps(item))
        with self.assertRaisesRegex(progress.ProgressError, "phase"):
            progress.ProgressStore(self.root)

    def test_invalid_prerequisites_is_error(self):
        item = json.loads((self.lab / "lab.json").read_text())
        item["prerequisites"] = "01"
        (self.lab / "lab.json").write_text(json.dumps(item))
        with self.assertRaisesRegex(progress.ProgressError, "prerequisites"):
            progress.ProgressStore(self.root)

    def test_empty_repository_has_no_recommendation(self):
        with tempfile.TemporaryDirectory() as root:
            summary = progress.ProgressStore(root).summary()
        self.assertEqual(summary["total"], 0)
        self.assertIsNone(summary["recommended_next"])

    def test_unmet_prerequisite_still_provides_explicit_recommendation(self):
        for item in self.store.catalog.values():
            item["prerequisites"] = ["50"]
        self.assertEqual(self.store.summary()["recommended_next"], "01")

    def test_external_report_path_is_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.md"
            report.write_text("A learner report outside the repository")
            self.passed()
            self.assertTrue(self.store.report("01", report, True)["report_confirmed"])

    def test_completed_all_labs_has_no_next_lab(self):
        self.ready()
        self.store.complete("01")
        self.store.check("02", self.binary)
        self.store.confirm("02", "knowledge", True)
        self.store.confirm("02", "debug", True)
        self.store.report("02", self.report, True)
        self.store.complete("02")
        self.assertIsNone(self.store.summary()["recommended_next"])
        self.assertIsNone(self.store.summary()["current_phase"])

    def invoke(self, *arguments):
        output, error = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
            code = progress.main(["--root", str(self.root), *arguments])
        return code, output.getvalue(), error.getvalue()

    def test_cli_list_shows_prerequisites(self):
        code, output, _ = self.invoke("list")
        self.assertEqual(code, 0)
        self.assertIn("NOT_STARTED", output)
        self.assertIn("前置: 01", output)

    def test_cli_status_shows_actual_progress(self):
        code, output, _ = self.invoke("status")
        self.assertEqual(code, 0)
        self.assertIn("Completed: 0 / 2", output)

    def test_cli_start_and_note(self):
        self.assertEqual(self.invoke("start", "01")[0], 0)
        self.assertEqual(self.invoke("note", "01", "--text", "observed")[0], 0)

    def test_cli_check_success_and_failure_exit_codes(self):
        with mock.patch.object(progress.ProgressStore, "check", return_value=self.outcome):
            self.assertEqual(self.invoke("check", "01", "--binary", str(self.binary))[0], 0)
        self.outcome["passed"] = False
        with mock.patch.object(progress.ProgressStore, "check", return_value=self.outcome):
            self.assertEqual(self.invoke("check", "01", "--binary", str(self.binary))[0], 1)

    def test_cli_confirmation_and_completion(self):
        self.passed()
        self.assertEqual(self.invoke("review", "01", "--confirm")[0], 0)
        self.assertEqual(self.invoke("debug", "01", "--confirm")[0], 0)
        self.assertEqual(self.invoke("report", "01", "--file", str(self.report), "--confirm")[0], 0)
        self.assertEqual(self.invoke("complete", "01")[0], 0)

    def test_cli_error_is_stderr_nonzero(self):
        code, output, error = self.invoke("complete", "01")
        self.assertEqual(code, 2)
        self.assertEqual(output, "")
        self.assertIn("核心测试", error)

    def test_cli_exports_file_and_stdout(self):
        self.assertIn('"completed": 0', self.invoke("export", "--format", "json")[1])
        target = self.root / "exports" / "progress.md"
        self.assertEqual(self.invoke("export", "--output", str(target))[0], 0)
        self.assertTrue(target.is_file())

    def test_cli_reports_stale_tests(self):
        self.passed()
        self.binary.write_bytes(b"changed")
        self.assertIn("旧测试结果可能失效", self.invoke("status")[1])


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="lsl-runner-")
        self.addCleanup(self.temporary.cleanup)
        self.lab = Path(self.temporary.name)
        (self.lab / "tests").mkdir()
        self.acceptance = self.lab / "tests" / "acceptance.py"
        self.binary = self.lab / "binary"
        self.binary.write_bytes(b"fixture")

    def test_real_unittest_success_is_recorded(self):
        self.acceptance.write_text(
            "import unittest, os\nfrom pathlib import Path\n"
            "class Acceptance(unittest.TestCase):\n"
            " def test_binary_environment(self):\n"
            "  self.assertEqual(Path(os.environ['LSL_BINARY']).read_bytes(), b'fixture')\n")
        result = progress.run_acceptance(self.lab, self.binary, 5)
        self.assertTrue(result["passed"], result["output"])
        self.assertEqual(result["test_count"], 1)

    def test_real_unittest_failure_is_not_success(self):
        self.acceptance.write_text("import unittest\nclass A(unittest.TestCase):\n def test_bad(self): self.fail('core absent')\n")
        result = progress.run_acceptance(self.lab, self.binary, 5)
        self.assertFalse(result["passed"])
        self.assertIn("core absent", result["output"])

    def test_empty_suite_is_not_success(self):
        self.acceptance.write_text("# accidentally empty suite\n")
        self.assertFalse(progress.run_acceptance(self.lab, self.binary, 5)["passed"])

    def test_skipped_acceptance_is_not_success(self):
        self.acceptance.write_text("import unittest\nclass A(unittest.TestCase):\n @unittest.skip('unfinished')\n def test_core(self): pass\n")
        self.assertFalse(progress.run_acceptance(self.lab, self.binary, 5)["passed"])

    def test_expected_failure_is_not_core_test_success(self):
        self.acceptance.write_text("import unittest\nclass A(unittest.TestCase):\n @unittest.expectedFailure\n def test_core(self): self.fail('unfinished')\n")
        self.assertFalse(progress.run_acceptance(self.lab, self.binary, 5)["passed"])

    def test_hung_suite_is_killed_with_timeout(self):
        self.acceptance.write_text("import time\ntime.sleep(30)\n")
        result = progress.run_acceptance(self.lab, self.binary, 0.1)
        self.assertFalse(result["passed"])
        self.assertTrue(result["timed_out"])
        self.assertLess(result["duration_seconds"], 5)

    def test_runner_preserves_only_bounded_output(self):
        self.acceptance.write_text("print('x' * 20000)\n")
        result = progress.run_acceptance(self.lab, self.binary, 5)
        self.assertLessEqual(len(result["output"]), progress.MAX_OUTPUT)


if __name__ == "__main__":
    unittest.main()
