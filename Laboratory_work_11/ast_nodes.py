from dataclasses import dataclass


@dataclass(frozen=True)
class Program:
    name: str
    body: tuple


@dataclass(frozen=True)
class Literal:
    value: object


@dataclass(frozen=True)
class Variable:
    name: str


@dataclass(frozen=True)
class Unary:
    op: str
    operand: object


@dataclass(frozen=True)
class BinOp:
    op: str
    left: object
    right: object


@dataclass(frozen=True)
class Declare:
    name: str
    type_name: str
    value: object | None


@dataclass(frozen=True)
class Assign:
    name: str
    op: str
    value: object


@dataclass(frozen=True)
class If:
    condition: object
    then_body: tuple
    else_body: tuple


@dataclass(frozen=True)
class While:
    condition: object
    body: tuple


@dataclass(frozen=True)
class Print:
    args: tuple


@dataclass(frozen=True)
class Return:
    value: object | None


@dataclass(frozen=True)
class Block:
    body: tuple
