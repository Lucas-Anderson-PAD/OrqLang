"""Executa os exemplos do kit do professor contra suas saídas esperadas."""

import os
from pathlib import Path
import subprocess
import sys
from typing import Tuple


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
KIT_ROOT = REPOSITORY_ROOT / "OrqLang_Kit"


def _normalized_lines(text: str):
    lines = [line.rstrip() for line in text.replace("\r", "").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def _read_expected_output(path: Path) -> str:
    expected = path.read_text(encoding="utf-8-sig")
    if "\n" not in expected and "\\n" in expected:
        expected = expected.replace("\\n", "\n")
    return expected


def _run_example(example: Path, output_root: Path) -> Tuple[str, str]:
    expected_path = KIT_ROOT / "testes" / f"{example.stem}.esperado.txt"
    if not expected_path.is_file():
        return "ERRO", f"saída esperada não encontrada: {expected_path.name}"

    output_path = output_root / f"{example.stem}.py"
    compile_environment = os.environ.copy()
    compile_environment["PYTHONPATH"] = str(REPOSITORY_ROOT / "src")
    try:
        compiled = subprocess.run(
            [
                sys.executable,
                "-m",
                "orqc",
                str(example),
                "--output",
                str(output_path),
            ],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            env=compile_environment,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        return "ERRO", "tempo limite excedido ao transpilar"

    if compiled.returncode != 0:
        if "Erro sintático" in compiled.stderr:
            return "UNSUPPORTED", compiled.stderr.strip()
        return "ERRO", (compiled.stderr or compiled.stdout).strip()

    run_environment = os.environ.copy()
    run_environment["PYTHONPATH"] = str(KIT_ROOT)
    try:
        executed = subprocess.run(
            [sys.executable, str(output_path)],
            cwd=REPOSITORY_ROOT,
            check=False,
            capture_output=True,
            env=run_environment,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        return "ERRO", "tempo limite excedido ao executar"

    if executed.returncode != 0:
        detail = executed.stderr.strip() or f"código de saída {executed.returncode}"
        return "ERRO", detail

    expected = _read_expected_output(expected_path)
    if _normalized_lines(executed.stdout) != _normalized_lines(expected):
        return "FAIL", "stdout diferente da saída esperada"
    return "PASS", ""


def main() -> int:
    """Transpila e compara todos os exemplos .orq fornecidos pelo professor."""
    examples = sorted((KIT_ROOT / "exemplos").glob("*.orq"))
    output_root = REPOSITORY_ROOT / "out" / "kit"
    output_root.mkdir(parents=True, exist_ok=True)

    results = []
    for example in examples:
        status, detail = _run_example(example, output_root)
        results.append((status, example.name, detail))

    print(f"{'STATUS':<12} | {'EXEMPLO':<30} | DETALHE")
    print("-" * 82)
    for status, name, detail in results:
        print(f"{status:<12} | {name:<30} | {detail}")

    failures = sum(status in {"FAIL", "ERRO"} for status, _, _ in results)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
