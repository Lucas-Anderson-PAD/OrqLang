import ast
from contextlib import redirect_stdout
import io
from types import ModuleType
import sys
import unittest
from unittest.mock import patch

from orqc.ast_nodes import Imprimir, Num, Repita
from orqc.codegen import generate
from orqc.errors import OrqSyntaxError
from orqc.parser import parse


class TestRepeat(unittest.TestCase):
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

    def test_repeat_counts_and_expression_counts(self):
        cases = (
            ('REPITA 3 VEZES IMPRIMIR "x" FIM', "x\nx\nx\n"),
            (
                'REPITA 0 VEZES IMPRIMIR "x" FIM IMPRIMIR "fim"',
                "fim\n",
            ),
            ('REPITA 1 VEZES IMPRIMIR "x" FIM', "x\n"),
            ("VAR n = 2 REPITA n VEZES IMPRIMIR n FIM", "2\n2\n"),
            ('REPITA 1 + 2 VEZES IMPRIMIR "x" FIM', "x\nx\nx\n"),
            ('VAR n = 2 REPITA n * 2 VEZES IMPRIMIR "x" FIM', "x\n" * 4),
        )
        for body, expected in cases:
            with self.subTest(body=body):
                _, output = self.run_program(f"INICIO {body} FIM")
                self.assertEqual(output, expected)

    def test_service_calls_inside_repeat_run_once_per_iteration(self):
        calls = []

        def log(message):
            calls.append(message)

        self.run_program(
            'INICIO REPITA 2 VEZES SERVICO log("a") FIM FIM',
            {"log": log},
        )
        self.assertEqual(calls, ["a", "a"])

    def test_nested_repeats_and_nested_counting(self):
        source = """INICIO
REPITA 2 VEZES
    REPITA 3 VEZES
        IMPRIMIR "i"
    FIM
    IMPRIMIR "f"
FIM
FIM"""
        _, output = self.run_program(source)
        self.assertEqual(output, "i\ni\ni\nf\ni\ni\ni\nf\n")

    def test_repeat_and_conditional_nest_in_both_directions(self):
        repeat_in_conditional = (
            'INICIO SE VERDADEIRO ENTAO REPITA 2 VEZES '
            'IMPRIMIR "se" FIM SENAO IMPRIMIR "nao" FIM FIM'
        )
        _, output = self.run_program(repeat_in_conditional)
        self.assertEqual(output, "se\nse\n")

        conditional_in_repeat = (
            'INICIO VAR n = 0 REPITA 3 VEZES '
            'SE n < 1 ENTAO IMPRIMIR "zero" SENAO IMPRIMIR "mais" FIM '
            'VAR n = n + 1 FIM FIM'
        )
        _, output = self.run_program(conditional_in_repeat)
        self.assertEqual(output, "zero\nmais\nmais\n")

    def test_loop_body_variables_remain_visible_after_loop(self):
        _, output = self.run_program(
            'INICIO REPITA 1 VEZES VAR dentro = "ok" FIM IMPRIMIR dentro FIM'
        )
        self.assertEqual(output, "ok\n")

    def test_generated_loop_names_do_not_collide_with_user_variables(self):
        source = """INICIO
VAR i = "i"
VAR _ = "underscore"
VAR _orq = "orq"
REPITA 1 VEZES IMPRIMIR i FIM
REPITA 1 VEZES REPITA 1 VEZES IMPRIMIR _orq FIM FIM
IMPRIMIR i
IMPRIMIR _
IMPRIMIR _orq
FIM"""
        code, output = self.run_program(source)
        self.assertEqual(output, "i\norq\ni\nunderscore\norq\n")
        self.assertIn("for _orq_i0 in range(1):", code)
        self.assertIn("for _orq_i1 in range(1):", code)
        self.assertIn("for _orq_i2 in range(1):", code)
        self.assertEqual(code.count("for _orq_i"), 3)

    def test_generated_loop_names_reset_for_each_program(self):
        program = parse('INICIO REPITA 1 VEZES IMPRIMIR "a" FIM FIM')
        self.assertIn("for _orq_i0 in range(1):", generate(program))
        self.assertIn("for _orq_i0 in range(1):", generate(program))

    def test_count_is_evaluated_once_before_loop_body_changes_it(self):
        source = """INICIO
VAR n = 3
REPITA n VEZES
    VAR n = n + 1
    IMPRIMIR n
FIM
IMPRIMIR n
FIM"""
        code, output = self.run_program(source)

        self.assertEqual(output, "4\n5\n6\n6\n")
        self.assertIn("for _orq_i0 in range(n):", code)
        self.assertNotIn("while ", code)

    def test_invalid_non_integer_count_uses_python_runtime_behavior(self):
        with self.assertRaises(TypeError):
            self.run_program('INICIO REPITA 2.5 VEZES IMPRIMIR "x" FIM FIM')

        _, output = self.run_program(
            'INICIO REPITA -1 VEZES IMPRIMIR "x" FIM IMPRIMIR "fim" FIM'
        )
        self.assertEqual(output, "fim\n")

    def test_repeat_ast_records_count_body_and_line(self):
        program = parse("INICIO\nREPITA 2 VEZES\nIMPRIMIR 1\nFIM\nFIM")
        loop = program.comandos[0]
        self.assertEqual(
            loop,
            Repita(
                count=Num(2),
                body=[Imprimir(Num(1), 3)],
                line=2,
            ),
        )

    def test_two_fim_close_repeat_and_program(self):
        _, output = self.run_program(
            'INICIO REPITA 1 VEZES IMPRIMIR "x" FIM FIM'
        )
        self.assertEqual(output, "x\n")

    def test_invalid_repeat_syntax_reports_line_and_token(self):
        cases = (
            ('REPITA 3 IMPRIMIR "x" FIM', "IMPRIMIR"),
            ('REPITA VEZES IMPRIMIR "x" FIM', "VEZES"),
            ('REPITA 3 VEZES FIM', "FIM"),
            ('REPITA 3 VEZES IMPRIMIR "x"', None),
            ('VEZES IMPRIMIR "x" FIM', "VEZES"),
            ('REPITA 3 VEZES VEZES IMPRIMIR "x" FIM', "VEZES"),
            ('REPITA 1 < 2 < 3 VEZES IMPRIMIR "x" FIM', "LT"),
            ('REPITA 3 + VEZES IMPRIMIR "x" FIM', "VEZES"),
        )
        for body, expected_token in cases:
            with self.subTest(body=body):
                with self.assertRaises(OrqSyntaxError) as context:
                    parse(f"INICIO {body} FIM")
                self.assertIsNotNone(context.exception.line)
                self.assertEqual(context.exception.token, expected_token)

    def test_extra_fim_after_repeat_and_program_is_rejected(self):
        with self.assertRaises(OrqSyntaxError) as context:
            parse('INICIO REPITA 3 VEZES IMPRIMIR "x" FIM FIM FIM')
        self.assertEqual(context.exception.token, "FIM")

    def test_service_call_is_not_an_expression_for_repeat_count(self):
        with self.assertRaises(OrqSyntaxError) as context:
            parse('INICIO REPITA contar() VEZES IMPRIMIR "x" FIM FIM')
        self.assertEqual(context.exception.token, "LPAREN")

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
