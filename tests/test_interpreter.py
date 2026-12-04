"""Тесты интерпретатора УВМ (этап 3)."""
import json
import os
import tempfile
import unittest

from src.assembler import assemble, parse_program
from src.interpreter import Machine, main, parse_range
from src.isa import UvmError, decode, encode

COPY_SOURCE = [7, 8, 9]
COPY_FROM = 200
COPY_TO = 300


def run_source(source):
    """Ассемблировать текст программы и выполнить её на машине."""
    machine = Machine()
    machine.load_program(assemble(parse_program(source)))
    machine.run()
    return machine


class TestDecode(unittest.TestCase):
    """Перевод байтов в промежуточное представление."""

    def test_roundtrip(self):
        program = parse_program("load,532\nread\nstore,197\n")
        for instr in program:
            self.assertEqual(decode(encode(instr)), instr)

    def test_bad_size_rejected(self):
        with self.assertRaises(UvmError):
            decode(b"\x01\x02")

    def test_unknown_opcode_rejected(self):
        with self.assertRaises(UvmError):
            decode(bytes([0x03, 0x00, 0x00]))


class TestMachine(unittest.TestCase):
    """Выполнение команд load, read и store."""

    def test_load_and_store(self):
        machine = run_source("load,42\nstore,100\n")
        self.assertEqual(machine.memory[100], 42)

    def test_read_by_accumulator(self):
        machine = run_source("load,42\nstore,100\nload,100\nread\n")
        self.assertEqual(machine.acc, 42)

    def test_copy_array_program(self):
        with open("examples/copy_array.csv", encoding="utf-8") as f:
            machine = run_source(f.read())
        copied = machine.memory[COPY_TO:COPY_TO + len(COPY_SOURCE)]
        self.assertEqual(copied, COPY_SOURCE)
        source = machine.memory[COPY_FROM:COPY_FROM +
                                 len(COPY_SOURCE)]
        self.assertEqual(source, COPY_SOURCE)

    def test_address_out_of_memory_rejected(self):
        machine = run_source("load,16383\n")
        machine.acc = 70000
        with self.assertRaises(UvmError):
            machine.execute(parse_program("read")[0])

    def test_unaligned_program_rejected(self):
        machine = Machine()
        with self.assertRaises(UvmError):
            machine.load_program(b"\x01\x02")


class TestRangeAndDump(unittest.TestCase):
    """Диапазон адресов и JSON-дамп памяти."""

    def test_parse_range(self):
        self.assertEqual(parse_range("100-110"), (100, 110))

    def test_bad_range_rejected(self):
        with self.assertRaises(UvmError):
            parse_range("abc")

    def test_main_writes_json_dump(self):
        with tempfile.TemporaryDirectory() as tmp:
            binary = os.path.join(tmp, "p.bin")
            dump = os.path.join(tmp, "dump.json")
            with open(binary, "wb") as f:
                f.write(assemble(parse_program("load,5\nstore,100")))
            code = main([binary, dump, "100-102"])
            with open(dump, encoding="utf-8") as f:
                data = json.load(f)
        self.assertEqual(code, 0)
        self.assertEqual(data, {"100": 5, "101": 0, "102": 0})


if __name__ == "__main__":
    unittest.main()
