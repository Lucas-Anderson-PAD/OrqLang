import ast
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class TestCLI(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name)
        self.source = self.root / "program.orq"
        self.source.write_text("INICIO IMPRIMIR 1 FIM", encoding="utf-8")

    def run_cli(self, *arguments):
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(REPOSITORY_ROOT / "src")
        return subprocess.run(
            [sys.executable, "-m", "orqc", *map(str, arguments)],
            cwd=self.root,
            check=False,
            capture_output=True,
            env=environment,
            text=True,
        )

    def test_default_output_path_is_created(self):
        result = self.run_cli(self.source)
        output = self.root / "out" / "program.py"

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Gerado:", result.stdout)
        self.assertTrue(output.is_file())
        ast.parse(output.read_text(encoding="utf-8"))

    def test_explicit_output_path_is_used(self):
        output = self.root / "custom" / "result.py"
        result = self.run_cli(self.source, "--output", output)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(output.is_file())
        ast.parse(output.read_text(encoding="utf-8"))
        self.assertIn(str(output), result.stdout)

    def test_tokens_mode_prints_tokens_without_creating_python(self):
        result = self.run_cli(self.source, "--tokens")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1:1  INICIO  'INICIO'", result.stdout)
        self.assertFalse((self.root / "out").exists())

    def test_ast_mode_prints_tree_without_creating_python(self):
        result = self.run_cli(self.source, "--ast")

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Programa(", result.stdout)
        self.assertFalse((self.root / "out").exists())

    def test_invalid_source_does_not_create_or_overwrite_output(self):
        output = self.root / "existing.py"
        output.write_text("keep this file", encoding="utf-8")
        cases = (
            ("INICIO IMPRIMIR @ FIM", "Erro léxico"),
            ("INICIO\nIMPRIMIR 1", "Erro sintático"),
        )
        for source, error_message in cases:
            with self.subTest(error=error_message):
                self.source.write_text(source, encoding="utf-8")
                result = self.run_cli(self.source)

                self.assertEqual(result.returncode, 1)
                self.assertIn(error_message, result.stderr)
                self.assertIn("linha", result.stderr)
                self.assertFalse((self.root / "out" / "program.py").exists())

                result = self.run_cli(self.source, "-o", output)

                self.assertEqual(result.returncode, 1)
                self.assertIn(error_message, result.stderr)
                self.assertIn("linha", result.stderr)
                self.assertEqual(output.read_text(encoding="utf-8"), "keep this file")

    def test_delivery_invalid_program_is_rejected(self):
        invalid_source = REPOSITORY_ROOT / "tests" / "orq" / "invalid" / "programa_invalido.orq"

        result = self.run_cli(invalid_source)

        self.assertEqual(result.returncode, 1)
        self.assertIn("Erro sintático", result.stderr)
        self.assertIn("token inesperado IMPRIMIR", result.stderr)
        self.assertFalse((self.root / "out" / "programa_invalido.py").exists())

    def test_missing_input_returns_usage_error(self):
        result = self.run_cli(self.root / "missing.orq")

        self.assertEqual(result.returncode, 2)
        self.assertIn("missing.orq", result.stderr)

    def test_mutually_exclusive_modes_return_usage_error(self):
        result = self.run_cli(self.source, "--tokens", "--ast")

        self.assertEqual(result.returncode, 2)

    def test_run_uses_requested_kit_root_and_returns_program_output(self):
        kit_root = self.root / "kit"
        runtime = kit_root / "runtime"
        runtime.mkdir(parents=True)
        (runtime / "__init__.py").write_text("", encoding="utf-8")
        (runtime / "servicos.py").write_text(
            "def dobro(value):\n    return value * 2\n",
            encoding="utf-8",
        )
        self.source.write_text(
            "INICIO SERVICO dobro(3) -> resultado IMPRIMIR resultado FIM",
            encoding="utf-8",
        )

        result = self.run_cli(
            self.source,
            "--run",
            "--kit-root",
            kit_root,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "6\n")
        output = self.root / "out" / "program.py"
        self.assertTrue(output.is_file())
        ast.parse(output.read_text(encoding="utf-8"))

    def test_stdin_source_can_be_compiled_and_run(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "orqc",
                "-",
                "--run",
                "--kit-root",
                REPOSITORY_ROOT / "OrqLang_Kit",
            ],
            cwd=self.root,
            check=False,
            capture_output=True,
            env={
                **os.environ,
                "PYTHONPATH": str(REPOSITORY_ROOT / "src"),
            },
            input="INICIO IMPRIMIR 3 FIM",
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "3\n")
        output = self.root / "out" / "stdin.py"
        self.assertTrue(output.is_file())
        ast.parse(output.read_text(encoding="utf-8"))

    def test_bom_and_crlf_input_are_supported(self):
        self.source.write_bytes(b"\xef\xbb\xbfINICIO\r\nIMPRIMIR 1\r\nFIM\r\n")

        result = self.run_cli(self.source)

        self.assertEqual(result.returncode, 0, result.stderr)
        output = self.root / "out" / "program.py"
        self.assertTrue(output.is_file())
        ast.parse(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
