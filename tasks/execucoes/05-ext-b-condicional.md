# Tarefa 05 – Extensão B: condicional

- **Spec:** `tasks/05-ext-b-condicional.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo

Implementado `SE ... ENTAO ... [SENAO ...] FIM` com blocos aninháveis, condição seguindo a regra
de verdade do Python e geração de `if/else` com indentação. O `SENAO` é associado ao `SE` mais
próximo ainda aberto. Criados testes de execução, casos inválidos e o programa de exemplo completo,
validado com o runtime real do kit.

## Arquivos criados

- `tests/test_conditional.py` – testes de condições, ramos, aninhamento, escopo, AST e erros.
- `tests/orq/valid/exemplo_enunciado.orq` – exemplo completo de cálculo de total e desconto.
- `tests/orq/valid/exemplo_enunciado.esperado.txt` – saída esperada `180.0`.
- `tasks/execucoes/05-ext-b-condicional.md` – este relatório.

## Arquivos modificados

- `src/orqc/ast_nodes.py` – adiciona o nó `Se` e o inclui no tipo `Command`.
- `src/orqc/parser.py` – adiciona as produções condicionais à gramática.
- `src/orqc/codegen.py` – gera ramos condicionais com indentação cumulativa.

## Decisões tomadas

- O parser cria um `Se` com `else_body=None` quando não há `SENAO`; nos demais casos, registra
  separadamente a condição e as listas de comandos dos dois ramos.
- A gramática usa as produções fechadas por `FIM`, sem diretiva `precedence`. O marcador `SENAO`
  fica associado ao `SE` interno ainda aberto, e o teste de conflitos confirma zero conflitos.
- A condição é emitida diretamente como `if <expr>:`; não é comparada com `True`, preservando a
  verdade Python para números, strings, booleanos e retornos de serviços.
- O exemplo usa `SERVICO aplicar_desconto(total, 10) -> final`, forma da linguagem para atribuir
  retorno de chamada de serviço. O Python gerado corresponde ao exemplo do enunciado.
- Variáveis atribuídas dentro de blocos permanecem acessíveis após o condicional, conforme o escopo
  de bloco do Python.
- O lexer não precisou ser alterado. O kit do professor permaneceu intacto.

## Como testar

Comandos executados na raiz do repositório, exceto os testes do kit, executados dentro de
`OrqLang_Kit/`:

```text
$ PYTHONPATH=src python -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 53 tests in 2.535s

OK

$ python tests/run_kit_examples.py
STATUS       | EXEMPLO                        | DETALHE
----------------------------------------------------------------------------------
PASS         | 01_basico.orq                  |
PASS         | 02_loja.orq                    |
PASS         | 03_monitoramento.orq           |
UNSUPPORTED  | 04_repeticao.orq               | /workspaces/OrqLang/OrqLang_Kit/exemplos/04_repeticao.orq: Erro sintático (linha 3, coluna 1): token inesperado REPITA ('REPITA')
PASS         | 05_dados.orq                   |
UNSUPPORTED  | 06_paralelo_bonus.orq          | /workspaces/OrqLang/OrqLang_Kit/exemplos/06_paralelo_bonus.orq: Erro sintático (linha 2, coluna 1): token inesperado PARALELO ('PARALELO')
PASS         | 07_sem_retorno.orq             |

$ cd OrqLang_Kit && python -m unittest discover -s testes -p 'test_*.py' -q
----------------------------------------------------------------------
Ran 4 tests in 0.002s

OK

$ PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq --run --kit-root OrqLang_Kit
180.0
```

Comparação programática da saída do exemplo completo com seu fixture esperado:

```text
exit: 0
stdout: '180.0\n'
expected: '180.0\n'
matches: True
```

O Python gerado para o exemplo completo foi:

```python
# Gerado por orqc a partir de tests/orq/valid/exemplo_enunciado.orq
from runtime.servicos import *
usuario = 1
quantidade = 2
nome = buscar_usuario(usuario)
preco = buscar_preco(10)
total = calcular_total(preco, quantidade)
if total >= 150:
    final = aplicar_desconto(total, 10)
    print(final)
else:
    print(total)
```

## Resultado dos testes

- Casos condicionais e valores de verdade dos testes da spec: **PASS**.
- Ramos `SENAO`, múltiplos comandos, ordem e variáveis visíveis após o bloco: **PASS**.
- Aninhamentos dos casos A, B, C e D: **PASS**, incluindo associação do `SENAO` e `ast.parse`.
- Entradas inválidas da seção 7.3: **PASS**, rejeitadas com `OrqSyntaxError` e localização/token
  inesperado (EOF reportado sem token).
- Conflitos shift/reduce ou reduce/reduce: **0**.
- Suíte de regressão do compilador: **53/53 PASS**.
- Testes fornecidos pelo professor: **4/4 PASS**.
- Runner dos exemplos: **5 PASS**, **2 UNSUPPORTED**, **0 FAIL**, **0 ERRO**. `02_loja` e
  `03_monitoramento` passaram com a inclusão dos condicionais; `04_repeticao` ainda depende de
  `REPITA`, e `06_paralelo_bonus` de `PARALELO`.
- Exemplo completo com runtime real: **PASS**, saída `180.0`, igual ao arquivo esperado.

## Divergências, dúvidas e pendências

- `04_repeticao.orq` e `06_paralelo_bonus.orq` permanecem não suportados por recursos de specs
  posteriores (`REPITA` e `PARALELO`).
- Nenhum arquivo do professor foi modificado.

## Mensagem de commit sugerida

`feat(parser): implementar condicionais SE e SENAO`
