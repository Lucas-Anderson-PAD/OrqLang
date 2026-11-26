# Tarefa 06 – Extensão C: repetição

- **Spec:** `tasks/06-ext-c-repeticao.md`
- **Data:** 2026-11-26
- **Status:** parcial

## Resumo

Implementado `REPITA expr VEZES comandos FIM` na AST e gramática. O gerador usa
`for _orq_iN in range(expr)` com identificador único por laço, preservando a avaliação única da
contagem antes da primeira iteração. Os testes cobrem contagens e expressões, laços aninhados,
condicionais, escopo de variáveis, erros e o comportamento em tempo de execução para contagens
inválidas. Duas verificações da SPEC foram registradas como divergências, pois não são compatíveis
com a gramática já definida nas specs anteriores.

## Arquivos criados

- `tests/test_repeat.py` – testes de execução, sintaxe, nomes gerados, escopo e avaliação única.
- `tasks/execucoes/06-ext-c-repeticao.md` – este relatório.

## Arquivos modificados

- `src/orqc/ast_nodes.py` – adiciona o nó `Repita` ao tipo `Command`.
- `src/orqc/parser.py` – adiciona a produção `REPITA expr VEZES comandos FIM`.
- `src/orqc/codegen.py` – gera laços `for/range` com nomes temporários únicos.
- `README.md` – documenta avaliação única e comportamento de contagens inválidas.

## Decisões tomadas

- Cada instância de `CodeGenerator` mantém um contador começando em zero. Ao visitar cada `Repita`,
  em ordem de percurso da AST, emite `_orq_i0`, `_orq_i1`, etc.; o contador reinicia para cada
  programa gerado.
- A contagem é emitida em `range(<expr>)`. O Python avalia o argumento uma vez ao iniciar o laço,
  mesmo quando o corpo altera a variável usada na expressão.
- Não é feita validação estática da contagem. Contagem negativa segue o comportamento de `range`
  (zero iterações); decimal propaga `TypeError` em execução. O compilador não normaliza floats
  integrais.
- Não foi alterado o lexer.
- A SPEC 06 pede uma variante `REPITA contar() VEZES`, mas chamadas de serviço são comandos e não
  fazem parte da gramática de expressões das SPECs 02–04. Não foi ampliada a linguagem para
  adicionar chamadas de função como expressão; essa variante permanece incompatível com a gramática
  definida. O teste decisivo com variável alterada dentro do corpo confirma três iterações exatas.
- A SPEC lista `REPITA ... FIM FIM` como erro por `FIM` sobrando. Pela gramática do programa,
  porém, o primeiro `FIM` fecha `REPITA` e o segundo fecha `INICIO`; essa forma é válida e foi
  testada como tal. Um terceiro `FIM` é rejeitado como excedente.
- Não existe `tasks/08-*` neste checkout. A limitação foi documentada no README e neste relatório;
  poderá ser espelhada na documentação da SPEC 08 quando ela for adicionada.

## Como testar

Comandos executados na raiz do repositório, exceto os testes do kit, executados dentro de
`OrqLang_Kit/`:

```text
$ PYTHONPATH=src python -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 68 tests in 1.923s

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
Ran 4 tests in 0.006s

OK
```

Compatibilidade sintática Python 3.8:

```text
$ python - <<'PY'
import ast
from pathlib import Path
paths = [Path('src/orqc/ast_nodes.py'), Path('src/orqc/parser.py'), Path('src/orqc/codegen.py'), Path('tests/test_repeat.py')]
for path in paths:
    ast.parse(path.read_text(encoding='utf-8'), filename=str(path), feature_version=(3, 8))
print('Python 3.8 syntax: 4 files OK')
PY
Python 3.8 syntax: 4 files OK
```

## Resultado dos testes

- Casos válidos de execução, expressões, laços aninhados e condicionais: **PASS**.
- Avaliação única da contagem com `n` alterado dentro do corpo: **PASS**, três iterações exatas,
  stdout `4`, `5`, `6`, `6`.
- Chamadas de serviço dentro do corpo: **PASS**, chamadas executadas uma vez por iteração.
- Variáveis do usuário `i`, `_` e `_orq` preservadas; nomes gerados `_orq_i0`, `_orq_i1` e
  `_orq_i2` distintos: **PASS**.
- Contagem decimal: `TypeError` Python propagado; contagem negativa: zero iterações — **PASS**.
- Casos inválidos que correspondem à gramática: **PASS**, rejeitados com `OrqSyntaxError`, linha e
  token inesperado (em EOF, sem token). A forma com dois `FIM` que a tabela marca como inválida é
  válida pela gramática; um `FIM` adicional foi rejeitado.
- Conflitos shift/reduce ou reduce/reduce: **0**.
- Laços emitidos como `for ... in range(...)`; nenhum `while` — **PASS**.
- Suíte de regressão do compilador: **68/68 PASS**.
- Testes fornecidos pelo professor: **4/4 PASS**.
- Runner dos exemplos: **6 PASS**, **1 UNSUPPORTED**, **0 FAIL**, **0 ERRO**. O exemplo
  `04_repeticao.orq` passou; `06_paralelo_bonus.orq` permanece não suportado por depender de
  `PARALELO`.

## Divergências, dúvidas e pendências

- `REPITA contar() VEZES` não é aceito porque chamada de serviço não é uma expressão na gramática
  atual. Para testar avaliação única, foi usado o caso normativo em que o corpo altera a variável
  que forneceu a contagem.
- A classificação de `REPITA ... FIM FIM` como inválido na tabela 7.3 conflita com a gramática:
  esses dois terminadores fecham o laço e o programa. Um terminador excedente é rejeitado.
- A SPEC 08 não existe neste checkout; a documentação correspondente deverá ser atualizada quando
  a spec for incluída. Enquanto isso, a limitação de tipo da contagem está no README.
- Nenhum arquivo do professor foi modificado.

## Mensagem de commit sugerida

`feat(parser): implementar repetição REPITA`
