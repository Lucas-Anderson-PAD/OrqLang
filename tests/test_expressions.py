import ast
from contextlib import redirect_stdout
import io
from types import ModuleType
import sys
import unittest
from unittest.mock import patch

from orqc.ast_nodes import BinOp, Num, UnaryOp
from orqc.codegen import generate
from orqc.errors import OrqSyntaxError
from orqc.parser import dump_ast, parse


class TestExpressions(unittest.TestCase):
    def run_program(self, source, services=None):
        code = generate(parse(source))
        ast.parse(code)

        runtime = ModuleType("runtime")
        runtime.__path__ = []
        service_module = ModuleType("runtime.servicos")
        for name, function in (services or {}).items():
            setattr(service_module, name, function)
        runtime.servicos = service_module

        output = io.StringIO()
        with patch.dict(
            sys.modules,
            {"runtime": runtime, "runtime.servicos": service_module},
        ):
            with redirect_stdout(output):
                exec(code, {})
        return code, output.getvalue()

    def test_expression_values(self):
        cases = (
            ("2 + 3 * 4", "14\n"),
            ("(2 + 3) * 4", "20\n"),
            ("10 - 3 - 2", "5\n"),
            ("10 - (3 - 2)", "9\n"),
            ("-5 + 8", "3\n"),
            ("-2 * 3", "-6\n"),
            ("-(2 + 3)", "-5\n"),
            ("-(2 * 3)", "-6\n"),
            ("2 * -3", "-6\n"),
            ("1 - -1", "2\n"),
            ("- - 4", "4\n"),
            ("5 / 2", "2.5\n"),
            ("8 / 2 / 2", "2.0\n"),
            ("8 / (2 / 2)", "8.0\n"),
            ("2 * (3 + 4) * 5", "70\n"),
            ("7 - 2 * 3 + 1", "2\n"),
            ("((1))", "1\n"),
            ("2.5 * 2", "5.0\n"),
            ("1 < 2", "True\n"),
            ("2 < 1", "False\n"),
            ("3 >= 3", "True\n"),
            ("2 != 2", "False\n"),
            ("1 + 1 == 2", "True\n"),
            ("(1 < 2) == VERDADEIRO", "True\n"),
            ("(1 < 2) < 3", "True\n"),
            ('"a" + "b"', "ab\n"),
            ("VERDADEIRO == FALSO", "False\n"),
        )
        for expression, expected in cases:
            with self.subTest(expression=expression):
                _, output = self.run_program(f"INICIO IMPRIMIR {expression} FIM")
                self.assertEqual(output, expected)

    def test_required_parentheses_are_preserved_in_generated_text(self):
        cases = (
            ("10 - (3 - 2)", "print(10 - (3 - 2))"),
            ("8 / (2 / 2)", "print(8 / (2 / 2))"),
            ("(1 < 2) == VERDADEIRO", "print((1 < 2) == True)"),
            ("(1 < 2) < 3", "print((1 < 2) < 3)"),
        )
        for expression, expected_line in cases:
            with self.subTest(expression=expression):
                code, _ = self.run_program(f"INICIO IMPRIMIR {expression} FIM")
                self.assertEqual(code.splitlines()[-1], expected_line)

    def test_associativity_and_unary_ast_shape(self):
        left_associative = parse("INICIO IMPRIMIR 10 - 3 - 2 FIM").comandos[0].expr
        self.assertEqual(
            left_associative,
            BinOp("-", BinOp("-", Num(10), Num(3)), Num(2)),
        )

        grouped_right = parse("INICIO IMPRIMIR 10 - (3 - 2) FIM").comandos[0].expr
        self.assertEqual(
            grouped_right,
            BinOp("-", Num(10), BinOp("-", Num(3), Num(2))),
        )

        unary = parse("INICIO IMPRIMIR - - 4 FIM").comandos[0].expr
        self.assertEqual(unary, UnaryOp("-", UnaryOp("-", Num(4))))

    def test_ast_dump_includes_binary_and_unary_nodes(self):
        tree = dump_ast(parse("INICIO IMPRIMIR -x + 2 FIM"))

        self.assertIn("BinOp(", tree)
        self.assertIn("UnaryOp(", tree)
        self.assertIn("Num(value=2)", tree)

    def test_variables_and_service_arguments_accept_expressions(self):
        source = """INICIO
VAR x = 2
VAR y = 3
IMPRIMIR -x * y
IMPRIMIR x + y * x
IMPRIMIR (x + y) * x
IMPRIMIR x * y == 6
SERVICO f(x + 1, -y, x < y)
FIM"""

        def capture_arguments(*arguments):
            print(repr(arguments))

        code, output = self.run_program(source, {"f": capture_arguments})

        self.assertEqual(
            output,
            "-6\n8\n10\nTrue\n(3, -3, True)\n",
        )
        self.assertIn("f(x + 1, -y, x < y)", code)

    def test_invalid_expressions_report_unexpected_token(self):
        cases = (
            ("1 < x < 10", "LT"),
            ("1 == 2 == 3", "EQ"),
            ("1 < 2 > 0", "GT"),
            ("a == b != c", "NE"),
            ("1 +", "FIM"),
            ("* 2", "TIMES"),
            ("2 * * 3", "TIMES"),
            ("1 + + 2", "PLUS"),
            ("+ 3", "PLUS"),
            ("(1 + 2", "FIM"),
            ("1 + 2)", "RPAREN"),
            ("()", "RPAREN"),
            ("1 2", "NUM"),
            ("1 <", "FIM"),
            ("< 1", "LT"),
            ("1 -> 2", "ARROW"),
        )
        for expression, token_type in cases:
            with self.subTest(expression=expression):
                with self.assertRaises(OrqSyntaxError) as context:
                    parse(f"INICIO IMPRIMIR {expression} FIM")
                self.assertEqual(context.exception.line, 1)
                self.assertEqual(context.exception.token, token_type)

        with self.assertRaises(OrqSyntaxError) as context:
            parse("INICIO VAR x = 3 * FIM")
        self.assertEqual(context.exception.line, 1)
        self.assertEqual(context.exception.token, "FIM")

        with self.assertRaises(OrqSyntaxError) as context:
            parse("INICIO SERVICO f(1 +) FIM")
        self.assertEqual(context.exception.line, 1)
        self.assertEqual(context.exception.token, "RPAREN")

if __name__ == "__main__":
    unittest.main()
