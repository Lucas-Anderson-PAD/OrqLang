# Tarefa 02 – AST e parser da gramática inicial

- **Spec:** `tasks/02-ast-e-parser-base.md`
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo

Implementadas as dataclasses da AST para programa, comandos, literais e identificadores, e a gramática
inicial LALR(1) com PLY. O parser aceita programas sem delimitadores de linha, mantém a linha de cada
comando, propaga erros léxicos e levanta `OrqSyntaxError` com token, linha e coluna quando a sintaxe
está inválida.

A API inclui `build_parser()`, `parse(source)` e `dump_ast(node, indent=0)`. Também foi adicionada a
CLI de depuração `PYTHONPATH=src python -m orqc.parser arquivo.orq`.

## Arquivos criados nesta execução

- `src/orqc/ast_nodes.py` – dataclasses tipadas para `Programa`, comandos e expressões atômicas.
- `src/orqc/parser.py` – parser PLY, tratamento de erro, formatação da AST e CLI.
- `tests/test_parser.py` – 13 testes de AST, sintaxe, localização de erros, estado, conflitos e CLI.
- `.vscode/settings.json` – configura o Pylance para localizar o pacote no diretório `src/`.
- `tasks/execucoes/02-ast-e-parser-base.md` – este registro.

## Arquivos preexistentes modificados nesta execução

- Nenhum. O parser reutiliza o lexer e as exceções criados nas SPECs 00 e 01 sem alterá-los.

## Decisões tomadas

- `comandos` e `argumentos` usam recursão à esquerda, conforme recomendado para LALR.
- A produção `expr : atomo` mantém espaço para as extensões de precedência da SPEC 04.
- `ContextVar` mantém a fonte atual disponível ao relatar EOF, sem deixar estado entre chamadas
  sequenciais.
- O parser é armazenado em cache; cada chamada a `parse` cria um lexer novo.
- O caminho `src/` é configurado como extra path do Pylance para alinhar os imports do editor ao
  comando de execução `PYTHONPATH=src`.
- `build_parser` passa `write_tables=False` e usa `yacc.NullLogger()` no modo normal. `debuglog` e
  `errorlog` são parâmetros opcionais para tornar o teste de conflitos observável sem arquivos.
- A gramática exige pelo menos um comando e não aceita `PARALELO`, `SE` ou `REPITA` nesta etapa.

## Como testar

Executado na raiz do repositório:

```text
$ PYTHONPATH=src python -m unittest tests.test_parser -v
test_command_boundaries_do_not_depend_on_newlines (tests.test_parser.TestParser.test_command_boundaries_do_not_depend_on_newlines) ... ok
test_command_lines_are_preserved (tests.test_parser.TestParser.test_command_lines_are_preserved) ... ok
test_dump_ast_is_readable (tests.test_parser.TestParser.test_dump_ast_is_readable) ... ok
test_eof_error_reports_last_source_line (tests.test_parser.TestParser.test_eof_error_reports_last_source_line) ... ok
test_failed_parse_does_not_leak_source_context (tests.test_parser.TestParser.test_failed_parse_does_not_leak_source_context) ... ok
test_initial_grammar_program_from_project_statement (tests.test_parser.TestParser.test_initial_grammar_program_from_project_statement) ... ok
test_invalid_programs_raise_syntax_errors (tests.test_parser.TestParser.test_invalid_programs_raise_syntax_errors) ... ok
test_lexical_errors_propagate (tests.test_parser.TestParser.test_lexical_errors_propagate) ... ok
test_literal_and_variable_commands (tests.test_parser.TestParser.test_literal_and_variable_commands) ... ok
test_normal_parse_does_not_write_warnings_to_stderr (tests.test_parser.TestParser.test_normal_parse_does_not_write_warnings_to_stderr) ... ok
test_parser_has_no_grammar_conflicts (tests.test_parser.TestParser.test_parser_has_no_grammar_conflicts) ... ok
test_repeated_parse_calls_do_not_leak_state (tests.test_parser.TestParser.test_repeated_parse_calls_do_not_leak_state) ... ok
test_service_calls_and_arguments (tests.test_parser.TestParser.test_service_calls_and_arguments) ... ok

----------------------------------------------------------------------
Ran 13 tests in 0.087s

OK

$ PYTHONPATH=src python -m unittest discover -s tests -v
test_each_tokenize_starts_at_line_one (test_lexer.TestLexer.test_each_tokenize_starts_at_line_one) ... ok
test_error_format_includes_filename_and_location (test_lexer.TestLexer.test_error_format_includes_filename_and_location) ... ok
test_function_arguments_and_booleans (test_lexer.TestLexer.test_function_arguments_and_booleans) ... ok
test_identifiers (test_lexer.TestLexer.test_identifiers) ... ok
test_illegal_characters_and_unterminated_strings (test_lexer.TestLexer.test_illegal_characters_and_unterminated_strings) ... ok
test_integer_and_decimal_values (test_lexer.TestLexer.test_integer_and_decimal_values) ... ok
test_keywords_and_case_sensitivity (test_lexer.TestLexer.test_keywords_and_case_sensitivity) ... ok
test_lines_columns_and_crlf (test_lexer.TestLexer.test_lines_columns_and_crlf) ... ok
test_operators_use_maximal_munch (test_lexer.TestLexer.test_operators_use_maximal_munch) ... ok
test_strings_and_comments (test_lexer.TestLexer.test_strings_and_comments) ... ok
test_command_boundaries_do_not_depend_on_newlines (test_parser.TestParser.test_command_boundaries_do_not_depend_on_newlines) ... ok
test_command_lines_are_preserved (test_parser.TestParser.test_command_lines_are_preserved) ... ok
test_dump_ast_is_readable (test_parser.TestParser.test_dump_ast_is_readable) ... ok
test_eof_error_reports_last_source_line (test_parser.TestParser.test_eof_error_reports_last_source_line) ... ok
test_failed_parse_does_not_leak_source_context (test_parser.TestParser.test_failed_parse_does_not_leak_source_context) ... ok
test_initial_grammar_program_from_project_statement (test_parser.TestParser.test_initial_grammar_program_from_project_statement) ... ok
test_invalid_programs_raise_syntax_errors (test_parser.TestParser.test_invalid_programs_raise_syntax_errors) ... ok
test_lexical_errors_propagate (test_parser.TestParser.test_lexical_errors_propagate) ... ok
test_literal_and_variable_commands (test_parser.TestParser.test_literal_and_variable_commands) ... ok
test_normal_parse_does_not_write_warnings_to_stderr (test_parser.TestParser.test_normal_parse_does_not_write_warnings_to_stderr) ... ok
test_parser_has_no_grammar_conflicts (test_parser.TestParser.test_parser_has_no_grammar_conflicts) ... ok
test_repeated_parse_calls_do_not_leak_state (test_parser.TestParser.test_repeated_parse_calls_do_not_leak_state) ... ok
test_service_calls_and_arguments (test_parser.TestParser.test_service_calls_and_arguments) ... ok

Ran 23 tests in 0.092s

OK

$ cd OrqLang_Kit && python -m unittest discover -s testes -p 'test_*.py' -v
test_dados (test_servicos.TestServicos.test_dados) ... ok
test_loja (test_servicos.TestServicos.test_loja) ... ok
test_monitoramento (test_servicos.TestServicos.test_monitoramento) ... ok
test_runtime (test_servicos.TestServicos.test_runtime) ... ok

Ran 4 tests in 0.004s

OK
```

CLI e exemplos, executados na raiz do repositório:

```text
$ PYTHONPATH=src python -m orqc.parser OrqLang_Kit/exemplos/01_basico.orq
Programa(
  comandos=[
    VarAssign(
      name='usuario',
      expr=Num(value=1),
      line=2
    ),
    ServicoCall(
      name='buscar_usuario',
      args=[
        Id(name='usuario')
      ],
      out='nome',
      line=3
    ),
    Imprimir(
      expr=Id(name='nome'),
      line=4
    )
  ]
)

$ for file in OrqLang_Kit/exemplos/*.orq; do if PYTHONPATH=src python -m orqc.parser "$file" >/dev/null 2>/tmp/orqlang-parser.stderr; then printf 'VALID %s\n' "$file"; else status=$?; printf 'REJECT exit=%s %s: ' "$status" "$file"; cat /tmp/orqlang-parser.stderr; test "$status" -eq 1 || exit "$status"; fi; done
VALID OrqLang_Kit/exemplos/01_basico.orq
REJECT exit=1 OrqLang_Kit/exemplos/02_loja.orq: OrqLang_Kit/exemplos/02_loja.orq: Erro sintático (linha 7, coluna 1): token inesperado SE ('SE')
REJECT exit=1 OrqLang_Kit/exemplos/03_monitoramento.orq: OrqLang_Kit/exemplos/03_monitoramento.orq: Erro sintático (linha 5, coluna 1): token inesperado SE ('SE')
REJECT exit=1 OrqLang_Kit/exemplos/04_repeticao.orq: OrqLang_Kit/exemplos/04_repeticao.orq: Erro sintático (linha 3, coluna 1): token inesperado REPITA ('REPITA')
VALID OrqLang_Kit/exemplos/05_dados.orq
REJECT exit=1 OrqLang_Kit/exemplos/06_paralelo_bonus.orq: OrqLang_Kit/exemplos/06_paralelo_bonus.orq: Erro sintático (linha 2, coluna 1): token inesperado PARALELO ('PARALELO')
VALID OrqLang_Kit/exemplos/07_sem_retorno.orq

$ find . -maxdepth 3 -type f \( -name parser.out -o -name parsetab.py \) -print | wc -l
0
```

## Resultado dos testes

- Casos válidos e estruturas de AST: **PASS**.
- Casos sintaticamente inválidos da SPEC: **PASS**, incluindo EOF, token inesperado e bloco vazio.
- Erro léxico durante parse propaga como `OrqLexError`: **PASS**.
- Linha/coluna e tipo do token inesperado: **PASS**.
- Chamadas consecutivas a `parse`, inclusive após erro: **PASS**, sem vazamento de estado.
- Conflitos shift/reduce ou reduce/reduce: **0** nos logs capturados.
- Exemplos válidos com a gramática inicial: `01_basico`, `05_dados`, `07_sem_retorno` — **PASS**.
- Exemplos que ainda dependem de extensões: `02_loja` e `03_monitoramento` (SE), `04_repeticao`
  (REPITA), `06_paralelo_bonus` (PARALELO) — rejeitados como esperado.
- Artefatos de tabela e warnings no `stderr` do uso normal: **nenhum**.
- Compatibilidade sintática com Python 3.8: **PASS**, 7 arquivos verificados.
- Suíte do compilador: **23/23 PASS**; testes fornecidos pelo professor: **4/4 PASS**.

## Divergências, dúvidas e pendências

- Nenhum exemplo do kit usa somente a gramática inicial e tem bloco de comandos vazio.
- O teste `INICIO FIM` é rejeitado no token `FIM`, pois `comandos` exige ao menos um comando.
- O Pylance passou a resolver os imports do layout `src/` via `.vscode/settings.json`. Mantém um aviso
  de import `tokens` não acessado estaticamente; o PLY obtém essa variável por reflexão do módulo.
- As extensões `SE`, `REPITA` e o bônus `PARALELO` permanecem para as specs posteriores.

## Mensagem de commit sugerida

`feat(parser): implementar AST e parser da gramática inicial`
