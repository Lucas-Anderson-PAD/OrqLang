"""Geração de código Python a partir da AST OrqLang."""

from contextlib import contextmanager
import keyword
from typing import Iterator

from .ast_nodes import Bool, Expression, Id, Imprimir, Num, Programa, ServicoCall, Str, VarAssign


def py_name(name: str) -> str:
    """Evita identificadores Python inválidos ou conflitantes com builtins usados."""
    if keyword.iskeyword(name) or name in {"print", "range"}:
        return name + "_"
    return name


class CodeGenerator:
    """Emite Python visitando os nós da AST."""

    def __init__(self, source_name: str):
        self.indentation = 0
        safe_source_name = source_name.replace("\r", "\\r").replace("\n", "\\n")
        self.lines = [
            f"# Gerado por orqc a partir de {safe_source_name}",
            "from runtime.servicos import *",
        ]

    def emit(self, line: str) -> None:
        """Adiciona uma linha respeitando o nível atual de indentação."""
        self.lines.append("    " * self.indentation + line)

    @contextmanager
    def indent(self) -> Iterator[None]:
        """Aumenta a indentação dentro do bloco e sempre a restaura."""
        self.indentation += 1
        try:
            yield
        finally:
            self.indentation -= 1

    def visit(self, node: object) -> None:
        """Despacha um nó da AST para seu método de geração."""
        visitor = getattr(self, f"visit_{type(node).__name__}", None)
        if visitor is None:
            raise TypeError(f"nó da AST não suportado: {type(node).__name__}")
        visitor(node)

    def visit_Programa(self, node: Programa) -> None:
        for command in node.comandos:
            self.visit(command)

    def visit_VarAssign(self, node: VarAssign) -> None:
        self.emit(f"{py_name(node.name)} = {self.gen_expr(node.expr)}")

    def visit_ServicoCall(self, node: ServicoCall) -> None:
        arguments = ", ".join(self.gen_expr(argument) for argument in node.args)
        call = f"{py_name(node.name)}({arguments})"
        if node.out is not None:
            call = f"{py_name(node.out)} = {call}"
        self.emit(call)

    def visit_Imprimir(self, node: Imprimir) -> None:
        self.emit(f"print({self.gen_expr(node.expr)})")

    def gen_expr(self, node: Expression) -> str:
        """Gera a representação Python de uma expressão atômica."""
        if isinstance(node, Num):
            return repr(node.value)
        if isinstance(node, Str):
            return repr(node.value)
        if isinstance(node, Bool):
            return repr(node.value)
        if isinstance(node, Id):
            return py_name(node.name)
        raise TypeError(f"expressão da AST não suportada: {type(node).__name__}")


def generate(programa: Programa, source_name: str = "<entrada>") -> str:
    """Gera um arquivo Python determinístico para o programa informado."""
    generator = CodeGenerator(source_name)
    generator.visit(programa)
    return "\n".join(generator.lines) + "\n"
