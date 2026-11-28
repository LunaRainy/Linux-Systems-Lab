"""Probe semantics; no compiler or pre-existing project build required."""
import contextlib
import importlib.util
import io
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("check_skeleton", ROOT / "tools/check_skeleton.py")
probe = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(probe)


class SkeletonProbeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.source = Path(self.tmp.name) / "main.c"
        self.binary = Path(self.tmp.name) / "lab01"
        self.binary.write_bytes(b"test binary placeholder")
        self.source.write_text("/* TODO(LAB-01): implement */\n"
                               'const char *status = "UNIMPLEMENTED";\n', encoding="utf-8")
        self.output = io.StringIO()
        self.capture = contextlib.redirect_stdout(self.output)
        self.capture.__enter__()
        self.addCleanup(self.capture.__exit__, None, None, None)

    def invoke(self, returncode=77, stderr=b"UNIMPLEMENTED\n"):
        with patch.object(probe.subprocess, "run", return_value=
                          subprocess.CompletedProcess([], returncode, b"", stderr)) as run:
            probe.check(self.binary, self.source, "01")
            return run

    def test_untouched_stub_requires_explicit_77(self):
        run = self.invoke()
        self.assertIn("unimplemented (77)", self.output.getvalue())
        self.assertEqual(run.call_args.kwargs["timeout"], 5)

    def test_stub_cannot_return_success(self):
        with self.assertRaisesRegex(ValueError, "must exit 77, got 0"):
            self.invoke(0)

    def test_stub_crash_fails(self):
        with self.assertRaisesRegex(ValueError, "got -11"):
            self.invoke(-11)

    def test_stub_cannot_silently_return_77(self):
        with self.assertRaisesRegex(ValueError, "lacks an explicit"):
            self.invoke(stderr=b"")

    def test_chinese_diagnostic_is_recognized(self):
        self.invoke(stderr="实验未实现".encode())

    def test_changed_program_is_not_treated_as_completed(self):
        self.source.write_text("int main(void) { return 0; }\n", encoding="utf-8")
        with patch.object(probe.subprocess, "run") as run:
            probe.check(self.binary, self.source, "01")
        run.assert_not_called()
        self.assertIn("strict acceptance required", self.output.getvalue())

    def test_todo_without_stub_sentinel_does_not_enforce_77(self):
        self.source.write_text("/* TODO(LAB-01): more observations */\n", encoding="utf-8")
        with patch.object(probe.subprocess, "run") as run:
            probe.check(self.binary, self.source, "01")
        run.assert_not_called()

    def test_binary_must_exist_even_after_edit(self):
        self.source.write_text("int main(void) { return 0; }\n", encoding="utf-8")
        self.binary.unlink()
        with self.assertRaisesRegex(ValueError, "missing compiled"):
            probe.check(self.binary, self.source, "01")

    def test_bad_identifier_rejected(self):
        for value in ("00", "51", "1", "../01", "x"):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "lab id"):
                probe.check(self.binary, self.source, value)

    def test_timeout_returns_nonzero_cli(self):
        with patch.object(probe, "check", side_effect=subprocess.TimeoutExpired("lab01", 5)), \
                contextlib.redirect_stderr(io.StringIO()) as stderr:
            result = probe.main(["--binary", str(self.binary), "--source", str(self.source), "--lab", "01"])
        self.assertEqual(result, 1)
        self.assertIn("skeleton infrastructure error", stderr.getvalue())

    def test_cli_success(self):
        with patch.object(probe, "check") as check:
            self.assertEqual(probe.main(["--binary", str(self.binary), "--source", str(self.source), "--lab", "01"]), 0)
        check.assert_called_once_with(str(self.binary), str(self.source), "01")


if __name__ == "__main__":
    unittest.main()
