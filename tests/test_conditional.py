import ast
from contextlib import redirect_stdout
import io
from types import ModuleType
import sys
import unittest
from unittest.mock import patch

from orqc.ast_nodes import Bool, Imprimir, Num, Se
from orqc.codegen import generate
from orqc.errors import OrqSyntaxError
from orqc.parser import parse


class TestConditional(unittest.TestCase):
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

    def test_conditional_truth_values_and_branches(self):
        cases = (
            ('SE VERDADEIRO ENTAO IMPRIMIR "sim" FIM', "sim\n"),
            ("SE FALSO ENTAO IMPRIMIR \"sim\" FIM", ""),
            (
                'SE 1 > 2 ENTAO IMPRIMIR "a" SENAO IMPRIMIR "b" FIM',
                "b\n",
            ),
            (
                'SE 2 > 1 ENTAO IMPRIMIR "a" SENAO IMPRIMIR "b" FIM',
                "a\n",
            ),
            (
                'VAR t = 200 SE t >= 150 ENTAO IMPRIMIR "caro" '
                'SENAO IMPRIMIR "barato" FIM',
                "caro\n",
            ),
            ('SE 0 ENTAO IMPRIMIR "x" SENAO IMPRIMIR "y" FIM', "y\n"),
            ('SE "" ENTAO IMPRIMIR "x" SENAO IMPRIMIR "y" FIM', "y\n"),
            ('SE "a" ENTAO IMPRIMIR "x" SENAO IMPRIMIR "y" FIM', "x\n"),
            ('SE 0.0 ENTAO IMPRIMIR "x" SENAO IMPRIMIR "y" FIM', "y\n"),
        )
        for body, expected in cases:
            with self.subTest(body=body):
                _, output = self.run_program(f"INICIO {body} FIM")
                self.assertEqual(output, expected)

    def test_service_result_truthiness(self):
        for result in ([], None):
            with self.subTest(result=result):
                _, output = self.run_program(
                    'INICIO SERVICO f() -> x SE x ENTAO IMPRIMIR "sim" '
                    'SENAO IMPRIMIR "nao" FIM FIM',
                    {"f": lambda value=result: value},
                )
                self.assertEqual(output, "nao\n")

    def test_multiple_commands_and_commands_around_conditional(self):
        source = """INICIO
IMPRIMIR "antes"
VAR condition = VERDADEIRO
SE condition ENTAO
    VAR x = 1
    SERVICO log("dentro")
    IMPRIMIR x
SENAO
    VAR x = 2
    IMPRIMIR "outro"
    SERVICO log("nao")
FIM
IMPRIMIR x
IMPRIMIR "depois"
FIM"""
        services = {"log": lambda message: print("LOG:" + message)}
        _, output = self.run_program(
            source,
            services,
        )
        self.assertEqual(
            output,
            "antes\nLOG:dentro\n1\n1\ndepois\n",
        )
        _, output = self.run_program(
            source.replace("VAR condition = VERDADEIRO", "VAR condition = FALSO"),
            services,
        )
        self.assertEqual(
            output,
            "antes\noutro\nLOG:nao\n2\ndepois\n",
        )

    def test_nested_else_binds_to_nearest_open_if(self):
        source = """INICIO
VAR a = 1
VAR b = 1
SE a ENTAO
    SE b ENTAO
        IMPRIMIR "ab"
    SENAO
        IMPRIMIR "a-nao-b"
    FIM
FIM
FIM"""
        for a, b, expected in (
            (1, 1, "ab\n"),
            (1, 0, "a-nao-b\n"),
            (0, 1, ""),
            (0, 0, ""),
        ):
            with self.subTest(a=a, b=b):
                source_with_values = source.replace("VAR a = 1", f"VAR a = {a}").replace(
                    "VAR b = 1", f"VAR b = {b}"
                )
                _, output = self.run_program(source_with_values)
                self.assertEqual(output, expected)

    def test_outer_else_after_inner_if_is_closed(self):
        source = """INICIO
VAR a = 1
VAR b = 1
SE a ENTAO
    SE b ENTAO
        IMPRIMIR "ab"
    FIM
SENAO
    IMPRIMIR "nao-a"
FIM
FIM"""
        for a, b, expected in (
            (1, 1, "ab\n"),
            (1, 0, ""),
            (0, 1, "nao-a\n"),
            (0, 0, "nao-a\n"),
        ):
            with self.subTest(a=a, b=b):
                source_with_values = source.replace("VAR a = 1", f"VAR a = {a}").replace(
                    "VAR b = 1", f"VAR b = {b}"
                )
                _, output = self.run_program(source_with_values)
                self.assertEqual(output, expected)

    def test_three_levels_of_conditionals_preserve_indentation_and_behavior(self):
        source = """INICIO
VAR a = 1
VAR b = 1
VAR c = 1
SE a ENTAO
    SE b ENTAO
        IMPRIMIR "ab"
    SENAO
        SE c ENTAO
            IMPRIMIR "c"
        SENAO
            IMPRIMIR "nao-c"
        FIM
    FIM
SENAO
    IMPRIMIR "nao-a"
FIM
FIM"""
        cases = (
            (1, 1, 1, "ab\n"),
            (1, 0, 1, "c\n"),
            (1, 0, 0, "nao-c\n"),
            (0, 1, 1, "nao-a\n"),
        )
        for a, b, c, expected in cases:
            with self.subTest(a=a, b=b, c=c):
                program = (
                    source.replace("VAR a = 1", f"VAR a = {a}")
                    .replace("VAR b = 1", f"VAR b = {b}")
                    .replace("VAR c = 1", f"VAR c = {c}")
                )
                code, output = self.run_program(program)
                self.assertEqual(output, expected)
                self.assertEqual(code.count("if "), 3)
                self.assertEqual(code.count("else:"), 3)

    def test_three_nested_ifs_without_else_on_one_line(self):
        code, output = self.run_program(
            'INICIO SE VERDADEIRO ENTAO SE VERDADEIRO ENTAO '
            'SE VERDADEIRO ENTAO IMPRIMIR "ok" FIM FIM FIM FIM'
        )
        self.assertEqual(output, "ok\n")
        self.assertIn("if True:\n    if True:\n        if True:\n", code)

    def test_conditional_ast_records_line_and_bodies(self):
        program = parse(
            "INICIO\nSE VERDADEIRO ENTAO\nIMPRIMIR 1\n"
            "SENAO\nIMPRIMIR 2\nFIM\nFIM"
        )
        self.assertEqual(
            program.comandos[0],
            Se(
                cond=Bool(True),
                then_body=[Imprimir(Num(1), 3)],
                else_body=[Imprimir(Num(2), 5)],
                line=2,
            ),
        )

    def test_invalid_conditionals_report_unexpected_token(self):
        cases = (
            ("SE x IMPRIMIR 1 FIM", "IMPRIMIR"),
            ("SE ENTAO IMPRIMIR 1 FIM", "ENTAO"),
            ("SE x ENTAO FIM", "FIM"),
            ("SE x ENTAO IMPRIMIR 1 SENAO FIM", "FIM"),
            ("INICIO SE x ENTAO IMPRIMIR 1 FIM", None),
            ("SENAO IMPRIMIR 1 FIM", "SENAO"),
            ("SE x ENTAO IMPRIMIR 1 SENAO IMPRIMIR 2 SENAO IMPRIMIR 3 FIM", "SENAO"),
            ("SE x ENTAO IMPRIMIR 1 ENTAO FIM", "ENTAO"),
            ("ENTAO IMPRIMIR 1 FIM", "ENTAO"),
            ("SE x < y < z ENTAO IMPRIMIR 1 FIM", "LT"),
            ("SE x == ENTAO IMPRIMIR 1 FIM", "ENTAO"),
        )
        for body, expected_token in cases:
            with self.subTest(body=body):
                source = body if body.startswith("INICIO") else f"INICIO {body} FIM"
                with self.assertRaises(OrqSyntaxError) as context:
                    parse(source)
                self.assertIsNotNone(context.exception.line)
                if expected_token is not None:
                    self.assertEqual(context.exception.token, expected_token)

    def test_parser_has_no_grammar_conflicts(self):
        import io

        import ply.yacc as yacc

        from orqc.parser import build_parser

        error_output = io.StringIO()
        debug_output = io.StringIO()
        build_parser(
            debug=True,
            errorlog=yacc.PlyLogger(error_output),
            debuglog=yacc.PlyLogger(debug_output),
        )
        self.assertNotIn(
            "conflict",
            (error_output.getvalue() + debug_output.getvalue()).lower(),
        )


if __name__ == "__main__":
    unittest.main()
