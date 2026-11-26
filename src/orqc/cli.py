"""Interface de linha de comando do compilador OrqLang."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

from .codegen import generate
from .errors import OrqError
from .lexer import tokenize
from .parser import dump_ast, parse


def _build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="orqc",
        description="Transpila programas OrqLang para Python.",
    )
    parser.add_argument(
        "input",
        help="arquivo de entrada .orq ou '-' para ler da entrada padrão",
    )
    parser.add_argument("-o", "--output", help="caminho do arquivo Python gerado")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--tokens", action="store_true", help="exibe os tokens e encerra")
    modes.add_argument("--ast", action="store_true", help="exibe a AST e encerra")
    parser.add_argument("--run", action="store_true", help="executa o Python gerado")
    parser.add_argument(
        "--kit-root",
        default=".",
        help="diretório que contém runtime/ (padrão: diretório atual)",
    )
    return parser


def main(argv=None) -> int:
    """Executa a CLI do compilador e devolve o código de saída."""
    parser = _build_argument_parser()
    args = parser.parse_args(argv)
    input_path = Path(args.input)
    reading_stdin = args.input == "-"

    try:
        source = sys.stdin.read() if reading_stdin else input_path.read_text(encoding="utf-8-sig")
        if args.tokens:
            for token in tokenize(source):
                print(f"{token.line}:{token.column}  {token.type}  {token.value!r}")
            return 0
        if args.ast:
            print(dump_ast(parse(source)))
            return 0

        code = generate(parse(source), source_name="<stdin>" if reading_stdin else args.input)
        output_path = (
            Path(args.output)
            if args.output is not None
            else Path("out") / f"{'stdin' if reading_stdin else input_path.stem}.py"
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(code, encoding="utf-8")

        if not args.run:
            print(f"Gerado: {output_path}")
            return 0

        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(Path(args.kit_root).resolve())
        result = subprocess.run(
            [sys.executable, str(output_path)],
            check=False,
            env=environment,
        )
        return result.returncode
    except OrqError as error:
        print(error.format(args.input), file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as error:
        print(f"{args.input}: {error}", file=sys.stderr)
        return 2
