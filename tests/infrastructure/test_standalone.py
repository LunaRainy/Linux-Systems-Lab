"""Regression for real per-lab CMake tests, including non-empty CTest runs."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class StandaloneBuildTests(unittest.TestCase):
    def command(self, *command):
        result = subprocess.run(list(map(str, command)), capture_output=True,
                                text=True, timeout=40)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_standalone_lab_registers_and_executes_real_ctest_cases(self):
        # Copy only this lab and its declared shared dependencies. No test
        # writes to learner sources or requires another completed exercise.
        source = ROOT / "labs/phase01-toolchain/lab-01-command-line"
        with tempfile.TemporaryDirectory(prefix="lsl-standalone-") as directory:
            base = Path(directory)
            isolated = base / "labs/phase01-toolchain" / source.name
            shutil.copytree(source, isolated)
            shutil.copytree(ROOT / "cmake", base / "cmake")
            (base / "examples").mkdir()
            shutil.copy2(ROOT / "examples/lab01.c", base / "examples/lab01.c")
            (base / "tools").mkdir()
            for name in ("check_example.py", "check_skeleton.py", "check_acceptance.py", "progress.py"):
                shutil.copy2(ROOT / "tools" / name, base / "tools" / name)
            build = base / "build"
            self.command("cmake", "-S", isolated, "-B", build,
                         "-DCMAKE_BUILD_TYPE=Debug")
            self.command("cmake", "--build", build, "--target", "lab01", "--parallel", "2")
            listing = self.command("ctest", "--test-dir", build,
                                   "--show-only=json-v1", "--no-tests=error")
            tests = json.loads(listing.stdout)["tests"]
            self.assertEqual({item["name"] for item in tests},
                             {"infra.example01", "infra.skeleton01", "acceptance.lab01", "contract.lab01"})
            run = self.command("ctest", "--test-dir", build, "-L", "infrastructure",
                               "--output-on-failure", "--no-tests=error")
            self.assertIn("2 tests", run.stdout)
            contract = self.command('ctest','--test-dir',build,'-L','^contract$',
                                    '--output-on-failure','--no-tests=error')
            self.assertIn('1 test',contract.stdout)


if __name__ == "__main__":
    unittest.main()
