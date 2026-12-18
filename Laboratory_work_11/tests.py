import unittest
from pathlib import Path

from ast_nodes import Assign, BinOp, Block, Declare, If, Literal, Print, Return, Unary, Variable, While
from parser import LexError, ParseError, parse


def program(body):
    return parse(f"программа Тест {{ {body} }} конец").body


class ParserTests(unittest.TestCase):
    def test_precedence(self):
        self.assertEqual(program("x = 2 + 3 * 4;"), (
            Assign("x", "=", BinOp("+", Literal(2), BinOp("*", Literal(3), Literal(4)))),
        ))

    def test_associativity(self):
        node = program("x = 8 - 3 - 1;")[0]
        self.assertEqual(node.value, BinOp("-", BinOp("-", Literal(8), Literal(3)), Literal(1)))

    def test_grouping_and_unary(self):
        node = program("x = -(2 + 3);")[0]
        self.assertEqual(node.value, Unary("-", BinOp("+", Literal(2), Literal(3))))

    def test_boolean(self):
        node = program("x = истина || ложь && !ложь;")[0]
        self.assertEqual(node.value, BinOp("||", Literal(True),
                                          BinOp("&&", Literal(False), Unary("!", Literal(False)))))

    def test_declaration_and_compound_assignment(self):
        self.assertEqual(program("x: цел; x += 2;"), (
            Declare("x", "цел", None), Assign("x", "+=", Literal(2)),
        ))

    def test_print_and_return(self):
        self.assertEqual(program('печать; печать("да", x); возврат x;'), (
            Print(()), Print((Literal("да"), Variable("x"))), Return(Variable("x")),
        ))

    def test_nested_blocks(self):
        body = program("пока x < 5 { если x == 0 { { x += 1; } } иначе { возврат; } }")
        self.assertIsInstance(body[0], While)
        branch = body[0].body[0]
        self.assertIsInstance(branch, If)
        self.assertIsInstance(branch.then_body[0], Block)
        self.assertEqual(branch.else_body, (Return(None),))

    def test_comments_and_suffixes(self):
        self.assertEqual(program("# ввод\nx = 42L; /* дробь */ y = 3.5f;"), (
            Assign("x", "=", Literal(42)), Assign("y", "=", Literal(3.5)),
        ))

    def test_invalid_syntax(self):
        for source in ("x = ;", "x: не_тип;", "x = (1 + 2;", "x = 2",
                       "иначе { }", "печать(1,);", "x = 123abc;"):
            with self.subTest(source=source), self.assertRaises(ParseError):
                program(source)

    def test_error_coordinates(self):
        with self.assertRaises(ParseError) as caught:
            parse("программа Тест {\n  x = ;\n} конец")
        self.assertEqual((caught.exception.line, caught.exception.col), (2, 7))

    def test_lex_error_is_preserved(self):
        with self.assertRaises(LexError):
            program("x = 42LL;")

    def test_example(self):
        tree = parse(Path(__file__).with_name("example.bmstu").read_text(encoding="utf-8"))
        self.assertTrue(tree.name)
        self.assertGreater(len(tree.body), 1)

    def test_empty_program(self):
        self.assertEqual(program(""), ())

    def test_trailing_tokens(self):
        with self.assertRaises(ParseError):
            parse("программа Тест {} конец x")

    def test_missing_end(self):
        with self.assertRaises(ParseError):
            parse("программа Тест {}")

    def test_nested_blocks_with_no_else(self):
        branch = program("если x > 0 { { } }")[0]
        self.assertEqual(branch.then_body, (Block(()),))
        self.assertEqual(branch.else_body, ())

    def test_empty_parenthesized_print_is_invalid(self):
        with self.assertRaises(ParseError):
            program("печать();")

    def test_compare_after_arithmetic(self):
        self.assertEqual(program("x = 2 + 1 <= 6 / 2;")[0].value,
                         BinOp("<=", BinOp("+", Literal(2), Literal(1)),
                               BinOp("/", Literal(6), Literal(2))))


if __name__ == "__main__":
    unittest.main()
