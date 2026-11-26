import ast
from contextlib import redirect_stdout
import io
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
import unittest
from unittest.mock import patch

from orqc.codegen import generate
from orqc.errors import OrqLexError, OrqSyntaxError
from orqc.parser import parse


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class TestReassignment(unittest.TestCase):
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

    def compile_with_cli(self, source, output):
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(REPOSITORY_ROOT / "src")
        return subprocess.run(
            [
                sys.executable,
                "-m",
                "orqc",
                str(source),
                "--output",
                str(output),
            ],
            cwd=REPOSITORY_ROOT,
            env=environment,
            check=False,
            capture_output=True,
            text=True,
        )

    def test_assignment_can_reassign_and_change_type(self):
        cases = (
            ("VAR x = 1 VAR x = 2 IMPRIMIR x", "2\n"),
            (
                "VAR x = 1 VAR x = x + 1 VAR x = x * 10 IMPRIMIR x",
                "20\n",
            ),
            ('VAR x = 1 VAR x = "a" IMPRIMIR x', "a\n"),
            ("VAR a = 2 VAR a = -(a + 1) * a IMPRIMIR a", "-6\n"),
        )
        for body, expected in cases:
            with self.subTest(body=body):
                _, output = self.run_program(f"INICIO {body} FIM")
                self.assertEqual(output, expected)

    def test_reassignment_accumulates_inside_repeat(self):
        _, output = self.run_program(
            "INICIO VAR soma = 0 REPITA 5 VEZES "
            "VAR soma = soma + 2 FIM IMPRIMIR soma FIM"
        )
        self.assertEqual(output, "10\n")

    def test_reassignment_inside_conditional_in_repeat(self):
        _, output = self.run_program(
            "INICIO VAR c = 0 REPITA 6 VEZES "
            "SE c < 3 ENTAO VAR c = c + 1 FIM FIM "
            "IMPRIMIR c FIM"
        )
        self.assertEqual(output, "3\n")

    def test_fibonacci_reassignment(self):
        source = """INICIO
VAR a = 0
VAR b = 1
REPITA 7 VEZES
    VAR t = a + b
    VAR a = b
    VAR b = t
FIM
IMPRIMIR a
FIM"""
        _, output = self.run_program(source)
        self.assertEqual(output, "13\n")

    def test_service_output_can_reassign_existing_variable(self):
        _, output = self.run_program(
            "INICIO VAR x = 5 SERVICO dobro(x) -> x IMPRIMIR x FIM",
            {"dobro": lambda value: value * 2},
        )
        self.assertEqual(output, "10\n")

    def test_variables_created_in_blocks_remain_visible(self):
        _, output = self.run_program(
            'INICIO SE VERDADEIRO ENTAO VAR y = 7 FIM '
            'REPITA 1 VEZES VAR z = 9 FIM '
            'IMPRIMIR y IMPRIMIR z FIM'
        )
        self.assertEqual(output, "7\n9\n")

    def test_assignments_in_both_conditional_branches(self):
        source = (
            "INICIO VAR value = 0 "
            "SE condition ENTAO VAR value = 1 "
            "SENAO VAR value = 2 FIM IMPRIMIR value FIM"
        )
        for condition, expected in (("VERDADEIRO", "1\n"), ("FALSO", "2\n")):
            with self.subTest(condition=condition):
                _, output = self.run_program(
                    source.replace("condition", condition)
                )
                self.assertEqual(output, expected)

    def test_reassignment_in_nested_repeats(self):
        _, output = self.run_program(
            "INICIO VAR result = 0 REPITA 2 VEZES "
            "REPITA 3 VEZES VAR result = result + 1 FIM "
            "FIM IMPRIMIR result FIM"
        )
        self.assertEqual(output, "6\n")

    def test_undefined_variables_are_not_semantically_rejected(self):
        with TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            runtime = temporary_root / "runtime"
            runtime.mkdir()
            (runtime / "__init__.py").write_text("", encoding="utf-8")
            (runtime / "servicos.py").write_text("", encoding="utf-8")

            for name, source in (
                ("read_before_assignment", "INICIO VAR x = x + 1 FIM"),
                ("print_undefined", "INICIO IMPRIMIR y FIM"),
            ):
                with self.subTest(name=name):
                    source_path = temporary_root / f"{name}.orq"
                    output_path = temporary_root / f"{name}.py"
                    source_path.write_text(source, encoding="utf-8")
                    compiled = self.compile_with_cli(source_path, output_path)

                    self.assertEqual(compiled.returncode, 0, compiled.stderr)
                    self.assertEqual(compiled.stderr, "")
                    code = output_path.read_text(encoding="utf-8")
                    ast.parse(code)
                    if name == "read_before_assignment":
                        self.assertIn("x = x + 1", code)
                    else:
                        self.assertIn("print(y)", code)

                    environment = os.environ.copy()
                    environment["PYTHONPATH"] = str(temporary_root)
                    executed = subprocess.run(
                        [sys.executable, str(output_path)],
                        cwd=temporary_root,
                        env=environment,
                        check=False,
                        capture_output=True,
                        text=True,
                    )
                    self.assertNotEqual(executed.returncode, 0)
                    self.assertIn("NameError", executed.stderr)

    def test_repeated_assignments_compile_without_diagnostics(self):
        with TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            source_path = temporary_root / "repeated.orq"
            output_path = temporary_root / "repeated.py"
            source_path.write_text(
                "INICIO VAR x = 1 VAR x = 2 IMPRIMIR x FIM",
                encoding="utf-8",
            )
            result = self.compile_with_cli(source_path, output_path)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")

    def test_valid_program_fixtures_match_expected_output(self):
        fixture_root = REPOSITORY_ROOT / "tests" / "orq" / "valid"
        for name in (
            "reatribuicao_contador",
            "reatribuicao_acumulador",
            "reatribuicao_fibonacci",
        ):
            with self.subTest(name=name):
                source = (fixture_root / f"{name}.orq").read_text(encoding="utf-8")
                expected = (fixture_root / f"{name}.esperado.txt").read_text(
                    encoding="utf-8"
                )
                _, output = self.run_program(source)
                self.assertEqual(output, expected)

    def test_invalid_assignments_are_rejected_with_lexer_or_parser_errors(self):
        syntax_cases = (
            ("INICIO VAR = 3 FIM", "ASSIGN"),
            ("INICIO VAR 3 = 3 FIM", "NUM"),
            ("INICIO VAR x = FIM", "FIM"),
            ("INICIO VAR VAR = 1 FIM", "VAR"),
            ("INICIO VAR SE = 1 FIM", "SE"),
            ("INICIO VAR x == 3 FIM", "EQ"),
        )
        for source, token in syntax_cases:
            with self.subTest(source=source):
                with self.assertRaises(OrqSyntaxError) as context:
                    parse(source)
                self.assertEqual(context.exception.line, 1)
                self.assertEqual(context.exception.token, token)

        with self.assertRaises(OrqLexError) as context:
            parse("INICIO VAR x := 3 FIM")
        self.assertEqual(context.exception.line, 1)
        self.assertEqual(context.exception.token, ":")

    def test_parser_and_generator_do_not_distinguish_reassignment(self):
        first = parse("INICIO VAR x = 1 FIM")
        second = parse("INICIO VAR x = x + 1 FIM")
        first_command = first.comandos[0]
        second_command = second.comandos[0]

        self.assertEqual(type(first_command), type(second_command))
        self.assertEqual(generate(first).splitlines()[-1], "x = 1")
        self.assertEqual(generate(second).splitlines()[-1], "x = x + 1")


if __name__ == "__main__":
    unittest.main()
