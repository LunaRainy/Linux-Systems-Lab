import os
from pathlib import Path
import subprocess
import unittest

BINARY = str(Path(os.environ["LSL_BINARY"]).resolve())

class CommandLineAcceptance(unittest.TestCase):
    def run_lab(self, *args, **kwargs):
        return subprocess.run([BINARY, *args], capture_output=True,
                              timeout=5, **kwargs)

    def assert_usage_error(self, result):
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertTrue(result.stderr.strip())

    def test_help_contract(self):
        result = self.run_lab("--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        for token in (b"Usage", b"--name", b"--repeat", b"--upper"):
            self.assertIn(token, result.stdout)
        self.assertEqual(result.stderr, b"")

    def test_normal_output_and_streams(self):
        result = self.run_lab("--name", "Ada")
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"Ada\n", b""))

    def test_empty_argument_is_present(self):
        result = self.run_lab("--name", "")
        self.assertEqual((result.returncode, result.stdout), (0, b"\n"))

    def test_option_order_and_ascii_upper(self):
        result = self.run_lab("--repeat", "2", "--upper", "--name", "a B-中")
        self.assertEqual((result.returncode, result.stdout),
                         (0, "A B-中\nA B-中\n".encode()))

    def test_missing_and_unknown_options(self):
        for args in ((), ("--name",), ("--name", "x", "--repeat"), ("--wat",)):
            with self.subTest(args=args):
                self.assert_usage_error(self.run_lab(*args))

    def test_numeric_validation_has_no_partial_output(self):
        for text in ("0", "1001", "2x", "99999999999999999999999999"):
            with self.subTest(text=text):
                self.assert_usage_error(self.run_lab("--name", "x", "--repeat", text))

    def test_duplicate_options_rejected(self):
        self.assert_usage_error(self.run_lab("--name", "x", "--name", "y"))
        self.assert_usage_error(self.run_lab("--name", "x", "--upper", "--upper"))

    def test_length_limit_and_environment_independence(self):
        self.assert_usage_error(self.run_lab("--name", "x" * 4097))
        env = dict(os.environ, PATH="/nonexistent")
        result = self.run_lab("--name", "portable", env=env, cwd="/tmp")
        self.assertEqual((result.returncode, result.stdout), (0, b"portable\n"))

    def test_output_failure_is_not_reported_as_success(self):
        with open("/dev/full", "wb") as sink:
            result = subprocess.run([BINARY, "--name", "data"], stdout=sink,
                                    stderr=subprocess.PIPE, timeout=5)
        self.assertEqual(result.returncode, 1, result.stderr)

if __name__ == "__main__":
    unittest.main()
