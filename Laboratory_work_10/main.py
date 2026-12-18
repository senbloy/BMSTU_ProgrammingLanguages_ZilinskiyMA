import argparse
from pathlib import Path

from lexer import LexError, tokenize


def main():
    parser = argparse.ArgumentParser(description="Лексер языка «Бауманец»")
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        tokens = tokenize(args.source.read_text(encoding="utf-8-sig"))
    except (OSError, LexError) as error:
        parser.exit(1, f"{error}\n")
    print(f"{'Строка':>6} {'Столбец':>7} {'Тип':<9} {'Лексема':<18} Значение")
    for token in tokens:
        print(f"{token.line:>6} {token.col:>7} {token.type:<9} "
              f"{token.lexeme!r:<18} {token.value!r}")


if __name__ == "__main__":
    main()
