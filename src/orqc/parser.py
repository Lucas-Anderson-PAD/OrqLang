"""Parser LALR(1) e depurador da AST da linguagem OrqLang."""

import argparse
from contextvars import ContextVar, Token as ContextToken
from dataclasses import fields, is_dataclass
from pathlib import Path
import sys
from typing import Any

import ply.yacc as yacc

from .ast_nodes import (
    BinOp,
    Bool,
    Id,
    Imprimir,
    Num,
    Programa,
    Repita,
    Se,
    ServicoCall,
    Str,
    UnaryOp,
    VarAssign,
)
from .errors import OrqError, OrqSyntaxError
from .lexer import build_lexer, find_column, tokens


_current_source = ContextVar("orqlang_parser_source", default="")
_parser = None


def p_programa(p):
    "programa : INICIO comandos FIM"
    p[0] = Programa(comandos=p[2])


def p_comandos_many(p):
    "comandos : comandos comando"
    p[0] = p[1] + [p[2]]


def p_comandos_one(p):
    "comandos : comando"
    p[0] = [p[1]]


def p_comando_var(p):
    "comando : VAR ID ASSIGN expr"
    p[0] = VarAssign(name=p[2], expr=p[4], line=p.lineno(1))


def p_comando_servico(p):
    "comando : SERVICO ID LPAREN argumentos_opt RPAREN saida_opt"
    p[0] = ServicoCall(
        name=p[2],
        args=p[4],
        out=p[6],
        line=p.lineno(1),
    )


def p_comando_imprimir(p):
    "comando : IMPRIMIR expr"
    p[0] = Imprimir(expr=p[2], line=p.lineno(1))


def p_comando_se(p):
    """comando : SE expr ENTAO comandos FIM
    | SE expr ENTAO comandos SENAO comandos FIM"""
    p[0] = Se(
        cond=p[2],
        then_body=p[4],
        else_body=p[6] if len(p) == 8 else None,
        line=p.lineno(1),
    )


def p_comando_repita(p):
    "comando : REPITA expr VEZES comandos FIM"
    p[0] = Repita(
        count=p[2],
        body=p[4],
        line=p.lineno(1),
    )


def p_argumentos_opt(p):
    """argumentos_opt : argumentos
    | empty"""
    p[0] = p[1] if p[1] is not None else []


def p_argumentos_many(p):
    "argumentos : argumentos COMMA expr"
    p[0] = p[1] + [p[3]]


def p_argumentos_one(p):
    "argumentos : expr"
    p[0] = [p[1]]


def p_saida_opt(p):
    """saida_opt : ARROW ID
    | empty"""
    p[0] = p[2] if len(p) == 3 else None


def p_expr(p):
    "expr : comparacao"
    p[0] = p[1]


def p_comparacao_binary(p):
    """comparacao : soma EQ soma
    | soma NE soma
    | soma LT soma
    | soma LE soma
    | soma GT soma
    | soma GE soma"""
    p[0] = BinOp(op=p[2], left=p[1], right=p[3])


def p_comparacao_soma(p):
    "comparacao : soma"
    p[0] = p[1]


def p_soma_binary(p):
    """soma : soma PLUS termo
    | soma MINUS termo"""
    p[0] = BinOp(op=p[2], left=p[1], right=p[3])


def p_soma_termo(p):
    "soma : termo"
    p[0] = p[1]


def p_termo_binary(p):
    """termo : termo TIMES unario
    | termo DIVIDE unario"""
    p[0] = BinOp(op=p[2], left=p[1], right=p[3])


def p_termo_unario(p):
    "termo : unario"
    p[0] = p[1]


def p_unario_minus(p):
    "unario : MINUS unario"
    p[0] = UnaryOp(op="-", operand=p[2])


def p_unario_atomo(p):
    "unario : atomo"
    p[0] = p[1]


def p_atomo_id(p):
    "atomo : ID"
    p[0] = Id(name=p[1])


def p_atomo_num(p):
    "atomo : NUM"
    p[0] = Num(value=p[1])


def p_atomo_str(p):
    "atomo : STR"
    p[0] = Str(value=p[1])


def p_atomo_true(p):
    "atomo : VERDADEIRO"
    p[0] = Bool(value=True)


def p_atomo_false(p):
    "atomo : FALSO"
    p[0] = Bool(value=False)


def p_atomo_parenthesized(p):
    "atomo : LPAREN expr RPAREN"
    p[0] = p[2]


def p_empty(p):
    "empty :"
    p[0] = None


def p_error(token):
    """Levanta um erro sintático no primeiro token inesperado."""
    source = _current_source.get()
    if token is None:
        raise OrqSyntaxError(
            "fim de arquivo inesperado (programa incompleto; falta FIM?)",
            line=source.count("\n") + 1,
        )

    lexdata = token.lexer.lexdata
    raise OrqSyntaxError(
        f"token inesperado {token.type} ({token.value!r})",
        line=token.lineno,
        column=find_column(lexdata, token.lexpos),
        token=token.type,
    )


def build_parser(debug=False, errorlog=None, debuglog=None):
    """Constrói um parser PLY sem gravar tabelas no repositório."""
    return yacc.yacc(
        module=sys.modules[__name__],
        start="programa",
        write_tables=False,
        debug=debug,
        errorlog=errorlog if errorlog is not None else yacc.NullLogger(),
        debuglog=debuglog,
    )


def parse(source: str) -> Programa:
    """Analisa a fonte OrqLang e devolve sua AST."""
    global _parser
    if _parser is None:
        _parser = build_parser()

    context: ContextToken = _current_source.set(source)
    try:
        return _parser.parse(source, lexer=build_lexer())
    finally:
        _current_source.reset(context)


def _is_inline_dataclass(value: Any) -> bool:
    return (
        is_dataclass(value)
        and not isinstance(value, type)
        and all(
            not is_dataclass(getattr(value, field.name))
            and not isinstance(getattr(value, field.name), list)
            for field in fields(value)
        )
    )


def _format_value(value: Any, indent: int) -> str:
    if _is_inline_dataclass(value):
        arguments = ", ".join(
            f"{field.name}={getattr(value, field.name)!r}"
            for field in fields(value)
        )
        return f"{type(value).__name__}({arguments})"
    if is_dataclass(value) and not isinstance(value, type):
        return dump_ast(value, indent)
    if isinstance(value, list):
        if not value:
            return "[]"
        contents = []
        for item in value:
            formatted = _format_value(item, indent + 2)
            if not _is_inline_dataclass(item) and is_dataclass(item):
                contents.append(formatted)
            else:
                contents.append(" " * (indent + 2) + formatted)
        joined = ",\n".join(contents)
        return f"[\n{joined}\n{' ' * indent}]"
    return repr(value)


def dump_ast(node: Any, indent: int = 0) -> str:
    """Formata recursivamente os nós da AST para depuração."""
    prefix = " " * indent
    if not is_dataclass(node) or isinstance(node, type):
        return prefix + repr(node)

    node_fields = fields(node)
    if not node_fields:
        return f"{prefix}{type(node).__name__}()"

    contents = []
    for field in node_fields:
        value = getattr(node, field.name)
        formatted = _format_value(value, indent + 2)
        if is_dataclass(value) and not _is_inline_dataclass(value):
            formatted = "\n" + _format_value(value, indent + 4)
        contents.append(" " * (indent + 2) + f"{field.name}=" + formatted)
    joined = ",\n".join(contents)
    return f"{prefix}{type(node).__name__}(\n{joined}\n{prefix})"


def main(argv=None):
    """Executa o parser para depuração pela linha de comando."""
    argument_parser = argparse.ArgumentParser(description="Exibe a AST de um arquivo OrqLang.")
    argument_parser.add_argument("arquivo")
    args = argument_parser.parse_args(argv)
    try:
        source = Path(args.arquivo).read_text(encoding="utf-8-sig")
        print(dump_ast(parse(source)))
    except OrqError as error:
        print(error.format(args.arquivo), file=sys.stderr)
        return 1
    except OSError as error:
        print(f"{args.arquivo}: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
