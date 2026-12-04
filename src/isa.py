"""Система команд учебной виртуальной машины (УВМ).

Все команды имеют размер 3 байта. Поле A (код операции) занимает
биты 0-2. Поле B (операнд) занимает биты 3-16 у команды load
(константа) и биты 3-18 у команд store и le (адрес памяти).
Команда read операнда не имеет.
"""
from dataclasses import dataclass

COMMAND_SIZE = 3
OPCODE_BITS = 3
OPCODE_MASK = 0b111
MAX_CONST = 0x3FFF
MAX_ADDRESS = 0xFFFF

OP_LOAD = 0
OP_READ = 2
OP_STORE = 5
OP_LE = 7

MNEMONICS = {
    "load": OP_LOAD,
    "read": OP_READ,
    "store": OP_STORE,
    "le": OP_LE,
}
OPCODES = {code: name for name, code in MNEMONICS.items()}
OPS_WITH_OPERAND = {"load", "store", "le"}


class UvmError(Exception):
    """Ошибка ассемблирования или исполнения программы УВМ."""


@dataclass
class Instruction:
    """Команда в промежуточном представлении."""

    op: str
    a: int
    b: int = None

    def fields(self):
        """Строка полей команды вида «A=0, B=532» из спецификации."""
        if self.b is None:
            return f"A={self.a}"
        return f"A={self.a}, B={self.b}"


def max_operand(op):
    """Максимально допустимое значение поля B для команды."""
    if op == "load":
        return MAX_CONST
    return MAX_ADDRESS


def encode(instr):
    """Перевести команду из промежуточного представления в 3 байта.

    Поле A упаковывается в биты 0-2, поле B — в биты 3-23,
    байты записываются в порядке little-endian.
    """
    operand = instr.b if instr.b is not None else 0
    value = instr.a | (operand << OPCODE_BITS)
    return value.to_bytes(COMMAND_SIZE, "little")


def format_bytes(data):
    """Строка байтов вида «0xA0, 0x10, 0x00» из спецификации."""
    return ", ".join(f"0x{byte:02X}" for byte in data)


def decode(data):
    """Перевести 3 байта машинного кода в промежуточное
    представление (обратная к encode операция)."""
    if len(data) != COMMAND_SIZE:
        raise UvmError(
            f"ожидалось {COMMAND_SIZE} байта, получено {len(data)}"
        )
    value = int.from_bytes(data, "little")
    a = value & OPCODE_MASK
    if a not in OPCODES:
        raise UvmError(f"неизвестный код операции {a}")
    op = OPCODES[a]
    if op not in OPS_WITH_OPERAND:
        return Instruction(op=op, a=a)
    operand = (value >> OPCODE_BITS) & max_operand(op)
    return Instruction(op=op, a=a, b=operand)
