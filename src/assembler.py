"""CLI-ассемблер УВМ: переводит программу на языке CSV во внутреннее
представление (список команд Instruction)."""
import argparse
import csv
import sys

from src.isa import (
    MNEMONICS,
    OPS_WITH_OPERAND,
    Instruction,
    UvmError,
    encode,
    format_bytes,
    max_operand,
)

MAX_CSV_FIELDS = 2
MIN_OPERAND = 0
EXIT_OK = 0
EXIT_ERROR = 1


def parse_operand(row, op, lineno):
    """Разобрать поле B строки CSV и проверить его диапазон."""
    if op in OPS_WITH_OPERAND and len(row) < MAX_CSV_FIELDS:
        raise UvmError(
            f"строка {lineno}: команда «{op}» требует операнд"
        )
    if op not in OPS_WITH_OPERAND and len(row) >= MAX_CSV_FIELDS:
        raise UvmError(
            f"строка {lineno}: команда «{op}» не имеет операнда"
        )
    if op not in OPS_WITH_OPERAND:
        return None
    try:
        operand = int(row[1])
    except ValueError:
        raise UvmError(
            f"строка {lineno}: операнд «{row[1]}» не является числом"
        ) from None
    if operand < MIN_OPERAND or operand > max_operand(op):
        raise UvmError(
            f"строка {lineno}: операнд {operand} вне диапазона "
            f"0..{max_operand(op)}"
        )
    return operand


def parse_row(row, lineno):
    """Разобрать одну строку CSV в команду Instruction."""
    op = row[0]
    if len(row) > MAX_CSV_FIELDS:
        raise UvmError(
            f"строка {lineno}: лишние поля, ожидалось не более "
            f"{MAX_CSV_FIELDS}"
        )
    if op not in MNEMONICS:
        raise UvmError(f"строка {lineno}: неизвестная команда «{op}»")
    return Instruction(op=op, a=MNEMONICS[op],
                       b=parse_operand(row, op, lineno))


def parse_program(text):
    """Разобрать текст программы в список команд (внутреннее
    представление).

    Формат CSV: «мнемоника,операнд»; пустые строки и строки,
    начинающиеся с «#», игнорируются.
    """
    program = []
    rows = csv.reader(text.splitlines())
    for lineno, row in enumerate(rows, start=1):
        row = [cell.strip() for cell in row]
        if not row or not row[0] or row[0].startswith("#"):
            continue
        program.append(parse_row(row, lineno))
    if not program:
        raise UvmError("программа пуста")
    return program


def assemble(program):
    """Перевести программу из промежуточного представления в
    последовательность байтов машинного кода."""
    return b"".join(encode(instr) for instr in program)


def print_ir(program):
    """Вывести внутреннее представление программы (режим
    тестирования)."""
    print("Внутреннее представление программы:")
    for index, instr in enumerate(program):
        print(f"  {index}: {instr.op} — {instr.fields()}")


def print_machine_code(program):
    """Вывести байты каждой команды (режим тестирования)."""
    print("Машинный код:")
    for index, instr in enumerate(program):
        print(f"  {index}: {format_bytes(encode(instr))}")


def build_arg_parser():
    """Создать разборщик аргументов командной строки ассемблера."""
    parser = argparse.ArgumentParser(
        description="Ассемблер учебной виртуальной машины (УВМ)"
    )
    parser.add_argument("source", help="путь к исходному файлу (CSV)")
    parser.add_argument("output", help="путь к двоичному файлу")
    parser.add_argument("--test", action="store_true",
                        help="режим тестирования")
    return parser


def main(argv=None):
    """Точка входа ассемблера; возвращает код завершения."""
    args = build_arg_parser().parse_args(argv)
    try:
        with open(args.source, encoding="utf-8") as f:
            program = parse_program(f.read())
    except (OSError, UvmError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    binary = assemble(program)
    try:
        with open(args.output, "wb") as f:
            f.write(binary)
    except OSError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    print(f"Размер двоичного файла: {len(binary)} байт")
    if args.test:
        print_ir(program)
        print_machine_code(program)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
