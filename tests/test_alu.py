"""Тесты команды АЛУ «<=» (этап 4)."""
import unittest

from src.assembler import assemble, parse_program
from src.interpreter import Machine

RESULTS_FROM = 151
EXPECTED = [1, 0, 1]


def run_source(source):
    """Ассемблировать текст программы и выполнить её на машине."""
    machine = Machine()
    machine.load_program(assemble(parse_program(source)))
    machine.run()
    return machine


class TestLe(unittest.TestCase):
    """Бинарная операция «меньше или равно»."""

    def test_true_result(self):
        machine = run_source("load,120\nstore,150\n"
                             "load,50\nle,150\n")
        self.assertEqual(machine.acc, 1)

    def test_false_result(self):
        machine = run_source("load,120\nstore,150\n"
                             "load,200\nle,150\n")
        self.assertEqual(machine.acc, 0)

    def test_equal_values(self):
        machine = run_source("load,120\nstore,150\n"
                             "load,120\nle,150\n")
        self.assertEqual(machine.acc, 1)

    def test_results_saved_to_memory(self):
        with open("examples/le_test.csv", encoding="utf-8") as f:
            machine = run_source(f.read())
        got = machine.memory[RESULTS_FROM:RESULTS_FROM +
                             len(EXPECTED)]
        self.assertEqual(got, EXPECTED)


if __name__ == "__main__":
    unittest.main()
