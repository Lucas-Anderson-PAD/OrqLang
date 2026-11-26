import unittest

from orqc.errors import OrqLexError
from orqc.lexer import tokenize


class TestLexer(unittest.TestCase):
    def types(self, source):
        return [token.type for token in tokenize(source)]

    def test_keywords_and_case_sensitivity(self):
        self.assertEqual(self.types("INICIO FIM"), ["INICIO", "FIM"])
        self.assertEqual(self.types("inicio Fim"), ["ID", "ID"])
        self.assertEqual(
            self.types("SE ENTAO SENAO REPITA VEZES PARALELO"),
            ["SE", "ENTAO", "SENAO", "REPITA", "VEZES", "PARALELO"],
        )
        self.assertEqual(self.types("E OU NAO"), ["ID", "ID", "ID"])

    def test_identifiers(self):
        tokens_found = tokenize("_x abc_9 A1")
        self.assertEqual([token.value for token in tokens_found], ["_x", "abc_9", "A1"])
        self.assertEqual(self.types("9x"), ["NUM", "ID"])

    def test_integer_and_decimal_values(self):
        found = tokenize("VAR x = 10 VAR p = 2.5 007 2.50")
        self.assertEqual(
            [token.type for token in found],
            ["VAR", "ID", "ASSIGN", "NUM", "VAR", "ID", "ASSIGN", "NUM", "NUM", "NUM"],
        )
        self.assertEqual([found[i].value for i in (3, 7, 8, 9)], [10, 2.5, 7, 2.5])
        self.assertIs(type(found[3].value), int)
        self.assertIs(type(found[7].value), float)

    def test_strings_and_comments(self):
        found = tokenize('"Ana # não é comentário" "" x # comentário até o fim\n# só comentário')
        self.assertEqual([token.type for token in found], ["STR", "STR", "ID"])
        self.assertEqual([token.value for token in found], ["Ana # não é comentário", "", "x"])

    def test_operators_use_maximal_munch(self):
        self.assertEqual(
            self.types("a==b a!=b a<=b a>=b a<b a>b a=b"),
            [
                "ID", "EQ", "ID", "ID", "NE", "ID", "ID", "LE", "ID",
                "ID", "GE", "ID", "ID", "LT", "ID", "ID", "GT", "ID",
                "ID", "ASSIGN", "ID",
            ],
        )
        self.assertEqual(
            self.types("SERVICO f(x) -> y x->y 5-3 a - >b"),
            [
                "SERVICO", "ID", "LPAREN", "ID", "RPAREN", "ARROW", "ID",
                "ID", "ARROW", "ID", "NUM", "MINUS", "NUM", "ID", "MINUS",
                "GT", "ID",
            ],
        )
        self.assertEqual(self.types("1+2*3/4"), ["NUM", "PLUS", "NUM", "TIMES", "NUM", "DIVIDE", "NUM"])

    def test_function_arguments_and_booleans(self):
        self.assertEqual(
            self.types('f(1, "a", VERDADEIRO, FALSO)'),
            ["ID", "LPAREN", "NUM", "COMMA", "STR", "COMMA", "VERDADEIRO", "COMMA", "FALSO", "RPAREN"],
        )

    def test_lines_columns_and_crlf(self):
        source = "# comentário\n\nINICIO\n    VAR x = 1 # inline\nFIM\n"
        found = tokenize(source)
        self.assertEqual(
            [(token.type, token.line, token.column) for token in found],
            [
                ("INICIO", 3, 1),
                ("VAR", 4, 5),
                ("ID", 4, 9),
                ("ASSIGN", 4, 11),
                ("NUM", 4, 13),
                ("FIM", 5, 1),
            ],
        )
        crlf = tokenize("INICIO\r\n    VAR x = 1\r\nFIM")
        lf = tokenize("INICIO\n    VAR x = 1\nFIM")
        self.assertEqual(
            [(token.type, token.line, token.column) for token in crlf],
            [(token.type, token.line, token.column) for token in lf],
        )

    def test_each_tokenize_starts_at_line_one(self):
        self.assertEqual(tokenize("\nINICIO")[0].line, 2)
        self.assertEqual(tokenize("FIM")[0].line, 1)

    def assert_lex_error(self, source, line, column, message):
        with self.assertRaises(OrqLexError) as context:
            tokenize(source)
        error = context.exception
        self.assertEqual((error.line, error.column), (line, column))
        self.assertEqual(error.message, message)

    def test_illegal_characters_and_unterminated_strings(self):
        self.assert_lex_error("VAR x = 3 @", 1, 11, "caractere ilegal '@'")
        self.assert_lex_error("INICIO\n  VAR x = $", 2, 11, "caractere ilegal '$'")
        self.assert_lex_error("x ! y", 1, 3, "caractere ilegal '!'")
        self.assert_lex_error('"sem fechar', 1, 1, "string não terminada")
        self.assert_lex_error('a = "abc\ndef"', 1, 5, "string não terminada")
        invalid_characters = (
            ("1.", 1, 2, "caractere ilegal '.'"),
            ("5.", 1, 2, "caractere ilegal '.'"),
            (".5", 1, 1, "caractere ilegal '.'"),
            ("a ; b", 1, 3, "caractere ilegal ';'"),
            ("{", 1, 1, "caractere ilegal '{'"),
            ("[", 1, 1, "caractere ilegal '['"),
            ("'a'", 1, 1, 'caractere ilegal "\'"'),
            ("&", 1, 1, "caractere ilegal '&'"),
            ("á", 1, 1, "caractere ilegal 'á'"),
        )
        for source, line, column, message in invalid_characters:
            with self.subTest(source=source):
                self.assert_lex_error(source, line, column, message)

    def test_error_format_includes_filename_and_location(self):
        with self.assertRaises(OrqLexError) as context:
            tokenize("x @")
        self.assertEqual(
            context.exception.format("arquivo.orq"),
            "arquivo.orq: Erro léxico (linha 1, coluna 3): caractere ilegal '@'",
        )


if __name__ == "__main__":
    unittest.main()
