# SPEC 02 – AST e parser da gramática inicial

**Pré-requisitos:** SPEC 00 e 01 concluídas.
**Próxima spec:** 03 (gerador + CLI).
**Registro obrigatório:** `tasks/execucoes/02-ast-e-parser-base.md`.
**Peso na avaliação:** compõe os 30% de análise sintática.

## 1. Objetivo

Implementar o **parser LALR(1) com PLY (`ply.yacc`)** para a **gramática inicial obrigatória** do
enunciado (seção 3) e a **AST** correspondente. Nenhuma extensão (A–D) entra aqui; elas virão nas
specs 04–07 **acrescentando** regras (por isso a gramática abaixo já é estruturada para crescer).

Referências no material da disciplina:
- *Parsers Ascendentes*: LALR(1) é o método do Yacc/PLY; regras **recursivas à esquerda funcionam**
  (diferente do LL(1), onde seria preciso eliminar recursão à esquerda); a gramática **não pode ser
  ambígua**; “yacc -v” gera a tabela de estados (no PLY: `debug=True` → `parser.out`) para inspecionar conflitos.
- *Linguagens Livres de Contexto*: ambiguidade, árvore de análise sintática, BNF/EBNF.

## 2. Gramática inicial (do enunciado)

```
programa   ::= INICIO comandos FIM
comandos   ::= comando { comando }              (pelo menos 1 comando)
comando    ::= VAR ID = expr
             | SERVICO ID ( [ argumentos ] ) [ -> ID ]
             | IMPRIMIR expr
argumentos ::= expr { , expr }
expr       ::= ID | NUM | STR | VERDADEIRO | FALSO
```

### 2.1 Gramática BNF para o PLY (recomendada; qualquer equivalente **sem conflitos** serve)

```
programa        : INICIO comandos FIM
comandos        : comandos comando
                | comando
comando         : VAR ID ASSIGN expr
                | SERVICO ID LPAREN argumentos_opt RPAREN saida_opt
                | IMPRIMIR expr
argumentos_opt  : argumentos
                | empty
argumentos      : argumentos COMMA expr
                | expr
saida_opt       : ARROW ID
                | empty
expr            : atomo
atomo           : ID | NUM | STR | VERDADEIRO | FALSO
empty           :
```

Notas de projeto:
- `expr : atomo` é uma produção unitária **proposital**: a SPEC 04 vai inserir os níveis de precedência
  entre `expr` e `atomo` sem mexer nos comandos.
- `comandos` é recursiva à esquerda (permitido em LALR).
- Como **todo comando começa com palavra reservada** (`VAR`, `SERVICO`, `IMPRIMIR`) e nenhuma expressão
  começa com palavra reservada de comando, a ausência de delimitador entre comandos **não** gera
  ambiguidade. (“Espaços e quebras de linha não delimitam comandos; a gramática deve resolver a estrutura.”)
- Depois do `FIM` final **não pode haver mais tokens** (exceto comentários/espaços, que o lexer descarta).

## 3. AST (`src/orqc/ast_nodes.py`)

Use `@dataclass`. Todo nó de comando guarda `line: int` (linha do token inicial) para mensagens/depuração.

```python
@dataclass
class Programa:      comandos: list            # lista de comandos
@dataclass
class VarAssign:     name: str; expr: object; line: int
@dataclass
class ServicoCall:   name: str; args: list; out: Optional[str]; line: int   # out=None se não há "->"
@dataclass
class Imprimir:      expr: object; line: int
# expressões
@dataclass
class Num:           value: Union[int, float]
@dataclass
class Str:           value: str
@dataclass
class Bool:          value: bool
@dataclass
class Id:            name: str
```

(As specs seguintes acrescentam `BinOp`, `UnaryOp` (04), `Se` (05), `Repita` (06).)

Nomes **iguais** nos dois lados: `VAR x = 1` e a futura reatribuição geram o **mesmo** nó `VarAssign`
(o enunciado não distingue declaração de atualização).

## 4. API pública e comportamento

```python
# src/orqc/parser.py
def build_parser(): ...            # constrói o parser PLY (sem escrever arquivos de tabela)
def parse(source: str) -> Programa # levanta OrqLexError / OrqSyntaxError
def dump_ast(node, indent=0) -> str  # texto legível da árvore (para depuração)
```

- Construa o parser com `yacc.yacc(module=..., write_tables=False, debug=False, errorlog=yacc.NullLogger())`
  **para o uso normal** (não pode poluir o `stderr` com warnings de “token definido mas não usado” –
  esperados enquanto `PARALELO`, `SE`… ainda não têm regra). Não deve gerar `parser.out`/`parsetab.py` no repo.
- Reutilize o parser construído (cache em variável do módulo) mas passe **um lexer novo por chamada**:
  `parser.parse(source, lexer=build_lexer())`.
- Depuração: `PYTHONPATH=src python -m orqc.parser arquivo.orq` imprime `dump_ast(parse(...))`; erros no formato padrão e saída `1`.

### 4.1 Erros sintáticos (`p_error`)
- `p_error(tok)` **levanta** `OrqSyntaxError` — não faz recuperação.
- Se `tok is None` (fim da entrada): mensagem `fim de arquivo inesperado (programa incompleto; falta FIM?)`,
  linha = última linha do arquivo.
- Caso contrário: `token inesperado <TIPO> (<lexema>)` com **linha e coluna** do token. A coluna usa
  `find_column(lexdata, tok.lexpos)` (o `lexdata` está em `tok.lexer.lexdata`).
- *(Opcional, desejável)* acrescentar `; esperado: X, Y` calculando os tokens aceitáveis no estado atual
  (`parser.action[state]`). Se não fizer, tudo bem — o enunciado só exige linha e token quando possível.
- Erros léxicos levantados pelo lexer durante o parse **propagam** sem serem engolidos.

### 4.2 Conflitos
**A gramática deve ter 0 conflitos shift/reduce e 0 reduce/reduce.** Crie um teste automatizado que
constrói o parser com `debug=True` e um `errorlog`/`debuglog` capturando mensagens, e **falha se algum
log contiver “conflict”**. (Não use `parser.out` fixo no repo.)

## 5. Arquivos

- criar `src/orqc/ast_nodes.py`, `src/orqc/parser.py`
- criar `tests/test_parser.py`
- criar `tasks/execucoes/02-ast-e-parser-base.md`

## 6. Casos de teste (`tests/test_parser.py`)

### 6.1 Programas válidos (verificar a AST gerada)

| # | Programa | AST esperada (resumo) |
|---|---|---|
| 1 | `INICIO IMPRIMIR 1 FIM` | `Programa([Imprimir(Num(1))])` |
| 2 | `INICIO VAR x = "oi" FIM` | `[VarAssign('x', Str('oi'))]` |
| 3 | `INICIO VAR a = VERDADEIRO VAR b = FALSO VAR c = a FIM` | 3 `VarAssign` com `Bool(True)`, `Bool(False)`, `Id('a')` |
| 4 | `INICIO SERVICO f() FIM` | `ServicoCall('f', [], None)` |
| 5 | `INICIO SERVICO registrar_log("Inicio") FIM` | `args=[Str('Inicio')]`, `out=None` |
| 6 | `INICIO SERVICO buscar_usuario(1) -> nome FIM` | `out='nome'` |
| 7 | `INICIO SERVICO calcular_total(preco, 2, "x", 2.5) -> total FIM` | 4 args de tipos diferentes |
| 8 | `INICIO SERVICO f() -> r FIM` | zero args + saída |
| 9 | Programa em **uma única linha** com 3 comandos | 3 comandos (prova que não há delimitador) |
| 10 | Mesmo programa espalhado em várias linhas com linhas em branco e `# comentários` | AST idêntica à do #9 |
| 11 | Comentário depois do `FIM` final | válido |
| 12 | Exemplo da seção 7 do enunciado **sem** o `SE` (só VAR/SERVICO/IMPRIMIR) | válido |

### 6.2 Programas inválidos (todos devem levantar `OrqSyntaxError`; verifique linha e token)

| # | Entrada | Motivo |
|---|---|---|
| 1 | `INICIO IMPRIMIR 1` | falta `FIM` → fim de arquivo inesperado |
| 2 | `IMPRIMIR 1 FIM` | falta `INICIO` → token inesperado `IMPRIMIR` (linha 1) |
| 3 | `INICIO FIM` | `comandos` exige ≥ 1 comando (**seguir a gramática**; ver nota) |
| 4 | `INICIO VAR = 1 FIM` | falta ID: token inesperado `ASSIGN` |
| 5 | `INICIO VAR x 1 FIM` | falta `=` |
| 6 | `INICIO VAR x = FIM` | falta expressão: `FIM` inesperado |
| 7 | `INICIO SERVICO f( FIM` | parêntese sem fechar |
| 8 | `INICIO SERVICO f(1 FIM` | parêntese sem fechar |
| 9 | `INICIO SERVICO f(1,) FIM` | vírgula sobrando |
| 10 | `INICIO SERVICO f(1 2) FIM` | falta vírgula |
| 11 | `INICIO SERVICO f() -> FIM` | falta ID após `->` |
| 12 | `INICIO SERVICO f() -> 1 FIM` | `->` seguido de número |
| 13 | `INICIO SERVICO f -> x FIM` | falta `( )` |
| 14 | `INICIO SERVICO FIM` | falta o nome |
| 15 | `INICIO IMPRIMIR FIM` | `IMPRIMIR` sem expressão |
| 16 | `INICIO IMPRIMIR 1 FIM IMPRIMIR 2` | tokens depois do `FIM` final |
| 17 | `INICIO INICIO IMPRIMIR 1 FIM FIM` | `INICIO` aninhado |
| 18 | `INICIO PARALELO SERVICO f() -> a SERVICO g() -> b FIM FIM` | `PARALELO` ainda não suportado |
| 19 | (arquivo vazio) | fim de arquivo inesperado |
| 20 | `INICIO IMPRIMIR 1 @ FIM` | **erro léxico** (`OrqLexError`), não sintático |

> **Nota (#3):** o enunciado define `comandos ::= comando { comando }`, ou seja, ao menos um comando.
> Se algum exemplo do kit tiver `INICIO FIM` vazio válido, **pare e pergunte** (SPEC 00 deve ter checado).

### 6.3 Estrutura
- Teste de **conflitos** (seção 4.2): 0 conflitos.
- Duas chamadas seguidas a `parse` com programas diferentes não vazam estado (AST da 2ª independe da 1ª).

## 7. Critérios de aceite

- [ ] `PYTHONPATH=src python -m unittest tests.test_parser -v` passa (cole a saída em `tasks/execucoes/02-ast-e-parser-base.md`).
- [ ] Teste de conflitos: **0** shift/reduce e **0** reduce/reduce.
- [ ] Todos os exemplos do kit que usam **só** a gramática inicial (inventário da SPEC 00) fazem parse
      sem erro; os que usam extensões ainda não implementadas falham com `OrqSyntaxError` — **liste quais**
      (isso é esperado e vira checklist para as próximas specs).
- [ ] Nenhum arquivo `parser.out`/`parsetab.py` fica no repositório; nenhum warning no `stderr` em uso normal.
- [ ] Mensagens de erro trazem **linha** e **token**.
- [ ] `PYTHONPATH=src python -m orqc.parser OrqLang_Kit/exemplos/<x>.orq` imprime a árvore.
- [ ] `tasks/execucoes/02-ast-e-parser-base.md` criado.

## 8. Armadilhas conhecidas

- Esquecer `p_empty` ou ter docstrings de regras com `|` mal formatados (PLY lê a docstring da função).
- Usar `precedence = (...)` do PLY para “esconder” conflitos — **proibido** aqui; a gramática deve ser
  livre de conflitos por construção.
- Engolir o erro em `p_error` e continuar (`return` sem `raise`) ⇒ o PLY tenta recuperar e gera AST parcial.
- Perder a linha: em PLY pegue `p.lineno(1)` do **primeiro token** do comando (`VAR`, `SERVICO`, `IMPRIMIR`).
