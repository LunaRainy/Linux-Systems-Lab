import os
from pathlib import Path
import subprocess
import tempfile
import unittest

LAB = Path(__file__).resolve().parents[1]
BINARY = str(Path(os.environ["LSL_BINARY"]).resolve())
CC = os.environ.get("CC", "gcc")

class CompilationAcceptance(unittest.TestCase):
    def run_lab(self, *args):
        return subprocess.run([BINARY, *args], capture_output=True, timeout=5)

    def compile(self, *args, ok=True):
        result = subprocess.run([CC, *map(str, args)], capture_output=True, timeout=20)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))
        return result

    def test_cross_unit_behavior(self):
        result = self.run_lab("11")
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"40\n", b""))

    def test_signed_range_boundary(self):
        for text, expected in (("-1000", b"-2993\n"), ("1000", b"3007\n")):
            with self.subTest(text=text):
                result = self.run_lab(text)
                self.assertEqual((result.returncode, result.stdout), (0, expected))

    def test_argument_count(self):
        for args in ((), ("1", "2")):
            result = self.run_lab(*args)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertTrue(result.stderr)

    def test_numeric_errors(self):
        for text in ("", "2tail", "1001", "9999999999999999999999"):
            result = self.run_lab(text)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertTrue(result.stderr)

    def test_real_preprocessor_and_assembly_products(self):
        with tempfile.TemporaryDirectory(prefix="lsl02-") as directory:
            base = Path(directory)
            pre = base / "main.i"
            asm = base / "main.s"
            common = ["-std=c17", "-O0", "-I", LAB / "include"]
            self.compile(*common, "-E", LAB / "src/main.c", "-o", pre)
            self.compile(*common, "-S", LAB / "src/main.c", "-o", asm)
            self.assertIn("lab02_transform", pre.read_text())
            self.assertIn("lab02_transform", asm.read_text())
            self.assertIn("main", asm.read_text())
            self.assertGreater(pre.stat().st_size, 0)
            self.assertNotEqual(pre.read_bytes(), asm.read_bytes())

    def test_object_symbols_and_missing_definition_failure(self):
        with tempfile.TemporaryDirectory(prefix="lsl02-") as directory:
            base = Path(directory)
            objects = [base / "main.o", base / "transform.o"]
            for name, obj in zip(("main", "transform"), objects):
                self.compile("-std=c17", "-O0", "-I", LAB / "include", "-c",
                             LAB / f"src/{name}.c", "-o", obj)
            symbols = subprocess.run(["nm", str(objects[0])], capture_output=True,
                                     text=True, timeout=5)
            self.assertEqual(symbols.returncode, 0, symbols.stderr)
            self.assertRegex(symbols.stdout, r"U lab02_transform")
            local = subprocess.run(["nm", str(objects[1])], capture_output=True,
                                   text=True, timeout=5)
            self.assertRegex(local.stdout, r"t lab02_bias")
            self.assertRegex(local.stdout, r"T lab02_transform")
            broken = self.compile(objects[0], "-o", base / "incomplete", ok=False)
            self.assertNotEqual(broken.returncode, 0, "missing definition must fail to link")
            self.compile(*objects, "-o", base / "complete")
            result = subprocess.run([str(base / "complete"), "0"],
                                    capture_output=True, timeout=5)
            self.assertEqual((result.returncode, result.stdout), (0, b"7\n"))

if __name__ == "__main__":
    unittest.main()
