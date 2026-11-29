"""Compile shared teaching interfaces together in both include orders."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
HEADERS = (
    "labs/phase08-event-loop/lab-39-reactor/include/lab.h",
    "labs/phase08-event-loop/lab-40-backpressure-service/include/lab.h",
    "labs/phase10-capstone/lab-48-task-scheduler/include/lab.h",
    "labs/phase10-capstone/lab-49-service-reliability/include/lab.h",
)
PROBE = """
_Static_assert(sizeof(((struct lsl_connection_key *)0)->generation) == sizeof(uint64_t), "generation width");
_Static_assert(sizeof(((struct task_key *)0)->id) == sizeof(uint64_t), "task ID width");
int inspect_header_contract(void) {
    struct lsl_connection_key connection = {.fd = 7, .generation = 11};
    struct task_key task = {.id = 3, .connection_generation = connection.generation};
    enum task_state state = TASK_QUEUED;
    return connection.fd + (int)task.id + (int)state;
}
"""


@unittest.skipUnless(sys.platform.startswith("linux"), "course compilation targets Linux")
class PublicHeaderTests(unittest.TestCase):
    def test_related_labs_share_types_in_both_include_orders(self):
        sys.path.insert(0, str(ROOT / "tests"))
        from support import run_bounded
        compiler = shutil.which(os.environ.get("CC", "cc"))
        self.assertIsNotNone(compiler, "C17 compiler required for public-header verification")
        with tempfile.TemporaryDirectory(prefix="lsl-public-headers-") as directory:
            source = Path(directory) / "probe.c"
            for headers in (HEADERS, tuple(reversed(HEADERS))):
                with self.subTest(first_header=headers[0]):
                    includes = "".join(f'#include "{header}"\n' for header in headers)
                    source.write_text(includes + PROBE, encoding="utf-8")
                    result = run_bounded([compiler, "-std=c17", "-Wall", "-Wextra",
                                          "-Wpedantic", "-Werror", "-I", str(ROOT),
                                          "-fsyntax-only", str(source)])
                    self.assertEqual(result.returncode, 0, result.stderr.decode(errors="replace"))


if __name__ == "__main__":
    unittest.main()
