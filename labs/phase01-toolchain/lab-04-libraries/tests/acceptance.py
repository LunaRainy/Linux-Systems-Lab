import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BINARY = Path(os.environ["LSL_BINARY"]).resolve()
SHARED = BINARY.with_name("lab04_shared")
LIBDIR = BINARY.parent.parent / "lib"
LAB = Path(__file__).resolve().parents[1]

class LibraryAcceptance(unittest.TestCase):
    def run_lab(self, *args, binary=BINARY, **kwargs):
        return subprocess.run([str(binary), *args], capture_output=True,
                              timeout=5, **kwargs)

    def test_static_consumer_behavior(self):
        result = self.run_lab("21")
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"42\n", b""))

    def test_shared_consumer_behavior(self):
        self.assertTrue(SHARED.is_file(), "build target lab04_shared too")
        result = self.run_lab("-1000000", binary=SHARED)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"-2000000\n", b""))

    def test_usage_and_numeric_errors(self):
        for args in ((), ("1", "2"), ("1x",), ("1000001",)):
            result = self.run_lab(*args)
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertTrue(result.stderr)

    def test_archive_and_shared_symbol_exports(self):
        for library, flags in ((LIBDIR / "liblab04_math.a", []),
                               (LIBDIR / "liblab04_math.so", ["-D"])):
            self.assertTrue(library.is_file(), str(library))
            result = subprocess.run(["nm", *flags, str(library)], capture_output=True,
                                    text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertRegex(result.stdout, r"T lab04_scale")

    def test_needed_entries_distinguish_linking_modes(self):
        for binary, expected in ((BINARY, False), (SHARED, True)):
            result = subprocess.run(["readelf", "-d", str(binary)],
                                    capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 0, result.stderr)
            needed = [line for line in result.stdout.splitlines() if "NEEDED" in line]
            self.assertEqual(any("liblab04_math.so" in line for line in needed), expected)
            if expected:
                self.assertIn("$ORIGIN/../lib", result.stdout)

    def test_missing_shared_library_is_a_loader_failure(self):
        self.assertTrue(SHARED.is_file(), "build target lab04_shared too")
        with tempfile.TemporaryDirectory(prefix="lsl04-") as directory:
            isolated = Path(directory) / "bin/lab04_shared"
            isolated.parent.mkdir()
            shutil.copy2(SHARED, isolated)
            env = dict(os.environ)
            env.pop("LD_LIBRARY_PATH", None)
            env.pop("LD_PRELOAD", None)
            result = self.run_lab("1", binary=isolated, env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertIn(b"liblab04_math.so", result.stderr)

    def test_library_rejects_invalid_pointer_and_preserves_error_output(self):
        with tempfile.TemporaryDirectory(prefix="lsl04-api-") as directory:
            base = Path(directory)
            probe = base / "probe.c"
            probe.write_text('''#include "lab04.h"
#include <errno.h>
#include <stddef.h>
int main(void) {
    int output = 17;
    if (lab04_scale(1000001, &output) != -1 || errno != EINVAL || output != 17) return 1;
    errno = 0;
    if (lab04_scale(1, NULL) != -1 || errno != EINVAL) return 2;
    if (lab04_scale(-9, &output) != 0 || output != -18) return 3;
    return 0;
}
''', encoding="utf-8")
            result = subprocess.run([os.environ.get("CC", "gcc"), "-std=c17", "-I",
                                     str(LAB / "include"), str(probe), str(LAB / "lib/scale.c"),
                                     "-o", str(base / "probe")], capture_output=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run([str(base / "probe")], capture_output=True, timeout=5)
            self.assertEqual(result.returncode, 0, "library API contract failed: " + str(result))

if __name__ == "__main__":
    unittest.main()
