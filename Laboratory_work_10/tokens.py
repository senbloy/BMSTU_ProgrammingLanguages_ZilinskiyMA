from dataclasses import dataclass


KEYWORDS = set("если иначе пока возврат функция истина ложь программа печать "
               "целое цел вещ вещественное строка".split())
DOUBLE_OPERATORS = {"==", "!=", "<=", ">=", "+=", "-=", "&&", "||", "++"}
SINGLE_OPERATORS = set("+-*/%=<>!")
SEPARATORS = set("(){}[],;:.")


@dataclass(frozen=True)
class Token:
    type: str
    value: object
    line: int
    col: int
    lexeme: str

    @property
    def kind(self):
        return self.type
