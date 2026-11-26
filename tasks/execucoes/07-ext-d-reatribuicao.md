# Tarefa 07 – Extensão D: reatribuição de variáveis

- **Spec:** `tasks/07-ext-d-reatribuicao.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo

Auditada a implementação existente de `VAR ID = expr`: parser e gerador já tratavam atribuições
iniciais e reatribuições da mesma forma, sem tabela de símbolos, declaração obrigatória ou validação
semântica. Foram adicionados testes de execução para reatribuição, mudança de tipo, atribuição em
condicionais e laços, retorno de serviços, variáveis indefinidas e os programas de fixture.
Corrigida também a indentação no código-fonte do visitor de `REPITA`, sem alterar a saída gerada.

## Arquivos criados

- `tests/test_reassignment.py` – testes de reatribuição, casos inválidos e ausência de validação
  semântica.
- `tests/orq/valid/reatribuicao_contador.orq` e
  `tests/orq/valid/reatribuicao_contador.esperado.txt` – contador com repetição.
- `tests/orq/valid/reatribuicao_acumulador.orq` e
  `tests/orq/valid/reatribuicao_acumulador.esperado.txt` – acumulador com repetição.
- `tests/orq/valid/reatribuicao_fibonacci.orq` e
  `tests/orq/valid/reatribuicao_fibonacci.esperado.txt` – cálculo iterativo de Fibonacci.
- `tasks/execucoes/07-ext-d-reatribuicao.md` – este relatório.

## Arquivos modificados

- `src/orqc/codegen.py` – corrige a indentação do corpo do método `visit_Repita`; o código gerado
  mantém o mesmo comportamento.

## Complemento de usabilidade (fora do enunciado)

Após a execução da SPEC 07, foi adicionada à CLI a leitura do código pela entrada padrão usando
`-` no lugar do caminho do arquivo. Com `--run`, o programa digitado/colado no terminal é
transpilado e executado; finalize a entrada com `Ctrl+D` em terminais Unix. O Python gerado por
padrão é salvo em `out/stdin.py`. Esse recurso não é requisito do enunciado e não altera a
semântica de reatribuição.

Arquivos modificados para esse complemento:

- `src/orqc/cli.py` – lê `sys.stdin` quando a entrada é `-`.
- `tests/test_cli.py` – valida compilação e execução de um programa recebido pela entrada padrão.
- `README.md` – documenta o comando de uso.
- `tasks/07-ext-d-reatribuicao.md` – registra que a opção é adicional, não obrigatória.

## Decisões tomadas

- Não foi necessária mudança de gramática, AST ou semântica do gerador: `VAR x = expr` já produz
  o mesmo nó `VarAssign` quer crie ou atualize uma variável.
- `SERVICO ... -> x` usa uma atribuição Python normal e pode atualizar `x`.
- Variáveis atribuídas em `SE` e `REPITA` permanecem visíveis após os blocos, conforme a semântica
  de escopo do Python.
- Variáveis não atribuídas antes continuam aceitas pelo compilador. `NameError` é propagado pelo
  Python ao executar o arquivo gerado.

## Auditoria semântica

Busca executada:

```text
$ if rg -n -i 'symbol.?table|tabela de símbolos|não declarad|nao declarad|já declarad|ja declarad|undeclared|undefined variable|semantic' src/orqc; then printf '\nEncontradas ocorrências para revisão.\n'; else printf 'Nenhuma tabela de símbolos ou validação semântica encontrada em src/orqc.\n'; fi
Nenhuma tabela de símbolos ou validação semântica encontrada em src/orqc.
```

Confirmação pelos testes: declarações repetidas compilam sem mensagem em `stderr`; `VAR x = x + 1`
e `IMPRIMIR y` também compilam com código 0, e a execução subsequente propaga `NameError`.

## Como testar

Comandos executados na raiz do repositório, exceto os testes do kit, executados dentro de
`OrqLang_Kit/`:

```text
$ PYTHONPATH=src python -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 82 tests in 1.852s

OK

$ python tests/run_kit_examples.py
STATUS       | EXEMPLO                        | DETALHE
----------------------------------------------------------------------------------
PASS         | 01_basico.orq                  |
PASS         | 02_loja.orq                    |
PASS         | 03_monitoramento.orq           |
PASS         | 04_repeticao.orq               |
PASS         | 05_dados.orq                   |
UNSUPPORTED  | 06_paralelo_bonus.orq          | /workspaces/OrqLang/OrqLang_Kit/exemplos/06_paralelo_bonus.orq: Erro sintático (linha 2, coluna 1): token inesperado PARALELO ('PARALELO')
PASS         | 07_sem_retorno.orq             |

$ cd OrqLang_Kit && python -m unittest discover -s testes -p 'test_*.py' -q
----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

## Resultado dos testes

- Casos de reatribuição simples, múltiplas atualizações e mudança de tipo: **PASS**.
- Acumulador, contador com `SE`, Fibonacci e laço aninhado: **PASS**.
- Saída de serviço atualiza variável existente: **PASS**.
- Variáveis nascidas dentro de `SE` e `REPITA` permanecem acessíveis: **PASS**.
- Variáveis indefinidas compilam e falham somente durante execução com `NameError`: **PASS**.
- Casos inválidos: `VAR = 3`, `VAR 3 = 3`, `VAR x =`, `VAR VAR = 1`, `VAR SE = 1` e `VAR x == 3`
  rejeitados como erros sintáticos; `VAR x := 3` rejeitado como erro léxico — **PASS**.
- Auditoria: **sem** tabela de símbolos, verificação de declaração ou diagnóstico semântico.
- Suíte do compilador: **82/82 PASS**, incluindo teste de leitura e execução via entrada padrão.
- Testes fornecidos pelo professor: **4/4 PASS**.
- Runner dos exemplos: **6 PASS**, **1 UNSUPPORTED**, **0 FAIL**, **0 ERRO**. Apenas
  `06_paralelo_bonus.orq` continua sem suporte, pois depende do bônus `PARALELO`.

## Divergências, dúvidas e pendências

- Nenhuma divergência entre a semântica atual e a reatribuição definida na SPEC.
- `PARALELO` continua fora do escopo atual.
- Nenhum arquivo do professor foi modificado.

## Mensagem de commit sugerida

`test(compiler): validar reatribuição de variáveis`
