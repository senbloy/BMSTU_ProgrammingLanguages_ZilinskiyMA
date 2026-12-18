import random
import unittest
from pathlib import Path

from compiler import Bytecode, Compiler, Instruction
from disasm import disasm
from interpreter import interpret
from parser import parse_snippet
from vm import run


class VirtualMachineTests(unittest.TestCase):
    def check_program(self, source, expected, return_value=None):
        program = parse_snippet(source)
        bytecode = Compiler().compile(program)
        for execute in (lambda out: run(bytecode, out), lambda out: interpret(program, out)):
            output = []
            self.assertEqual(execute(lambda *args: output.append(args)), return_value)
            self.assertEqual(output, expected)

    def test_reference_disassembly(self):
        bytecode = Compiler().compile(parse_snippet("x = 3; print(x * x + 1)"))
        self.assertEqual(bytecode.consts, (3, 1))
        self.assertEqual(bytecode.names, ("x",))
        self.assertEqual(bytecode.code, tuple(Instruction(op, arg) for op, arg in (
            ("LOAD_CONST", 0), ("STORE_VAR", 0), ("LOAD_VAR", 0), ("LOAD_VAR", 0),
            ("MUL", None), ("LOAD_CONST", 1), ("ADD", None), ("CALL", ("print", 1)),
            ("HALT", None),
        )))
        self.assertIn("CALL             print, 1", disasm(bytecode))

    def test_example(self):
        self.check_program(Path(__file__).with_name("example.bmstu").read_text(encoding="utf-8"),
                           [("Сумма квадратов", 285)])

    def test_arithmetic_and_call(self):
        self.check_program("print(); print(7 - 2, 8 / 4, 7 % 4, -2, +3);",
                           [(), (5, 2.0, 3, -2, 3)])

    def test_short_circuit(self):
        self.check_program("print(истина || bad, ложь && (1/0), истина && 3, ложь || 0);",
                           [(True, False, True, False)])

    def test_declarations_return_and_branch(self):
        self.check_program('x: цел; s: строка; y: вещ; если x != 0 { печать(0); } '
                           'иначе { { x += 2; } } печать(s, y, x); возврат x; печать(1);',
                           [("", 0.0, 2)], 2)

    def test_persistent_session(self):
        environment = {}
        compiler = Compiler()
        run(compiler.compile(parse_snippet("x = 3")), environment=environment)
        output = []
        run(compiler.compile(parse_snippet("print(x + 2)")), output.append, environment)
        self.assertEqual(output, [5])
        self.assertEqual(environment, {"x": 3})

    def test_runtime_errors(self):
        for source in ("print(1 / 0)", "print(missing)"):
            with self.subTest(source=source), self.assertRaises(RuntimeError):
                run(Compiler().compile(parse_snippet(source)))

    def test_stack_checks(self):
        for instructions in ((Instruction("LOAD_CONST", 0), Instruction("HALT")),
                             (Instruction("ADD"), Instruction("HALT")),
                             (Instruction("JUMP_FWD", 10),)):
            with self.subTest(instructions=instructions), self.assertRaises(RuntimeError):
                run(Bytecode(instructions, (1,), ()))

    def test_random_programs(self):
        randomizer = random.Random(9)
        for index in range(50):
            limit, threshold, initial = (randomizer.randint(0, 12) for _ in range(3))
            source = (
                f"i = 0; s = {initial}; пока i < {limit} {{ "
                f"если i <= {threshold} {{ s += i * i; }} иначе {{ s -= i; }} i += 1; }} "
                "print(s, i);"
            )
            total = initial + sum(i * i if i <= threshold else -i for i in range(limit))
            with self.subTest(index=index):
                self.check_program(source, [(total, limit)])


if __name__ == "__main__":
    unittest.main()
