import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

LAB = Path(__file__).resolve().parents[1]
ROOT = LAB.parents[2]
BINARY = str(Path(os.environ["LSL_BINARY"]).resolve())

class ModularBuildAcceptance(unittest.TestCase):
    def run_lab(self, *args):
        return subprocess.run([BINARY, *args], capture_output=True, timeout=5)

    def test_arithmetic_contract(self):
        result = self.run_lab("add", "20", "-8")
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"12\n", b""))
        result = self.run_lab("sub", "-1000000000", "1000000000")
        self.assertEqual((result.returncode, result.stdout), (0, b"-2000000000\n"))

    def test_invalid_operation(self):
        result = self.run_lab("mul", "2", "3")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertTrue(result.stderr)

    def test_missing_operand(self):
        result = self.run_lab("add", "2")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertTrue(result.stderr)

    def test_malformed_and_out_of_range_operand(self):
        for number in ("", "1e2", "1000000001", "999999999999999999999"):
            result = self.run_lab("sub", number, "1")
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertTrue(result.stderr)

    def command(self, *args):
        result = subprocess.run(list(map(str, args)), capture_output=True,
                                text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def copy_project(self, base):
        source = base / "labs/phase01-toolchain" / LAB.name
        shutil.copytree(LAB, source)
        shutil.copytree(ROOT / "cmake", base / "cmake")
        (base / "examples").mkdir()
        shutil.copy2(ROOT / "examples/lab03.c", base / "examples/lab03.c")
        return source

    def configure(self, source, build, config="Debug"):
        self.command("cmake", "-G", "Unix Makefiles", "-S", source, "-B", build,
                     "-DCMAKE_BUILD_TYPE=" + config)
        self.command("cmake", "--build", build, "--target", "lab03")

    def objects(self, build):
        return {path.name: path.stat().st_mtime_ns
                for path in (build / "CMakeFiles/lab03.dir/src").glob("*.o")}

    def test_four_sources_and_incremental_implementation_change(self):
        with tempfile.TemporaryDirectory(prefix="lsl03-") as directory:
            base = Path(directory)
            source = self.copy_project(base)
            build = base / "build"
            self.configure(source, build)
            before = self.objects(build)
            self.assertEqual(set(before), {"main.c.o", "parse.c.o", "arithmetic.c.o", "format.c.o"})
            self.command("cmake", "--build", build, "--target", "lab03")
            self.assertEqual(before, self.objects(build), "unchanged build recompiled objects")
            with (source / "src/format.c").open("a") as stream:
                stream.write("\n/* dependency probe */\n")
            self.command("cmake", "--build", build, "--target", "lab03")
            after = self.objects(build)
            self.assertNotEqual(before["format.c.o"], after["format.c.o"])
            for name in ("main.c.o", "parse.c.o", "arithmetic.c.o"):
                self.assertEqual(before[name], after[name], name)

    def test_public_header_dependency_and_release_behavior(self):
        with tempfile.TemporaryDirectory(prefix="lsl03-") as directory:
            base = Path(directory)
            source = self.copy_project(base)
            build = base / "debug"
            self.configure(source, build)
            before = self.objects(build)
            with (source / "include/format.h").open("a") as stream:
                stream.write("\n/* header dependency probe */\n")
            self.command("cmake", "--build", build, "--target", "lab03")
            after = self.objects(build)
            for name in ("main.c.o", "format.c.o"):
                self.assertNotEqual(before[name], after[name], name)
            for name in ("parse.c.o", "arithmetic.c.o"):
                self.assertEqual(before[name], after[name], name)
            release = base / "release"
            self.configure(source, release, "Release")
            for executable in (build / "bin/lab03", release / "bin/lab03"):
                result = subprocess.run([str(executable), "add", "-3", "8"],
                                        capture_output=True, timeout=5)
                self.assertEqual((result.returncode, result.stdout), (0, b"5\n"))

if __name__ == "__main__":
    unittest.main()
