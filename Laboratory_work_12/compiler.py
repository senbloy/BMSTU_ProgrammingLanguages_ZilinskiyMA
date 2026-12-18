import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Laboratory_work_11"))
from ast_nodes import Assign, BinOp, Block, Declare, If, Literal, Print, Return, Unary, Variable, While

BINARY = {
    "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD",
    "==": "EQ", "!=": "NE", "<": "LT", "<=": "LE", ">": "GT", ">=": "GE",
}
UNARY = {"+": "UPLUS", "-": "UMINUS", "!": "NOT"}
DEFAULTS = {"целое": 0, "цел": 0, "вещественное": 0.0, "вещ": 0.0, "строка": ""}


@dataclass(frozen=True)
class Instruction:
    op: str
    arg: int | tuple[str, int] | None = None


@dataclass(frozen=True)
class Bytecode:
    code: tuple
    consts: tuple
    names: tuple[str, ...]


class Compiler:
    def compile(self, program):
        self.code = []
        self.consts = []
        self.const_indexes = {}
        self.names = {}
        self.compile_body(program.body)
        self.emit("HALT")
        return Bytecode(tuple(self.code), tuple(self.consts), tuple(self.names))

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def patch(self, position):
        self.code[position] = Instruction(self.code[position].op, len(self.code))

    def constant(self, value):
        key = (type(value), value)
        if key not in self.const_indexes:
            self.const_indexes[key] = len(self.consts)
            self.consts.append(value)
        self.emit("LOAD_CONST", self.const_indexes[key])

    def slot(self, name):
        return self.names.setdefault(name, len(self.names))

    def compile_expr(self, node):
        match node:
            case Literal(value):
                self.constant(value)
            case Variable(name):
                self.emit("LOAD_VAR", self.slot(name))
            case Unary(op, operand):
                self.compile_expr(operand)
                self.emit(UNARY[op])
            case BinOp(("&&" | "||") as op, left, right):
                self.compile_expr(left)
                if op == "||":
                    self.emit("NOT")
                short = self.emit("JUMP_IF_FALSE")
                self.compile_expr(right)
                self.emit("BOOL")
                end = self.emit("JUMP_FWD")
                self.patch(short)
                self.constant(op == "||")
                self.patch(end)
            case BinOp(op, left, right):
                self.compile_expr(left)
                self.compile_expr(right)
                self.emit(BINARY[op])
            case _:
                raise TypeError(f"Unknown expression: {node!r}")

    def compile_body(self, body):
        for node in body:
            match node:
                case Declare(name, type_name, value):
                    self.compile_expr(value if value is not None else Literal(DEFAULTS[type_name]))
                    self.emit("STORE_VAR", self.slot(name))
                case Assign(name, op, value):
                    slot = self.slot(name)
                    if op != "=":
                        self.emit("LOAD_VAR", slot)
                    self.compile_expr(value)
                    if op != "=":
                        self.emit(BINARY[op[0]])
                    self.emit("STORE_VAR", slot)
                case Print(args):
                    for arg in args:
                        self.compile_expr(arg)
                    self.emit("CALL", ("print", len(args)))
                case If(condition, then_body, else_body):
                    self.compile_expr(condition)
                    otherwise = self.emit("JUMP_IF_FALSE")
                    self.compile_body(then_body)
                    if else_body:
                        end = self.emit("JUMP_FWD")
                        self.patch(otherwise)
                        self.compile_body(else_body)
                        self.patch(end)
                    else:
                        self.patch(otherwise)
                case While(condition, loop_body):
                    start = len(self.code)
                    self.compile_expr(condition)
                    exit_loop = self.emit("JUMP_IF_FALSE")
                    self.compile_body(loop_body)
                    self.emit("LOOP", start)
                    self.patch(exit_loop)
                case Block(inner):
                    self.compile_body(inner)
                case Return(value):
                    self.compile_expr(value if value is not None else Literal(None))
                    self.emit("RETURN")
                case _:
                    raise TypeError(f"Unknown statement: {node!r}")
