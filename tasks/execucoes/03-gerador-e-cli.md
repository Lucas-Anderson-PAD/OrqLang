# Tarefa 03 – Gerador de Python, CLI e primeiro ponto de MVP

- **Spec:** `tasks/03-gerador-e-cli.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo

Implementado o gerador Python recursivo por visita, com conversão de literais, chamadas de serviços,
identificadores compatíveis com Python e saída determinística. A CLI `python -m orqc` transpila
arquivos, exibe tokens ou AST, e pode executar o Python gerado com o runtime do kit.
Foram adicionados testes de geração e CLI, além do runner que compara a execução dos exemplos do
professor com suas saídas esperadas.

## Arquivos criados

- `src/orqc/codegen.py` – gerador Python, emissor de linhas, indentação, `py_name` e `generate`.
- `src/orqc/cli.py` – argumentos, leitura UTF-8 com BOM opcional, geração e execução.
- `src/orqc/__main__.py` – ponto de entrada para `python -m orqc`.
- `tests/test_codegen.py` – teste de traduções, sintaxe Python, nomes e execução com serviços fictícios.
- `tests/test_cli.py` – testes de opções, saídas, erros, preservação do arquivo e execução.
- `tests/run_kit_examples.py` – transpila, executa e compara cada exemplo do kit.
- `tasks/execucoes/03-gerador-e-cli.md` – este registro.

## Arquivos modificados

- `README.md` – documenta os comandos de compilação, execução, depuração e runner.

## Decisões tomadas

- O gerador visita cada nó da AST e centraliza expressões em `gen_expr`; o emissor oferece
  `emit()` e o gerenciador `indent()` para as próximas extensões.
- `py_name` acrescenta `_` a palavras-chave Python e aos nomes `print` e `range`, igualmente para
  variáveis, saídas e nomes de serviços. Não há tratamento específico por serviço.
- Nomes que começam com `_orq_` não são validados, conforme a especificação; permanecem reservados
  ao gerador.
- O código é montado integralmente antes de criar ou sobrescrever o arquivo. Erros léxicos e
  sintáticos retornam código 1 e não criam o arquivo nem alteram um arquivo de saída preexistente.
- A CLI retorna o código do subprocesso em `--run` e define seu `PYTHONPATH` como a raiz do kit.
- A comparação do runner remove `\r`, aplica `rstrip()` a cada linha e ignora linhas vazias finais.
  Também reconhece a representação de novas linhas usada em alguns arquivos esperados do kit,
  descrita abaixo.

## Como testar

Comandos executados na raiz do repositório e saídas reais:

```text
$ PYTHONPATH=src python -m unittest discover -s tests -q
----------------------------------------------------------------------
Ran 37 tests in 1.626s

OK

$ PYTHONPATH=src python -m orqc OrqLang_Kit/exemplos/01_basico.orq --run --kit-root OrqLang_Kit
Ana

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
```

Testes do kit, executados a partir de `OrqLang_Kit/`:

```text
$ python -m unittest discover -s testes -p 'test_*.py' -q
----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK
```

Compatibilidade sintática Python 3.8:

```text
$ python - <<'PY'
import ast
from pathlib import Path
paths = [
    Path('src/orqc/codegen.py'), Path('src/orqc/cli.py'), Path('src/orqc/__main__.py'),
    Path('tests/test_codegen.py'), Path('tests/test_cli.py'), Path('tests/run_kit_examples.py'),
]
for path in paths:
    ast.parse(path.read_text(encoding='utf-8'), filename=str(path), feature_version=(3, 8))
print('Python 3.8 syntax: 6 files OK')
PY
Python 3.8 syntax: 6 files OK
```

Verificação de ausência de regras específicas por serviço:

```text
$ if rg -n 'buscar_usuario|registrar_log|calcular_total|registrar_pedido' src/orqc/codegen.py; then exit 1; else printf 'Nenhuma regra por nome de serviço encontrada.\n'; fi
Nenhuma regra por nome de serviço encontrada.
```

## Resultado dos testes

- Suíte do compilador: **37/37 PASS**.
- Sintaxe Python dos programas testados: **PASS**, verificada com `ast.parse`.
- Entrada com BOM UTF-8 e CRLF: **PASS**.
- Sem arquivo em erros léxicos/sintáticos, incluindo preservação de saída preexistente: **PASS**.
- Execução com serviços fictícios e ordem das chamadas: **PASS**.
- Execução do exemplo `01_basico.orq` com runtime real: **PASS**, saída `Ana`.
- Exemplos do kit: **3 PASS**, **4 UNSUPPORTED**, **0 FAIL**, **0 ERRO**.
- Testes fornecidos pelo professor: **4/4 PASS**.
- Gerador sem regras por nome específico de serviço: **PASS**.
- Sintaxe compatível com Python 3.8 nos seis arquivos Python criados: **PASS**.

## Divergências, dúvidas e pendências

- Os arquivos `01_basico.esperado.txt` a `06_paralelo_bonus.esperado.txt` usam `\n` literal como
  separador, enquanto `07_sem_retorno.esperado.txt` usa quebras de linha reais. O README do kit e
  as saídas do runtime indicam linhas de saída normais; por isso o runner interpreta `\n` literal
  como separador quando o esperado não contém quebras reais. Nenhum arquivo do kit foi alterado.
- `02_loja.orq` e `03_monitoramento.orq` ainda dependem de `SE`; `04_repeticao.orq` depende de
  `REPITA`; `06_paralelo_bonus.orq` depende de `PARALELO`. Foram classificados como UNSUPPORTED,
  conforme o escopo da SPEC 03.
- Nenhum arquivo do professor foi modificado.

## Mensagem de commit sugerida

`feat(codegen): implementar gerador Python e CLI`
