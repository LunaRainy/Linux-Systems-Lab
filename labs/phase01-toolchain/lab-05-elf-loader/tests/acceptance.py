import json
import os
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import unittest

LAB = Path(__file__).resolve().parents[1]
BINARY = str(Path(os.environ["LSL_BINARY"]).resolve())

class ElfAcceptance(unittest.TestCase):
    def run_lab(self, *args):
        return subprocess.run([BINARY, *map(str, args)], capture_output=True, timeout=5)

    def fixture(self, directory):
        binary = Path(directory) / "layout"
        result = subprocess.run([os.environ.get("CC", "gcc"), "-std=c17", "-O0", "-no-pie",
                                 str(LAB / "fixtures/layout.c"), "-o", str(binary)],
                                capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        return binary

    def inspect(self, binary):
        result = self.run_lab("inspect", binary)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        return json.loads(result.stdout)

    def test_header_fields_from_independent_decoder(self):
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            binary = self.fixture(directory)
            data = binary.read_bytes()
            header = struct.unpack_from("<16sHHIQQQIHHHHHH", data)
            result = self.inspect(binary)
            self.assertEqual(result["class"], 64)
            self.assertEqual(result["type"], "EXEC")
            self.assertEqual(result["entry"], header[4])
            self.assertEqual(result["program_headers"], header[10])
            self.assertEqual(result["section_headers"], header[12])

    def test_sections_and_bss_are_not_file_bytes(self):
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            binary = self.fixture(directory)
            result = self.inspect(binary)
            for section in (".text", ".data", ".rodata", ".bss"):
                self.assertIn(section, result["sections"])
            self.assertTrue(any(item["memsz"] > item["filesz"]
                                for item in result["load_segments"]), result)

    def test_load_permissions_and_sizes_match_program_headers(self):
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            binary = self.fixture(directory)
            data = binary.read_bytes()
            header = struct.unpack_from("<16sHHIQQQIHHHHHH", data)
            expected = []
            for index in range(header[10]):
                item = struct.unpack_from("<IIQQQQQQ", data, header[5] + index * header[9])
                if item[0] == 1:
                    flags = "".join(letter if item[1] & mask else "-"
                                    for letter, mask in (("r", 4), ("w", 2), ("x", 1)))
                    expected.append({"flags": flags, "filesz": item[5], "memsz": item[6]})
            self.assertEqual(self.inspect(binary)["load_segments"], expected)

    def test_maps_reports_virtual_ranges_and_permissions(self):
        result = self.run_lab("maps")
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.decode().splitlines()
        self.assertGreater(len(lines), 1)
        for line in lines:
            match = re.match(r"^([0-9a-f]+)-([0-9a-f]+) ([r-][w-][x-][ps]) [0-9a-f]+ ", line)
            self.assertIsNotNone(match, line)
            self.assertLess(int(match[1], 16), int(match[2], 16))
        self.assertTrue(any(Path(BINARY).name in line for line in lines))

    def test_empty_and_truncated_inputs_rejected(self):
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            target = Path(directory) / "bad"
            for data in (b"", b"\x7fELF", b"\x7fELF\x02\x01" + b"\x00" * 20):
                target.write_bytes(data)
                result = self.run_lab("inspect", target)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, b"")
                self.assertTrue(result.stderr)

    def test_table_offset_outside_file_rejected(self):
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            binary = self.fixture(directory)
            data = bytearray(binary.read_bytes())
            struct.pack_into("<Q", data, 32, (1 << 64) - 1)
            binary.write_bytes(data)
            result = self.run_lab("inspect", binary)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertTrue(result.stderr)

    def test_bad_magic_and_unsupported_class_rejected(self):
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            binary = self.fixture(directory)
            original = binary.read_bytes()
            for offset, value in ((0, 0), (4, 1), (5, 2)):
                data = bytearray(original)
                data[offset] = value
                binary.write_bytes(data)
                result = self.run_lab("inspect", binary)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, b"")
                self.assertTrue(result.stderr)

    def test_usage_and_missing_file_errors(self):
        result = self.run_lab("inspect")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertTrue(result.stderr)
        with tempfile.TemporaryDirectory(prefix="lsl05-") as directory:
            result = self.run_lab("inspect", Path(directory) / "missing")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, b"")
            self.assertTrue(result.stderr)

if __name__ == "__main__":
    unittest.main()
