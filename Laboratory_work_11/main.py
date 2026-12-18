import argparse
from dataclasses import fields, is_dataclass
from pathlib import Path
from pprint import pprint

from parser import LexError, ParseError, parse


def describe(node):
    if is_dataclass(node):
        return {
            "узел": type(node).__name__,
            **{field.name: describe(getattr(node, field.name)) for field in fields(node)},
        }
    if isinstance(node, tuple):
        return [describe(child) for child in node]
    return node


def main():
    cli = argparse.ArgumentParser(description="Синтаксический анализ языка «Бауманец»")
    cli.add_argument("source", type=Path)
    args = cli.parse_args()
    try:
        tree = parse(args.source.read_text(encoding="utf-8-sig"))
    except (OSError, LexError, ParseError) as error:
        cli.exit(1, f"{error}\n")
    pprint(describe(tree), width=92, sort_dicts=False)


if __name__ == "__main__":
    main()
