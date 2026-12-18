import re

from tokens import DOUBLE_OPERATORS, KEYWORDS, SEPARATORS, SINGLE_OPERATORS, Token


IDENTIFIER = re.compile(r"[A-Za-zА-Яа-яЁё_][A-Za-zА-Яа-яЁё_0-9]*")
DECIMAL = re.compile(r"[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?")
HEXADECIMAL = re.compile(r"[0-9a-fA-F]+")
BINARY = re.compile(r"[01]+")
ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


class LexError(ValueError):
    def __init__(self, message, line, col):
        super().__init__(f"LexError [{line}:{col}]: {message}")
        self.line, self.col = line, col


class Lexer:
    def __init__(self, source):
        self.source = source.replace("\r\n", "\n").replace("\r", "\n")
        self.index = 0
        self.line = self.col = 1

    def peek(self):
        return self.source[self.index:self.index + 1]

    def advance(self, count=1):
        chunk = self.source[self.index:self.index + count]
        self.index += count
        for char in chunk:
            if char == "\n":
                self.line, self.col = self.line + 1, 1
            else:
                self.col += 4 if char == "\t" else 1
        return chunk

    def error(self, message):
        return LexError(message, self.line, self.col)

    def number(self):
        start = self.index
        pair = self.source[start:start + 2].lower()
        if pair in ("0x", "0b"):
            pattern, base, kind = (HEXADECIMAL, 16, "HEX") if pair == "0x" else (BINARY, 2, "BIN")
            self.advance(2)
            digits = pattern.match(self.source, self.index)
            if digits is None:
                raise self.error(f"ожидаются цифры после {pair}")
            self.advance(len(digits.group()))
            if self.peek().isdigit():
                raise self.error("цифра вне системы счисления")
            value = int(digits.group(), base)
        else:
            match = DECIMAL.match(self.source, start)
            digits = match.group()
            self.advance(len(digits))
            next_pair = self.source[self.index:self.index + 2]
            if self.peek() == "." or next_pair in {"e+", "E+", "e-", "E-"}:
                raise self.error("неполная дробная или экспоненциальная часть")
            kind = "FLOAT" if any(marker in digits for marker in ".eE") else "INT"
            if kind == "INT" and len(digits) > 1 and digits.startswith("0"):
                raise LexError("ведущий ноль в десятичном целом", self.line, self.col - len(digits))
            value = float(digits) if kind == "FLOAT" else int(digits)
        ending = IDENTIFIER.match(self.source, self.index)
        if ending:
            suffix = ending.group()
            if suffix == "L" and kind != "FLOAT":
                kind = "LONG"
                self.advance()
            elif suffix == "f" and kind in ("INT", "FLOAT"):
                kind, value = "FLOAT_F", float(value)
                self.advance()
            elif (len(suffix) == 1 or all(ch in "Lf" for ch in suffix)
                  or (suffix[0] in "Lf" and not suffix[1].isalpha())):
                raise self.error(f"недопустимый числовой суффикс {suffix!r}")
        return kind, value

    def string(self):
        row, col = self.line, self.col
        self.advance()
        value = []
        while self.peek() not in ("", "\n", '"'):
            if self.peek() == "\\":
                escape_row, escape_col = self.line, self.col
                self.advance()
                if self.peek() not in ESCAPES:
                    raise LexError("недопустимая escape-последовательность", escape_row, escape_col)
                value.append(ESCAPES[self.advance()])
            else:
                value.append(self.advance())
        if self.peek() != '"':
            raise LexError("незакрытая строка", row, col)
        self.advance()
        return "".join(value)

    def tokenize(self):
        tokens = []
        while self.index < len(self.source):
            char = self.peek()
            pair = self.source[self.index:self.index + 2]
            row, col, start = self.line, self.col, self.index
            if char.isspace():
                self.advance()
                continue
            if char == "#" or pair == "//":
                while self.peek() not in ("", "\n"):
                    self.advance()
                continue
            if pair == "/*":
                end = self.source.find("*/", self.index + 2)
                if end < 0:
                    raise self.error("незакрытый блочный комментарий")
                self.advance(end + 2 - self.index)
                continue
            if char in "0123456789":
                kind, value = self.number()
            elif char == '"':
                kind, value = "STR", self.string()
            elif (identifier := IDENTIFIER.match(self.source, self.index)):
                value = self.advance(len(identifier.group()))
                kind = "KW" if value in KEYWORDS else "ID"
            elif pair in DOUBLE_OPERATORS or char in SINGLE_OPERATORS:
                kind, value = "OP", self.advance(2 if pair in DOUBLE_OPERATORS else 1)
            elif char in SEPARATORS:
                kind, value = "SEP", self.advance()
            else:
                raise self.error(f"недопустимый символ {char!r}")
            tokens.append(Token(kind, value, row, col, self.source[start:self.index]))
        tokens.append(Token("EOF", "", self.line, self.col, ""))
        return tokens


def tokenize(source):
    return Lexer(source).tokenize()
