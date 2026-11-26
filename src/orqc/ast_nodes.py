"""Nós da árvore sintática abstrata da linguagem OrqLang."""

from dataclasses import dataclass
from typing import List, Optional, Union


@dataclass
class Num:
    """Literal numérico."""

    value: Union[int, float]


@dataclass
class Str:
    """Literal de texto."""

    value: str


@dataclass
class Bool:
    """Literal booleano."""

    value: bool


@dataclass
class Id:
    """Referência a um identificador."""

    name: str


@dataclass
class BinOp:
    """Operação binária de uma expressão."""

    op: str
    left: "Expression"
    right: "Expression"


@dataclass
class UnaryOp:
    """Operação unária de uma expressão."""

    op: str
    operand: "Expression"


Expression = Union[Num, Str, Bool, Id, BinOp, UnaryOp]


@dataclass
class VarAssign:
    """Atribuição ou reatribuição de uma variável."""

    name: str
    expr: Expression
    line: int


@dataclass
class ServicoCall:
    """Chamada de serviço com retorno opcional."""

    name: str
    args: List[Expression]
    out: Optional[str]
    line: int


@dataclass
class Imprimir:
    """Comando de impressão."""

    expr: Expression
    line: int


@dataclass
class Se:
    """Comando condicional com ramo alternativo opcional."""

    cond: Expression
    then_body: List["Command"]
    else_body: Optional[List["Command"]]
    line: int


@dataclass
class Repita:
    """Comando de repetição com quantidade fixa de iterações."""

    count: Expression
    body: List["Command"]
    line: int


Command = Union[VarAssign, ServicoCall, Imprimir, Se, Repita]


@dataclass
class Programa:
    """Programa OrqLang contendo comandos."""

    comandos: List[Command]
