"""CLI-интерпретатор УВМ: исполняет двоичную программу и сохраняет
дамп памяти в формате JSON."""
import argparse
import json
import sys

from src.isa import COMMAND_SIZE, UvmError, decode

MEMORY_SIZE = 65536
RANGE_PARTS = 2
EXIT_OK = 0
EXIT_ERROR = 1


class Machine:
    """Модель УВМ: объединённая память команд и данных и регистр-
    аккумулятор."""

    def __init__(self):
        """Создать машину с обнулённой памятью и аккумулятором."""
        self.memory = [0] * MEMORY_SIZE
        self.acc = 0
        self.program_end = 0

    def load_program(self, data):
        """Загрузить байты программы в начало общей памяти."""
        if len(data) > MEMORY_SIZE:
            raise UvmError("программа не помещается в память")
        if len(data) % COMMAND_SIZE != 0:
            raise UvmError(
                f"размер программы {len(data)} не кратен размеру "
                f"команды ({COMMAND_SIZE})"
            )
        self.memory[:len(data)] = data
        self.program_end = len(data)

    def cell(self, address):
        """Прочитать ячейку памяти с проверкой адреса."""
        if address < 0 or address >= MEMORY_SIZE:
            raise UvmError(f"адрес {address} вне памяти")
        return self.memory[address]

    def execute(self, instr):
        """Выполнить одну команду промежуточного представления."""
        if instr.op == "load":
            self.acc = instr.b
        elif instr.op == "read":
            self.acc = self.cell(self.acc)
        elif instr.op == "store":
            self.memory[instr.b] = self.acc
        elif instr.op == "le":
            self.acc = int(self.acc <= self.cell(instr.b))
        else:
            raise UvmError(f"команда «{instr.op}» не реализована")

    def run(self):
        """Основной цикл: чтение команды из памяти, перевод в
        промежуточное представление, выполнение."""
        executed = 0
        pc = 0
        while pc < self.program_end:
            data = bytes(self.memory[pc:pc + COMMAND_SIZE])
            self.execute(decode(data))
            pc += COMMAND_SIZE
            executed += 1
        return executed


def parse_range(text):
    """Разобрать диапазон адресов вида «100-110»."""
    parts = text.split("-")
    if len(parts) != RANGE_PARTS:
        raise UvmError(f"некорректный диапазон «{text}»")
    try:
        start, end = int(parts[0]), int(parts[1])
    except ValueError:
        raise UvmError(f"некорректный диапазон «{text}»") from None
    if start < 0 or end >= MEMORY_SIZE or start > end:
        raise UvmError(f"диапазон «{text}» вне памяти")
    return start, end


def build_arg_parser():
    """Создать разборщик аргументов командной строки
    интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор учебной виртуальной машины (УВМ)"
    )
    parser.add_argument("binary", help="путь к двоичному файлу")
    parser.add_argument("dump", help="путь к файлу дампа памяти")
    parser.add_argument("range", help="диапазон адресов, напр. 0-99")
    return parser


def main(argv=None):
    """Точка входа интерпретатора; возвращает код завершения."""
    args = build_arg_parser().parse_args(argv)
    machine = Machine()
    try:
        with open(args.binary, "rb") as f:
            machine.load_program(f.read())
        start, end = parse_range(args.range)
        executed = machine.run()
        dump = {str(a): machine.memory[a]
                for a in range(start, end + 1)}
        with open(args.dump, "w", encoding="utf-8") as f:
            json.dump(dump, f, indent=2)
    except (OSError, UvmError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    print(f"Выполнено команд: {executed}")
    print(f"Дамп памяти {start}-{end} сохранён в {args.dump}")
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
