# Tarefa 00 – Ambiente e reconhecimento do kit

- **Spec:** `tasks/00-ambiente-e-reconhecimento.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo
Foi identificada como raiz do kit a pasta `OrqLang_Kit/`, que contém o runtime, os exemplos e os testes do professor. A documentação, os serviços, o runtime bônus, todos os exemplos e as saídas esperadas foram lidos; nenhum arquivo fornecido pelo professor foi alterado.
O ambiente foi configurado com Python 3.14.2 e PLY 3.11. Foi criado o esqueleto do compilador e executado o exemplo manual do enunciado, que imprimiu `180.0`.

## Árvore e raiz do kit

```text
OrqLang_Kit/
├── docs/servicos.md
├── exemplos/                 # 7 programas do professor
├── runtime/                  # professor; somente leitura
├── testes/                   # professor; somente leitura
├── README.md
```

Raiz do kit (diretório que contém `runtime/servicos.py`): `OrqLang_Kit/`.

O compilador fica em `src/orqc/`, os testes do compilador em `tests/`, as especificações em
`tasks/` e os registros de execução em `tasks/execucoes/`, todos fora do kit.

## Funções do runtime fornecido

As funções são determinísticas, salvo os tempos de espera indicados; não fazem chamadas de rede nem usam banco de dados. As tabelas `USUARIOS`, `PRODUTOS` e `LEITURAS` são dados globais consultados pelas funções.

| Função | Parâmetros → retorno | Efeito colateral |
|---|---|---|
| `buscar_usuario` | `usuario_id` → `str` | Nenhum |
| `usuario_ativo` | `usuario_id` → `bool` | Nenhum |
| `buscar_preco` | `produto_id` → `float` | Nenhum |
| `verificar_estoque` | `produto_id` → `int` | Nenhum |
| `calcular_total` | `preco, quantidade` → número | Nenhum |
| `aplicar_desconto` | `valor, percentual` → `float` | Nenhum |
| `registrar_pedido` | `usuario, valor` → `bool` | Imprime `PEDIDO: ...` |
| `ler_temperatura` | `sensor_id` → `float` | Nenhum |
| `ler_pressao` | `sensor_id` → `float` | Nenhum |
| `verificar_limite` | `valor, limite` → `bool` | Nenhum |
| `gerar_alerta` | `mensagem` → `bool` | Imprime `ALERTA: ...` |
| `carregar_valores` | `conjunto` → `list` | Retorna cópia da lista; não altera os dados base |
| `contar_valores` | `valores` → `int` | Nenhum |
| `somar_valores` | `valores` → número | Nenhum |
| `calcular_media` | `valores` → número (`0` se vazia) | Nenhum |
| `maior_valor` | `valores` → número (`0` se vazia) | Nenhum |
| `registrar_log` | `mensagem` → `bool` | Imprime `LOG: ...` |
| `esperar` | `segundos` → número | Dorme de 0 a 3 segundos; fora do intervalo levanta `ValueError` |
| `consultar_sistema_a` | `numero` → número | Dorme 1 segundo |
| `consultar_sistema_b` | `numero` → número | Dorme 2 segundos |
| `combinar_resultados` | `a, b` → número | Nenhum |

`runtime/orqlang_runtime.py` foi inspecionado sem modificações: `executar_paralelo(tarefas)` executa pares `(nome_saida, callable)` em `ThreadPoolExecutor`, rejeita saídas duplicadas e devolve um dicionário.

## Inventário dos exemplos

| Exemplo | Esperado | Recursos observados | Inválido de propósito? |
|---|---|---|---|
| `01_basico.orq` | `01_basico.esperado.txt` | `VAR`, serviço com retorno, `IMPRIMIR` | Não |
| `02_loja.orq` | `02_loja.esperado.txt` | `VAR`, serviços com retorno, `IMPRIMIR`, `>=`, `SE`/`SENAO` aninhados, strings | Não |
| `03_monitoramento.orq` | `03_monitoramento.esperado.txt` | Serviço com retorno, `SE`/`SENAO`, `IMPRIMIR`, string | Não |
| `04_repeticao.orq` | `04_repeticao.esperado.txt` | `VAR`, serviço com retorno, `IMPRIMIR`, `+`, `REPITA`, reatribuição | Não |
| `05_dados.orq` | `05_dados.esperado.txt` | Serviços com retorno, `IMPRIMIR`, string | Não |
| `06_paralelo_bonus.orq` | `06_paralelo_bonus.esperado.txt` | `PARALELO`, serviços com retorno, `IMPRIMIR` | Não; exemplo do bônus |
| `07_sem_retorno.orq` | `07_sem_retorno.esperado.txt` | Serviço sem retorno, serviço com retorno, `IMPRIMIR`, string | Não |

## Armadilhas verificadas

- Strings nos exemplos são de uma linha, ASCII e sem barras invertidas, aspas internas ou `#`; há espaços em strings.
- O `#` observado está em comentários do fixture inválido, não dentro de strings. Os exemplos não usam números `007`, `.5`, `5.` ou `1e3`; também não têm decimais.
- Não há blocos vazios, unário `+`, `--x`, `NAO`/`E`/`OU`, identificadores acentuados ou identificadores que coincidam com palavras reservadas do Python.
- `testes/invalidos.orq.txt` contém três programas inválidos por sintaxe (falta de `FIM`, falta de `ENTAO` e parêntese não fechado), não por caractere ilegal.
- As saídas esperadas contêm `180.0`/`4.0` como floats e não exibem booleanos.
- Não foi encontrado conflito entre exemplos, kit e enunciado.

## Como testar

Comandos executados a partir da raiz do kit e saídas reais:

```text
$ python --version
Python 3.14.2

$ python3 -m pip install -r requirements.txt
Collecting ply==3.11 (from -r requirements.txt (line 1))
Downloading ply-3.11-py2.py3-none-any.whl.metadata (844 bytes)
Downloading ply-3.11-py2.py3-none-any.whl (49 kB)
Installing collected packages: ply
Successfully installed ply-3.11

$ python -c "import ply; print(ply.__version__); import orqc.errors; print('orqc.errors: OK')"
3.11
orqc.errors: OK

$ python -m unittest discover -s testes -p 'test_*.py' -v
test_dados (test_servicos.TestServicos.test_dados) ... ok
test_loja (test_servicos.TestServicos.test_loja) ... ok
test_monitoramento (test_servicos.TestServicos.test_monitoramento) ... ok
test_runtime (test_servicos.TestServicos.test_runtime) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.002s

OK

$ PYTHONPATH=. python out/manual_exemplo_completo.py
180.0
```

## Resultado dos testes

- Testes fornecidos pelo professor: **4/4 PASS**.
- Exemplo manual da seção 7 do enunciado: **PASS**, saída `180.0`.
- Import de `orqc.errors` e versão da dependência: **PASS**, PLY `3.11`.
- Inventário dos sete exemplos e correspondência dos sete arquivos `.esperado.txt`: **conferidos**.

## Arquivos criados nesta execução

Os seguintes arquivos foram criados para a SPEC 00. Os caminhos abaixo são os atuais, após a
reorganização posterior do repositório:

- `.gitignore` – regras para caches, arquivos de tabela do PLY e ambiente virtual.
- `requirements.txt` – fixa `ply==3.11`.
- `.github/copilot-instructions.md` – cópia das instruções do projeto; seu conteúdo foi atualizado
  depois para refletir o layout `src/`.
- `src/orqc/__init__.py` – inicializa o pacote do compilador.
- `src/orqc/errors.py` – exceções base, léxica e sintática, com formatação.
- `tests/__init__.py` – torna os testes do compilador importáveis pelo `unittest`.
- `tasks/execucoes/00-ambiente-e-reconhecimento.md` – este relatório.

## Arquivos modificados nesta execução

- Nenhum arquivo preexistente do kit do professor foi modificado.
- Nenhum arquivo preexistente do projeto foi alterado durante a execução inicial da SPEC 00.

## Arquivos temporários criados e removidos

- `out/manual_exemplo_completo.py` – script manual de validação; executou e imprimiu `180.0`, depois
  foi removido.
- Cópias das specs em `OrqLang_Kit/.../specs/` – foram criadas durante a preparação inicial e removidas
  na reorganização; as specs originais foram preservadas em `tasks/`.

## Divergências, dúvidas e pendências

- Os arquivos de especificação ficam em `tasks/` na raiz do repositório; os registros de execução ficam em `tasks/execucoes/`.
- O primeiro comando de teste foi iniciado fora da raiz do kit e não encontrou `testes/`; foi repetido na raiz correta e os quatro testes passaram.
- Nenhum arquivo do professor foi alterado. O script manual em `out/` imprimiu `180.0` e foi removido após a validação, junto aos demais arquivos temporários.

## Mensagem de commit sugerida

`chore(setup): preparar ambiente e estrutura do compilador`

## Revisão 1 – Separação do kit

Após o pedido do usuário, o kit foi consolidado em `OrqLang_Kit/` e o compilador foi separado em
`src/orqc/`. As especificações continuam em `tasks/`, e os relatórios ficam em `tasks/execucoes/`.
O kit permanece sem alterações de conteúdo e é usado pelo código gerado via `PYTHONPATH=OrqLang_Kit`.
Os arquivos de implementação e os relatórios das SPECs 00 e 01 foram movidos para fora do kit; essa
movimentação, as mudanças de caminhos e a lista dos arquivos do kit relocalizados estão detalhadas
em `tasks/execucoes/estrutura.md`.

Validação executada na raiz do repositório:

```text
$ PYTHONPATH=src python -m unittest tests.test_lexer -v
test_each_tokenize_starts_at_line_one (tests.test_lexer.TestLexer.test_each_tokenize_starts_at_line_one) ... ok
test_error_format_includes_filename_and_location (tests.test_lexer.TestLexer.test_error_format_includes_filename_and_location) ... ok
test_function_arguments_and_booleans (tests.test_lexer.TestLexer.test_function_arguments_and_booleans) ... ok
test_identifiers (tests.test_lexer.TestLexer.test_identifiers) ... ok
test_illegal_characters_and_unterminated_strings (tests.test_lexer.TestLexer.test_illegal_characters_and_unterminated_strings) ... ok
test_integer_and_decimal_values (tests.test_lexer.TestLexer.test_integer_and_decimal_values) ... ok
test_keywords_and_case_sensitivity (tests.test_lexer.TestLexer.test_keywords_and_case_sensitivity) ... ok
test_lines_columns_and_crlf (tests.test_lexer.TestLexer.test_lines_columns_and_crlf) ... ok
test_operators_use_maximal_munch (tests.test_lexer.TestLexer.test_operators_use_maximal_munch) ... ok
test_strings_and_comments (tests.test_lexer.TestLexer.test_strings_and_comments) ... ok

----------------------------------------------------------------------
Ran 10 tests in 0.035s

OK

$ cd OrqLang_Kit && python -m unittest discover -s testes -p 'test_*.py' -v
test_dados (test_servicos.TestServicos.test_dados) ... ok
test_loja (test_servicos.TestServicos.test_loja) ... ok
test_monitoramento (test_servicos.TestServicos.test_monitoramento) ... ok
test_runtime (test_servicos.TestServicos.test_runtime) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.001s

OK

$ PYTHONPATH=OrqLang_Kit python -c 'from runtime.servicos import *; usuario=1; quantidade=2; nome=buscar_usuario(usuario); preco=buscar_preco(10); total=calcular_total(preco, quantidade); print(aplicar_desconto(total, 10) if total >= 150 else total)'
180.0
```

Os sete arquivos em `OrqLang_Kit/exemplos/` também foram tokenizados com `PYTHONPATH=src`; todos
retornaram `OK`, sem saída em `stderr`.
