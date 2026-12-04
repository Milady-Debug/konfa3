"""Тесты формирования машинного кода (этап 2)."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from src.assembler import assemble, main, parse_program
from src.isa import COMMAND_SIZE, Instruction, encode, format_bytes

SPEC_BYTES = {
    "load,532": [0xA0, 0x10, 0x00],
    "read": [0x02, 0x00, 0x00],
    "store,197": [0x2D, 0x06, 0x00],
    "le,343": [0xBF, 0x0A, 0x00],
}


class TestEncode(unittest.TestCase):
    """Байтовые последовательности из спецификации УВМ."""

    def test_spec_vectors(self):
        for source, expected in SPEC_BYTES.items():
            instr = parse_program(source)[0]
            self.assertEqual(list(encode(instr)), expected, source)

    def test_command_size(self):
        instr = Instruction(op="load", a=0, b=1)
        self.assertEqual(len(encode(instr)), COMMAND_SIZE)

    def test_format_bytes(self):
        self.assertEqual(format_bytes(bytes([0xA0, 0x10, 0x00])),
                         "0xA0, 0x10, 0x00")


class TestAssembleFile(unittest.TestCase):
    """Запись двоичного файла и вывод его размера."""

    def run_cli(self, source_path, test_mode):
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "program.bin")
            argv = [source_path, output]
            if test_mode:
                argv.append("--test")
            out = io.StringIO()
            with redirect_stdout(out):
                code = main(argv)
            data = b""
            if os.path.exists(output):
                with open(output, "rb") as f:
                    data = f.read()
        return code, out.getvalue(), data

    def test_binary_file_matches_spec(self):
        code, _, data = self.run_cli("examples/spec_tests.csv", False)
        self.assertEqual(code, 0)
        expected = [b for seq in SPEC_BYTES.values() for b in seq]
        self.assertEqual(list(data), expected)

    def test_size_is_printed(self):
        _, out, data = self.run_cli("examples/spec_tests.csv", False)
        self.assertIn(f"Размер двоичного файла: {len(data)} байт", out)

    def test_test_mode_prints_bytes(self):
        _, out, _ = self.run_cli("examples/spec_tests.csv", True)
        for expected in SPEC_BYTES.values():
            self.assertIn(format_bytes(bytes(expected)), out)


if __name__ == "__main__":
    unittest.main()
