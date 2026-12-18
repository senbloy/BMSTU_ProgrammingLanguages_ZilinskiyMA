import sys
from dataclasses import replace
from pathlib import Path

from ast_nodes import Assign, BinOp, Block, Declare, If, Literal, Print, Program, Return, Unary, Variable, While

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Laboratory_work_10"))
from lexer import LexError, tokenize


TYPES = {"целое", "цел", "вещ", "вещественное", "строка"}
PRECEDENCE = ({"||"}, {"&&"}, {"==", "!=", "<", ">", "<=", ">="},
              {"+", "-"}, {"*", "/", "%"})
LITERALS = {"INT", "HEX", "BIN", "LONG", "FLOAT", "FLOAT_F", "STR"}


class ParseError(ValueError):
    def __init__(self, message, token):
        super().__init__(f"ParseError [{token.line}:{token.col}]: {message}")
        self.line, self.col = token.line, token.col


class Parser:
    def __init__(self, tokens, allow_empty_call=False):
        self.tokens = tokens
        self.position = 0
        self.allow_empty_call = allow_empty_call

    @property
    def current(self):
        return self.tokens[self.position]

    def advance(self):
        token = self.current
        self.position += 1
        return token

    def take(self, value):
        if self.current.value == value and self.current.kind in {"KW", "ID", "OP", "SEP"}:
            return self.advance()
        return None

    def expect(self, value):
        token = self.take(value)
        if token is None:
            raise ParseError(f"ожидалось {value!r}", self.current)
        return token

    def require(self, kind, description):
        if self.current.kind != kind:
            raise ParseError(f"ожидалось: {description}", self.current)
        return self.advance()

    def parse_program(self):
        self.expect("программа")
        name = self.require("ID", "имя программы").value
        body = self.block()
        self.expect("конец")
        self.require("EOF", "конец файла")
        return Program(name, body)

    def block(self):
        self.expect("{")
        body = []
        while self.current.kind != "EOF" and not (
            self.current.kind == "SEP" and self.current.value == "}"
        ):
            body.append(self.statement())
        self.expect("}")
        return tuple(body)

    def statement(self):
        if self.take("если"):
            condition = self.expression()
            yes = self.block()
            return If(condition, yes, self.block() if self.take("иначе") else ())
        if self.take("пока"):
            return While(self.expression(), self.block())
        if self.take("печать"):
            args = []
            if self.take("("):
                if not (self.allow_empty_call and self.take(")")):
                    args.append(self.expression())
                    while self.take(","):
                        args.append(self.expression())
                    self.expect(")")
            self.expect(";")
            return Print(tuple(args))
        if self.take("возврат"):
            if self.take(";"):
                return Return(None)
            value = self.expression()
            self.expect(";")
            return Return(value)
        if self.current.kind == "SEP" and self.current.value == "{":
            return Block(self.block())
        variable = self.require("ID", "оператор или имя переменной").value
        if self.take(":"):
            if self.current.kind != "KW" or self.current.value not in TYPES:
                raise ParseError("ожидался тип переменной", self.current)
            type_name = self.advance().value
            value = self.expression() if self.take("=") else None
            node = Declare(variable, type_name, value)
        else:
            if self.current.kind != "OP" or self.current.value not in {"=", "+=", "-="}:
                raise ParseError("ожидалось присваивание", self.current)
            node = Assign(variable, self.advance().value, self.expression())
        self.expect(";")
        return node

    def expression(self, level=0):
        if level == len(PRECEDENCE):
            return self.unary()
        left = self.expression(level + 1)
        while self.current.kind == "OP" and self.current.value in PRECEDENCE[level]:
            op = self.advance().value
            left = BinOp(op, left, self.expression(level + 1))
        return left

    def unary(self):
        token = self.current
        if token.kind == "OP" and token.value in {"!", "-", "+"}:
            return Unary(self.advance().value, self.unary())
        if self.take("("):
            value = self.expression()
            self.expect(")")
            return value
        if token.kind in LITERALS:
            return Literal(self.advance().value)
        if token.kind == "KW" and token.value in {"истина", "ложь"}:
            return Literal(self.advance().value == "истина")
        if token.kind == "ID":
            return Variable(self.advance().value)
        raise ParseError("ожидалось выражение", token)


def parse(source):
    return Parser(tokenize(source)).parse_program()


def parse_snippet(source):
    """Parse a REPL line, allowing the English spelling of the built-in print."""
    tokens = tokenize(source)
    if tokens[0].value == "программа":
        return Parser(tokens).parse_program()
    tokens = [replace(token, type="KW", value="печать")
              if token.kind == "ID" and token.value == "print" else token for token in tokens]
    if len(tokens) > 1 and tokens[-2].lexeme not in {";", "}"}:
        tokens.insert(-1, replace(tokens[-1], type="SEP", value=";", lexeme=";"))
    parser = Parser(tokens, allow_empty_call=True)
    body = []
    while parser.current.kind != "EOF":
        body.append(parser.statement())
    return Program("<ввод>", tuple(body))
