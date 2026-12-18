import unittest

from lexer import LexError, tokenize


class LexerTests(unittest.TestCase):
    def test_numeric_literals(self):
        source = "42L 3.5f 2f 0 0xAf 0b110 2.5e-2"
        self.assertEqual([(t.kind, t.value, t.lexeme) for t in tokenize(source)[:-1]], [
            ("LONG", 42, "42L"), ("FLOAT_F", 3.5, "3.5f"), ("FLOAT_F", 2.0, "2f"),
            ("INT", 0, "0"), ("HEX", 175, "0xAf"), ("BIN", 6, "0b110"),
            ("FLOAT", 0.025, "2.5e-2"),
        ])

    def test_identifier_after_number(self):
        self.assertEqual([(t.kind, t.lexeme) for t in tokenize("42Layer 123abc")[:-1]], [
            ("INT", "42"), ("ID", "Layer"), ("INT", "123"), ("ID", "abc"),
        ])

    def test_string_comments_and_longest_operator(self):
        tokens = tokenize('/* a */ счёт += 1; // z\n# y\nпечать("X\\n");')
        self.assertEqual([t.kind for t in tokens],
                         ["ID", "OP", "INT", "SEP", "KW", "SEP", "STR", "SEP", "SEP", "EOF"])
        self.assertEqual((tokens[0].line, tokens[0].col), (1, 9))
        self.assertEqual((tokens[1].value, tokens[1].line, tokens[1].col), ("+=", 1, 14))
        self.assertEqual((tokens[6].value, tokens[6].line), ("X\n", 3))

    def test_errors(self):
        for source, position in (
            ("42LL", (1, 3)), ("3.5g", (1, 4)), ("5i", (1, 2)), ("42L9", (1, 3)),
            ("0b102", (1, 5)), ("0x", (1, 3)), ("1e+", (1, 2)), ("01", (1, 1)),
            ("\n /* z", (2, 2)), ('"x', (1, 1)), ('"\\z"', (1, 2)), ("@", (1, 1)),
        ):
            with self.subTest(source=source):
                with self.assertRaises(LexError) as caught:
                    tokenize(source)
                self.assertEqual((caught.exception.line, caught.exception.col), position)


if __name__ == "__main__":
    unittest.main()
