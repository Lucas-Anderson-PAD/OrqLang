# Tarefa 01 – Analisador léxico

- **Spec:** `tasks/01-lexer.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo
Implementado `src/orqc/lexer.py` com PLY para as palavras reservadas até a extensão D, o token `PARALELO`, identificadores ASCII, números, strings, comentários, operadores e delimitadores.
O lexer calcula linhas e colunas, levanta `OrqLexError` no primeiro caractere ilegal ou string não terminada e reinicia a contagem de linhas por instância.
Foi adicionada uma interface de depuração `python -m orqc.lexer arquivo.orq` e uma suíte de dez testes unitários.

## Arquivos criados nesta execução

- `src/orqc/lexer.py` – lexer, API `build_lexer`, `find_column`, `tokenize` e CLI.
- `tests/test_lexer.py` – dez testes cobrindo tokens, valores, posições e erros.
- `tasks/execucoes/01-lexer.md` – este relatório.

## Arquivos preexistentes utilizados, sem modificação nesta execução

- `src/orqc/errors.py` – criado na SPEC 00; fornece as exceções usadas pelo lexer.
- `tests/__init__.py` – criado na SPEC 00; permite executar `tests.test_lexer`.

Na organização inicial, os arquivos do lexer e seus testes foram criados dentro da cópia aninhada do
kit e posteriormente movidos para `src/` e `tests/`. Essa mudança de localização, sem alteração do
kit do professor, está discriminada em `tasks/execucoes/estrutura.md`.

## Arquivos modificados nesta execução

- Nenhum arquivo preexistente foi modificado pela implementação da SPEC 01.

## Decisões tomadas

- `PARALELO` é reservado no lexer; `E`, `OU` e `NAO` permanecem `ID`.
- Os operadores de vários caracteres são reconhecidos antes dos operadores simples pelo ordenamento de regex do PLY; números decimais são uma regra de função anterior à regra de inteiros.
- `NUM` é convertido para `int` ou `float` durante a análise léxica, sem sinal.
- `Token` é uma dataclass imutável que carrega tipo, valor, linha e coluna.
- O CLI lê UTF-8 com BOM opcional (`utf-8-sig`), exibe valores com `repr`, retorna `1` para erro léxico e não emite avisos do PLY.

## Como testar

Os comandos originais foram executados a partir da raiz do kit antes da reorganização. A revisão abaixo registra os comandos após mover o compilador para `src/`.

```text
$ python -m unittest tests.test_lexer -v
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
Ran 10 tests in 0.017s

OK

$ for file in exemplos/*.orq; do python -m orqc.lexer "$file" >/dev/null 2>out/lexer.stderr || exit 1; test ! -s out/lexer.stderr || { cat out/lexer.stderr; exit 1; }; printf 'OK %s\n' "$file"; done; python -m orqc.lexer testes/invalidos.orq.txt >/dev/null && printf 'OK testes/invalidos.orq.txt (sem caracteres ilegais)\n'
OK exemplos/01_basico.orq
OK exemplos/02_loja.orq
OK exemplos/03_monitoramento.orq
OK exemplos/04_repeticao.orq
OK exemplos/05_dados.orq
OK exemplos/06_paralelo_bonus.orq
OK exemplos/07_sem_retorno.orq
OK testes/invalidos.orq.txt (sem caracteres ilegais)

$ python -m orqc.lexer out/illegal.orq >/dev/null 2>out/illegal.stderr; code=$?; printf 'CLI erro lexical: exit=%s; ' "$code"; cat out/illegal.stderr; test "$code" -eq 1
CLI erro lexical: exit=1; out/illegal.orq: Erro léxico (linha 2, coluna 3): caractere ilegal '@'
```

O loop verificou que `stderr` ficou vazio para todos os exemplos; todos, inclusive o exemplo `PARALELO`, tokenizaram sem erro. O fixture `testes/invalidos.orq.txt` não contém caracteres ilegais; seus casos são sintáticos e foram apenas tokenizados nesta tarefa.

## Resultado dos testes

- Testes do lexer: **10/10 PASS**.
- Exemplos válidos do kit: **7/7 PASS**, inclusive `06_paralelo_bonus.orq`.
- Fixture de inválidos do kit: tokenizado sem erro léxico, conforme esperado.
- Mensagem e código de saída do CLI: **PASS**, formato da SPEC e retorno `1`.
- Avisos do PLY em `stderr`: **nenhum** nos sete exemplos.

## Divergências, dúvidas e pendências

- Nenhuma divergência entre a SPEC 01, o enunciado e o kit foi encontrada. A gramática/parsing e a rejeição sintática permanecem para a SPEC 02.

## Mensagem de commit sugerida

`feat(lexer): implementar análise léxica OrqLang`

## Revisão 1 – Lexer fora do kit

O pacote foi movido para `src/orqc/`, os testes para `tests/` na raiz do repositório e este registro
para `tasks/execucoes/`. A interface continua disponível com `PYTHONPATH=src`; os exemplos a
tokenizar agora são lidos de `OrqLang_Kit/exemplos/`.

Validação após a mudança:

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

$ for file in OrqLang_Kit/exemplos/*.orq; do PYTHONPATH=src python -m orqc.lexer "$file" >/dev/null; done
OK OrqLang_Kit/exemplos/01_basico.orq
OK OrqLang_Kit/exemplos/02_loja.orq
OK OrqLang_Kit/exemplos/03_monitoramento.orq
OK OrqLang_Kit/exemplos/04_repeticao.orq
OK OrqLang_Kit/exemplos/05_dados.orq
OK OrqLang_Kit/exemplos/06_paralelo_bonus.orq
OK OrqLang_Kit/exemplos/07_sem_retorno.orq
```
