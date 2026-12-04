"""Тесты разбора языка ассемблера и режима тестирования."""
import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from src.assembler import main, parse_program
from src.isa import UvmError

LOAD_B = 532
STORE_B = 197
LE_B = 343


class TestParseProgram(unittest.TestCase):
    """Разбор CSV-программы во внутреннее представление."""

    def test_spec_program_fields(self):
        with open("examples/spec_tests.csv", encoding="utf-8") as f:
            program = parse_program(f.read())
        self.assertEqual([i.fields() for i in program], [
            f"A=0, B={LOAD_B}",
            "A=2",
            f"A=5, B={STORE_B}",
            f"A=7, B={LE_B}",
        ])

    def test_comments_and_empty_lines_skipped(self):
        program = parse_program("# привет\n\nload,1\n")
        self.assertEqual(len(program), 1)

    def test_unknown_mnemonic_rejected(self):
        with self.assertRaises(UvmError):
            parse_program("jump,1\n")

    def test_missing_operand_rejected(self):
        with self.assertRaises(UvmError):
            parse_program("load\n")

    def test_extra_operand_rejected(self):
        with self.assertRaises(UvmError):
            parse_program("read,5\n")

    def test_operand_not_a_number_rejected(self):
        with self.assertRaises(UvmError):
            parse_program("load,abc\n")

    def test_operand_out_of_range_rejected(self):
        with self.assertRaises(UvmError):
            parse_program("load,99999\n")

    def test_empty_program_rejected(self):
        with self.assertRaises(UvmError):
            parse_program("# только комментарий\n")


class TestTestMode(unittest.TestCase):
    """Режим тестирования выводит поля как в спецификации."""

    def test_ir_output(self):
        out = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "out.bin")
            with redirect_stdout(out):
                code = main(["examples/spec_tests.csv", output,
                             "--test"])
        self.assertEqual(code, 0)
        self.assertIn("A=0, B=532", out.getvalue())
        self.assertIn("A=7, B=343", out.getvalue())


if __name__ == "__main__":
    unittest.main()
