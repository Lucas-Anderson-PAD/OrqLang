import ast
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from orqc.codegen import generate
from orqc.parser import parse


class TestCodegen(unittest.TestCase):
    def assert_generated(self, source, expected_lines):
        code = generate(parse(source))
        ast.parse(code)
        lines = code.splitlines()
        self.assertEqual(lines[0], "# Gerado por orqc a partir de <entrada>")
        self.assertEqual(lines[1], "from runtime.servicos import *")
        self.assertEqual(lines[2:], expected_lines)
        return code

    def test_literals_and_identifiers(self):
        cases = (
            ("VAR x = 10", ["x = 10"]),
            ("VAR x = 2.5", ["x = 2.5"]),
            ("VAR x = 007", ["x = 7"]),
            ('VAR s = "Ana"', ["s = 'Ana'"]),
            ("VAR s = \"a'b\"", ["s = " + repr("a'b")]),
            ('VAR s = "ç # ã"', ["s = " + repr("ç # ã")]),
            ("VAR b = VERDADEIRO", ["b = True"]),
            ("VAR c = FALSO", ["c = False"]),
            ("VAR y = x", ["y = x"]),
            ("IMPRIMIR x", ["print(x)"]),
            ('IMPRIMIR "oi"', ["print('oi')"]),
        )
        for command, expected in cases:
            with self.subTest(command=command):
                self.assert_generated(f"INICIO {command} FIM", expected)

    def test_service_calls_and_returns(self):
        cases = (
            ("SERVICO f()", ["f()"]),
            (
                'SERVICO f(1, "a", x, VERDADEIRO)',
                ["f(1, 'a', x, True)"],
            ),
            ("SERVICO f(x) -> r", ["r = f(x)"]),
            ("SERVICO f() -> r", ["r = f()"]),
            (
                "SERVICO qualquer_nome_inventado(1)",
                ["qualquer_nome_inventado(1)"],
            ),
        )
        for command, expected in cases:
            with self.subTest(command=command):
                self.assert_generated(f"INICIO {command} FIM", expected)

    def test_python_name_collisions_are_escaped_uniformly(self):
        self.assert_generated(
            "INICIO VAR class = 1 VAR print = 2 "
            "SERVICO class(print) -> range IMPRIMIR class IMPRIMIR print "
            "IMPRIMIR range FIM",
            [
                "class_ = 1",
                "print_ = 2",
                "range_ = class_(print_)",
                "print(class_)",
                "print(print_)",
                "print(range_)",
            ],
        )

    def test_generation_is_deterministic(self):
        program = parse("INICIO VAR x = 1 IMPRIMIR x FIM")
        first = generate(program, "sample.orq")
        second = generate(program, "sample.orq")
        self.assertEqual(first, second)
        ast.parse(first)

    def test_generated_program_runs_with_fake_services_in_order(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            runtime = root / "runtime"
            runtime.mkdir()
            (runtime / "__init__.py").write_text("", encoding="utf-8")
            (runtime / "servicos.py").write_text(
                "def dobro(value):\n"
                "    return value * 2\n\n"
                "def log(message):\n"
                "    print('LOG:' + message)\n"
                "    return 99\n",
                encoding="utf-8",
            )
            program_path = root / "generated.py"
            code = generate(
                parse(
                    'INICIO VAR x = 3 SERVICO dobro(x) -> resultado '
                    'SERVICO log("ignorado") IMPRIMIR resultado FIM'
                )
            )
            ast.parse(code)
            program_path.write_text(code, encoding="utf-8")
            environment = os.environ.copy()
            environment["PYTHONPATH"] = str(root)
            result = subprocess.run(
                [sys.executable, str(program_path)],
                check=False,
                capture_output=True,
                env=environment,
                text=True,
            )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "LOG:ignorado\n6\n")


if __name__ == "__main__":
    unittest.main()
