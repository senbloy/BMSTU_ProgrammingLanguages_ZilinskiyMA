import argparse
import re
import sys
from pathlib import Path


CYR = "А-Яа-яЁё"
PATTERNS = {
    "Дата": r"(?<![\w.])(?:0[1-9]|[12][0-9]|3[01])\.(?:0[1-9]|1[0-2])\.(?:[0-9]{4}|[0-9]{2})(?![\w]|\.[0-9])",
    "Время": r"(?<![\w.:])(?:[01][0-9]|2[0-3])[.:][0-5][0-9](?![\w]|[.:][0-9])",
    "Целое": r"(?<![\w.,:+-])[+-]?[0-9]+(?![\w]|[.,:][0-9])",
    "Вещественное": r"(?<![\w.,:+-])[+-]?(?:[0-9]+(?:[.,][0-9]*)?|[.,][0-9]+)(?![\w]|[.,:][0-9])",
    "Натуральное внутри текста": r"[0-9]*[1-9][0-9]*",
    "Заглавные последовательности": r"[A-ZА-ЯЁ]+",
    "Слово с русской буквой перед цифрой": rf"\b\w*[{CYR}]\w*[0-9]\w*\b",
    "Слово с заглавной буквы": r"\b[A-ZА-ЯЁ][A-Za-zА-Яа-яЁё]*\b",
    "Слово с гласной буквы": r"\b[AEIOUYaeiouyАЕЁИОУЫЭЮЯаеёиоуыэюя][A-Za-zА-Яа-яЁё]*\b",
}


def analyze(text):
    return {name: [m.group() for m in re.finditer(pattern, text)]
            for name, pattern in PATTERNS.items()}


def main():
    parser = argparse.ArgumentParser(description="Девять упражнений по регулярным выражениям")
    parser.add_argument("file", nargs="?", type=Path, help="входной текст UTF-8, по умолчанию stdin")
    args = parser.parse_args()
    text = args.file.read_text(encoding="utf-8-sig") if args.file else sys.stdin.read()
    for label, matches in analyze(text).items():
        print(f"{label}: {', '.join(matches) or 'нет совпадений'}")


if __name__ == "__main__":
    main()
