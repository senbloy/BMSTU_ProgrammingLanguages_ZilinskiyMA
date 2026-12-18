import argparse
from pathlib import Path

from compiler import Compiler
from disasm import disasm
from parser import LexError, ParseError, parse_snippet
from vm import run


def execute(source, show_code, environment=None):
    bytecode = Compiler().compile(parse_snippet(source))
    if show_code:
        print(disasm(bytecode))
    run(bytecode, environment=environment)


def main():
    parser = argparse.ArgumentParser(description="Компиляция и исполнение байткода")
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--disasm", action="store_true", help="показать листинг байткода")
    args = parser.parse_args()
    errors = (LexError, ParseError, RuntimeError)
    if args.file is not None:
        try:
            execute(args.file.read_text(encoding="utf-8-sig"), args.disasm)
        except (*errors, OSError, UnicodeError) as error:
            parser.exit(1, f"{error}\n")
        return
    print("Введите команду. Для выхода введите :quit.")
    environment = {}
    while True:
        try:
            line = input(">>> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if line.strip() == ":quit":
            break
        if line.strip():
            try:
                execute(line, args.disasm, environment)
            except errors as error:
                print(error)


if __name__ == "__main__":
    main()
