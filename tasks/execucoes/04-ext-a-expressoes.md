# Tarefa 04 – Extensão A: expressões

- **Spec:** `tasks/04-ext-a-expressoes.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo

Substituída a regra atômica de expressão por níveis LALR de comparação, soma, termo, unário e átomo.
A AST agora representa operações binárias e unárias, e o gerador Python preserva a estrutura das
expressões com parênteses mínimos, inclusive para comparações aninhadas.
Adicionados testes executáveis de valores, operadores, agrupamento, chamadas com argumentos
expressivos e entradas inválidas.

## Arquivos criados

- `tests/test_expressions.py` – testes de execução e texto para expressões, forma da AST e erros.
- `tasks/execucoes/04-ext-a-expressoes.md` – este relatório.

## Arquivos modificados

- `src/orqc/ast_nodes.py` – adiciona `BinOp` e `UnaryOp` e os inclui em `Expression`.
- `src/orqc/parser.py` – substitui `expr : atomo` pela gramática por níveis de precedência.
- `src/orqc/codegen.py` – gera expressões com precedência mínima, preservando a árvore.

## Decisões tomadas

- A gramática usa recursão à esquerda para associatividade à esquerda em soma e multiplicação,
  e aceita no máximo uma comparação por `comparacao`. Parênteses permitem uma comparação interna
  agrupada sem criar nó adicional na AST.
- `MINUS unario` aceita sinais negativos repetidos, incluindo `- - 4`, conforme permitido pela spec.
  Não foi criada regra para `PLUS` unário.
- O gerador usa os níveis da tabela abaixo e solicita precedência maior ao gerar o operando direito
  de operadores associativos à esquerda; assim estruturas como `a - (b - c)` e `a / (b / c)` não
  perdem o agrupamento.
- O lexer não foi modificado: já fornecia todos os tokens de operadores necessários.
- Não foi declarada a diretiva `precedence`; os níveis estão codificados nos não-terminais.

## Tabela de precedência final

| Nível | Operadores | Associatividade / forma |
|---|---|---|
| 1 (menor) | `==`, `!=`, `<`, `<=`, `>`, `>=` | Uma comparação por expressão; comparação encadeada não aceita |
| 2 | `+`, `-` binário | Esquerda |
| 3 | `*`, `/` | Esquerda |
| 4 | `-` unário | Prefixo |
| 5 (maior) | valores, identificadores, `(expr)` | — |

## Gramática final de `expr`

```text
expr        : comparacao
comparacao  : soma
            | soma EQ soma
            | soma NE soma
            | soma LT soma
            | soma LE soma
            | soma GT soma
            | soma GE soma
soma        : soma PLUS termo
            | soma MINUS termo
            | termo
termo       : termo TIMES unario
            | termo DIVIDE unario
            | unario
unario      : MINUS unario
            | atomo
atomo       : ID
            | NUM
            | STR
            | VERDADEIRO
            | FALSO
            | LPAREN expr RPAREN
```

## Como testar

Comandos executados na raiz do repositório, exceto os testes do kit, executados dentro de
`OrqLang_Kit/`:

```text
$ PYTHONPATH=src python -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 43 tests in 1.915s

OK

$ python tests/run_kit_examples.py
STATUS       | EXEMPLO                        | DETALHE
----------------------------------------------------------------------------------
PASS         | 01_basico.orq                  |
UNSUPPORTED  | 02_loja.orq                    | /workspaces/OrqLang/OrqLang_Kit/exemplos/02_loja.orq: Erro sintático (linha 7, coluna 1): token inesperado SE ('SE')
UNSUPPORTED  | 03_monitoramento.orq           | /workspaces/OrqLang/OrqLang_Kit/exemplos/03_monitoramento.orq: Erro sintático (linha 5, coluna 1): token inesperado SE ('SE')
UNSUPPORTED  | 04_repeticao.orq               | /workspaces/OrqLang/OrqLang_Kit/exemplos/04_repeticao.orq: Erro sintático (linha 3, coluna 1): token inesperado REPITA ('REPITA')
PASS         | 05_dados.orq                   |
UNSUPPORTED  | 06_paralelo_bonus.orq          | /workspaces/OrqLang/OrqLang_Kit/exemplos/06_paralelo_bonus.orq: Erro sintático (linha 2, coluna 1): token inesperado PARALELO ('PARALELO')
PASS         | 07_sem_retorno.orq             |

$ cd OrqLang_Kit && python -m unittest discover -s testes -p 'test_*.py' -q
----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

Compatibilidade sintática Python 3.8:

```text
$ python - <<'PY'
import ast
from pathlib import Path
paths = [Path('src/orqc/ast_nodes.py'), Path('src/orqc/parser.py'), Path('src/orqc/codegen.py'), Path('tests/test_expressions.py')]
for path in paths:
    ast.parse(path.read_text(encoding='utf-8'), filename=str(path), feature_version=(3, 8))
print('Python 3.8 syntax: 4 files OK')
PY
Python 3.8 syntax: 4 files OK
```

## Resultado dos testes

- Casos válidos de expressão da tabela 7.1: **27/27 PASS**, cada código gerado foi validado com
  `ast.parse` e executado para comparar stdout.
- Casos marcados com ★: **4/4 PASS** também na comparação do texto gerado.
- Expressões em atribuições, impressão e argumentos de serviço: **PASS**.
- Casos inválidos: **18/18 PASS**, todos lançam `OrqSyntaxError` com linha e token inesperado.
- Associatividade da AST e agrupamento à direita: **PASS**.
- Conflitos shift/reduce ou reduce/reduce: **0** no teste existente do parser.
- Suíte de regressão do compilador: **43/43 PASS**.
- Testes fornecidos pelo professor: **4/4 PASS**.
- Runner do kit: **3 PASS**, **4 UNSUPPORTED**, **0 FAIL**, **0 ERRO**.
- Os exemplos do kit que permanecem UNSUPPORTED usam `SE`, `REPITA` ou `PARALELO`; não há nesta
  etapa exemplo anteriormente não suportado apenas por expressão que passe a PASS.
- Sintaxe Python 3.8 nos quatro arquivos Python modificados/criados: **PASS**.

## Divergências, dúvidas e pendências

- Nenhum exemplo do kit usa operadores `**`, `%`, `//`, `+` unário ou comparações encadeadas válidas.
- As extensões `SE`, `REPITA` e `PARALELO` continuam fora do escopo desta spec.
- Nenhum arquivo do professor foi alterado.

## Mensagem de commit sugerida

`feat(parser): adicionar expressões aritméticas e comparações`
