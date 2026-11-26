"""Analisador léxico da linguagem OrqLang."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import List

import ply.lex as lex

from .errors import OrqLexError


reserved = {
    word: word
    for word in (
        "INICIO",
        "FIM",
        "VAR",
        "SERVICO",
        "IMPRIMIR",
        "VERDADEIRO",
        "FALSO",
        "SE",
        "ENTAO",
        "SENAO",
        "REPITA",
        "VEZES",
        "PARALELO",
    )
}

tokens = (
    "ID",
    "NUM",
    "STR",
    "ASSIGN",
    "EQ",
    "NE",
    "LT",
    "LE",
    "GT",
    "GE",
    "ARROW",
    "PLUS",
    "MINUS",
    "TIMES",
    "DIVIDE",
    "LPAREN",
    "RPAREN",
    "COMMA",
) + tuple(reserved.values())

t_EQ = r"=="
t_NE = r"!="
t_LE = r"<="
t_GE = r">="
t_ARROW = r"->"
t_ASSIGN = r"="
t_LT = r"<"
t_GT = r">"
t_PLUS = r"\+"
t_MINUS = r"-"
t_TIMES = r"\*"
t_DIVIDE = r"/"
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_COMMA = r","

t_ignore = " \t\r"
t_ignore_COMMENT = r"\#[^\n]*"


@dataclass(frozen=True)
class Token:
    """Token com posição de origem."""

    type: str
    value: object
    line: int
    column: int


def t_STR(t):
    r'"[^"\n]*"'
    t.value = t.value[1:-1]
    return t


def t_NUM(t):
    r"[0-9]+\.[0-9]+"
    t.value = float(t.value)
    return t


def t_INT(t):
    r"[0-9]+"
    t.type = "NUM"
    t.value = int(t.value)
    return t


def t_ID(t):
    r"[A-Za-z_][A-Za-z0-9_]*"
    t.type = reserved.get(t.value, "ID")
    return t


def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


def t_error(t):
    column = find_column(t.lexer.lexdata, t.lexpos)
    if t.value[0] == '"':
        message = "string não terminada"
    else:
        message = f"caractere ilegal {t.value[0]!r}"
    raise OrqLexError(
        message,
        line=t.lineno,
        column=column,
        token=t.value[0],
    )


def find_column(source: str, lexpos: int) -> int:
    """Retorna a coluna, começando em 1, de uma posição na fonte."""
    last_newline = source.rfind("\n", 0, lexpos)
    return lexpos - last_newline


def build_lexer():
    """Cria um lexer PLY novo, com a contagem de linhas reiniciada."""
    lexer = lex.lex()
    lexer.lineno = 1
    return lexer


def tokenize(source: str) -> List[Token]:
    """Tokeniza a fonte e devolve tokens com linha e coluna."""
    lexer = build_lexer()
    lexer.input(source)
    result = []
    while True:
        token = lexer.token()
        if token is None:
            break
        result.append(
            Token(
                type=token.type,
                value=token.value,
                line=token.lineno,
                column=find_column(source, token.lexpos),
            )
        )
    return result


def main(argv=None):
    """Executa o lexer para depuração pela linha de comando."""
    parser = argparse.ArgumentParser(description="Exibe os tokens de um arquivo OrqLang.")
    parser.add_argument("arquivo")
    args = parser.parse_args(argv)
    try:
        source = Path(args.arquivo).read_text(encoding="utf-8-sig")
        for token in tokenize(source):
            print(f"{token.line}:{token.column}  {token.type}  {token.value!r}")
    except OrqLexError as error:
        print(error.format(args.arquivo), file=sys.stderr)
        return 1
    except OSError as error:
        print(f"{args.arquivo}: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
