"""Тестовая задача: «<=» над вектором длины 5 и числом 144
(этап 5)."""
import unittest

from src.assembler import assemble, parse_program
from src.interpreter import Machine

VECTOR_FROM = 200
VECTOR_LEN = 5
CASES = {
    "examples/vector_task_1.csv": [1, 1, 0, 1, 0],
    "examples/vector_task_2.csv": [1, 1, 1, 1, 0],
    "examples/vector_task_3.csv": [0, 0, 0, 0, 1],
}


def run_file(path):
    """Ассемблировать файл программы и выполнить её на машине."""
    with open(path, encoding="utf-8") as f:
        program = parse_program(f.read())
    machine = Machine()
    machine.load_program(assemble(program))
    machine.run()
    return machine


class TestVectorTask(unittest.TestCase):
    """Результат записывается в исходный вектор."""

    def test_all_examples(self):
        for path, expected in CASES.items():
            machine = run_file(path)
            got = machine.memory[VECTOR_FROM:VECTOR_FROM +
                                 VECTOR_LEN]
            self.assertEqual(got, expected, path)


if __name__ == "__main__":
    unittest.main()
