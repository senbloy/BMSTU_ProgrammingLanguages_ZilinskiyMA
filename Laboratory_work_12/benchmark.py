from statistics import mean
from timeit import repeat

from compiler import Compiler
from interpreter import interpret
from parser import parse_snippet
from vm import run


BAUMANETS = "i = 0; s = 0; пока i < 1000 { s += i * i; i += 1; } печать(s);"
PYTHON = "i = 0\ns = 0\nwhile i < 1000:\n    s += i * i\n    i += 1\noutput(s)"


def compare(repetitions=5, runs=20):
    program = parse_snippet(BAUMANETS)
    bytecode = Compiler().compile(program)
    native = compile(PYTHON, "<benchmark>", "exec")
    values = []

    def capture(value):
        values.append(value)

    executors = {
        "CPython": lambda: exec(native, {"output": capture}),
        "Интерпретатор AST": lambda: interpret(program, capture),
        "Стековая ВМ": lambda: run(bytecode, capture),
    }
    for execute in executors.values():
        execute()
    if values != [332833500] * 3:
        raise RuntimeError(f"Исполнители вернули разные результаты: {values!r}")

    return {
        name: [elapsed * 1000 / runs for elapsed in repeat(execute, repeat=repetitions, number=runs)]
        for name, execute in executors.items()
    }


if __name__ == "__main__":
    print("5 серий по 20 запусков. Время одного запуска, мс.")
    for name, measurements in compare().items():
        print(f"{name}: {' / '.join(f'{value:.3f}' for value in measurements)}"
              f" | среднее {mean(measurements):.3f}")
