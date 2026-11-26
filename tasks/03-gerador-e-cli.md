# SPEC 03 – Gerador de Python, CLI e primeiro ponto de MVP

**Pré-requisitos:** SPEC 00, 01 e 02 concluídas.
**Próxima spec:** 04 (Extensão A – expressões).
**Registro obrigatório:** `tasks/execucoes/03-gerador-e-cli.md`.
**Peso na avaliação:** geração de Python (25%) e execução dos testes (20%) começam a valer aqui.

## 1. Objetivo

Fechar o **pipeline ponta a ponta** para a gramática inicial:

```
arquivo.orq → lexer → parser → AST → gerador → arquivo.py → (executa com runtime.servicos)
```

Ao final desta spec o transpilador já **traduz e roda** programas com `VAR`, `SERVICO` (com/sem `->`,
com 0+ argumentos) e `IMPRIMIR`. Este é o **MVP 0** (“comece pequeno”, como diz o enunciado).

Referência no material: *Gramáticas de Atributos* (geração de código dirigida pela sintaxe: o código
de um nó é composto a partir do código dos filhos — é exatamente o que o gerador recursivo faz).

## 2. Regras de tradução (do enunciado, seção 6)

| OrqLang | Python gerado |
|---|---|
| (início do arquivo) | `from runtime.servicos import *` |
| `VAR x = expr` | `x = <expr>` |
| `SERVICO f(a, b) -> r` | `r = f(a, b)` |
| `SERVICO f(a, b)` (sem `->`) | `f(a, b)` (valor retornado é ignorado) |
| `SERVICO f()` | `f()` |
| `IMPRIMIR expr` | `print(<expr>)` |
| `VERDADEIRO` / `FALSO` | `True` / `False` |
| `NUM` | `repr(valor)` (`10`, `2.5`) |
| `STR` | `repr(valor)` (ex.: `'Inicio'`; sempre literal Python válido) |
| `ID` | o próprio nome (ver 2.1) |

O Python gerado **preserva a ordem sequencial**. Exemplo de saída esperada para
```
INICIO
  VAR usuario = 1
  SERVICO buscar_usuario(usuario) -> nome
  SERVICO registrar_log("Inicio")
  IMPRIMIR nome
FIM
```
```python
from runtime.servicos import *
usuario = 1
nome = buscar_usuario(usuario)
registrar_log('Inicio')
print(nome)
```
(Aspas simples vs. duplas e espaços extras **não** importam; o que vale é o comportamento.)

### 2.1 Nomes que colidem com Python
Para o Python gerado ser **sempre sintaticamente válido**, aplique uma função `py_name(name)` a **todo**
identificador emitido (variáveis, variáveis de saída **e** nomes de serviço, de forma uniforme):
- se `keyword.iskeyword(name)` **ou** `name in {"print", "range"}` ⇒ devolve `name + "_"`
  (ex.: variável `class` → `class_`; variável `print` → `print_`, para não quebrar o `print(...)` gerado).
- caso contrário, devolve o nome intacto.
- Identificadores que começam com `_orq_` são **reservados ao gerador** (variáveis temporárias). Não
  validar; apenas documentar como limitação.
- **Proibido** qualquer regra específica por nome de serviço.

### 2.2 Estrutura do gerador (para as próximas specs)
Implemente `src/orqc/codegen.py` como um **gerador por visita** (um método por tipo de nó) com um emissor
de linhas que gerencia **indentação de 4 espaços** (`emit(line)`, `with self.indent():`). As specs 05 e 06
só vão adicionar métodos `visit_Se` e `visit_Repita` e a precedência de expressões (spec 04). Deixe
`gen_expr(node)` como ponto único de geração de expressões.

```python
# src/orqc/codegen.py
def generate(programa: Programa, source_name: str = "<entrada>") -> str: ...
```
O cabeçalho do arquivo gerado deve ter **um comentário** `# Gerado por orqc a partir de <source_name>` seguido
do import. **Sem data/hora** (saída determinística).

## 3. CLI (`src/orqc/cli.py` + `src/orqc/__main__.py`)

```
PYTHONPATH=src python -m orqc ENTRADA.orq [-o SAIDA.py] [--tokens | --ast] [--run] [--kit-root DIR]
```

| Opção | Comportamento |
|---|---|
| `ENTRADA.orq` | obrigatório. Ler com `encoding="utf-8-sig"`. |
| `-o/--output` | caminho do `.py`. **Padrão:** `out/<nome-da-entrada>.py` (criar `out/` se preciso). |
| `--tokens` | imprime os tokens (formato do `PYTHONPATH=src python -m orqc.lexer`) e **sai** sem gerar arquivo. |
| `--ast` | imprime a AST (`dump_ast`) e sai sem gerar arquivo. (`--tokens` e `--ast` são mutuamente exclusivos.) |
| `--run` | após gerar, **executa** o `.py` num subprocesso com `PYTHONPATH=<kit-root>` e repassa stdout/stderr; o código de saída do CLI é o do subprocesso. |
| `--kit-root` | padrão: diretório atual. (É o diretório que contém `runtime/`.) |

Comportamento de erro:
- Erro léxico/sintático: imprimir `OrqError.format(arquivo)` em **stderr**, **não** criar/alterar o `.py`,
  sair com código **1**.
- Arquivo de entrada inexistente / argumentos inválidos: mensagem em stderr, código **2**.
- Em caso de sucesso sem `--run`: imprimir em stdout uma linha `Gerado: <caminho>`; código **0**.
- Gere o texto do Python **inteiro em memória** e só então grave o arquivo.

## 4. Runner dos exemplos do professor (`tests/run_kit_examples.py`)

Script executável (`python tests/run_kit_examples.py`) que, **para cada** `OrqLang_Kit/exemplos/*.orq`:
1. transpila para `out/kit/<nome>.py`;
2. executa com `PYTHONPATH=OrqLang_Kit` (timeout de 30 s por programa);
3. compara o stdout com o `.esperado.txt` correspondente em `testes/` (mapeamento descoberto na SPEC 00);
   comparação: remover `\r`, `rstrip()` em cada linha e ignorar linhas em branco **finais**;
4. imprime uma tabela `PASS | FAIL | UNSUPPORTED | ERRO`, onde **UNSUPPORTED** = o transpilador rejeitou o
   programa com `OrqSyntaxError` por usar construção ainda não implementada (SE, REPITA, operadores, PARALELO);
5. termina com código ≠ 0 se houver `FAIL`/`ERRO` (UNSUPPORTED **não** reprova nas specs 03–06; na SPEC 08 só `PARALELO` pode ficar UNSUPPORTED).

Para exemplos **inválidos de propósito** (se houver no kit): o esperado é a rejeição (exit 1); classifique como PASS.

## 5. Arquivos

- criar `src/orqc/codegen.py`, `src/orqc/cli.py`, `src/orqc/__main__.py`
- criar `tests/test_codegen.py`, `tests/test_cli.py`, `tests/run_kit_examples.py`
- criar `tasks/execucoes/03-gerador-e-cli.md`

## 6. Casos de teste

### 6.1 Geração (`tests/test_codegen.py`) — comparar texto **e** validar sintaxe

Para **todo** programa gerado nos testes, chamar `ast.parse(codigo)` (validade sintática do Python).

| OrqLang (dentro de `INICIO … FIM`) | Linha(s) Python esperada(s) |
|---|---|
| `VAR x = 10` | `x = 10` |
| `VAR x = 2.5` | `x = 2.5` |
| `VAR x = 007` | `x = 7` |
| `VAR s = "Ana"` | `s = 'Ana'` |
| `VAR s = "a'b"` | literal Python válido que valha `a'b` |
| `VAR s = "ç # ã"` | literal válido que valha `ç # ã` |
| `VAR b = VERDADEIRO` | `b = True` |
| `VAR c = FALSO` | `c = False` |
| `VAR y = x` | `y = x` |
| `SERVICO f()` | `f()` |
| `SERVICO f(1, "a", x, VERDADEIRO)` | `f(1, 'a', x, True)` |
| `SERVICO f(x) -> r` | `r = f(x)` |
| `SERVICO f() -> r` | `r = f()` |
| `IMPRIMIR x` | `print(x)` |
| `IMPRIMIR "oi"` | `print('oi')` |
| `VAR class = 1` / `IMPRIMIR class` | `class_ = 1` / `print(class_)` |
| `VAR print = 1` / `IMPRIMIR print` | `print_ = 1` / `print(print_)` |
| `SERVICO qualquer_nome_inventado(1)` | `qualquer_nome_inventado(1)` (prova que não há regra por nome) |

Também: o arquivo gerado **começa** com o import `from runtime.servicos import *`; duas gerações do
mesmo programa produzem **texto idêntico**.

### 6.2 Execução com serviços fictícios
Nos testes unitários (sem depender do kit), crie um **pacote falso** temporário `runtime/servicos.py`
num diretório temporário com 2–3 funções (`dobro(x)`, `log(msg)`) e execute o código gerado com
`subprocess` + `PYTHONPATH` apontando para esse diretório; confira o stdout. Cenários: saída com
`->` usada em `IMPRIMIR`; chamada sem `->` com retorno ignorado; ordem de execução preservada.

### 6.3 CLI (`tests/test_cli.py`, com `subprocess`)

| Cenário | Esperado |
|---|---|
| entrada válida sem `-o` | cria `out/<nome>.py`, exit 0, stdout contém `Gerado:` |
| entrada válida com `-o x.py` | cria exatamente `x.py` |
| `--tokens` | imprime tokens, exit 0, **não** cria `.py` |
| `--ast` | imprime árvore, exit 0, não cria `.py` |
| erro léxico (`@`) | exit 1, stderr com `Erro léxico` e `linha`, **nenhum** `.py` criado |
| erro sintático (falta `FIM`) | exit 1, stderr com `Erro sintático` e `linha`, nenhum `.py` criado |
| arquivo inexistente | exit 2 |
| `--run` com programa válido (serviços fictícios via `--kit-root`) | stdout do programa, exit 0 |
| entrada com CRLF e BOM | funciona |

## 7. Critérios de aceite (MVP 0)

- [ ] `PYTHONPATH=src python -m unittest discover -s tests -v` passa (cole a saída).
- [ ] `PYTHONPATH=src python -m orqc <programa simples>.orq --run --kit-root OrqLang_Kit` produz a saída esperada usando o
      **runtime real** do professor (use um exemplo que só tenha VAR/SERVICO/IMPRIMIR, ou crie o seu em `tests/orq/valid/`).
- [ ] `python tests/run_kit_examples.py` roda e imprime a tabela; **todo exemplo que usa só a gramática
      inicial é PASS**; os demais aparecem como UNSUPPORTED (liste quais e por quê no log).
- [ ] Todo Python gerado em testes passa em `ast.parse`.
- [ ] Nenhum arquivo é escrito quando há erro léxico/sintático.
- [ ] Gerador não contém nenhuma condição sobre nome de serviço (faça `grep` e registre).
- [ ] `tasks/execucoes/03-gerador-e-cli.md` criado.

## 8. Dúvidas para perguntar ao usuário (se ocorrerem)

- A saída esperada (`OrqLang_Kit/testes/*.esperado.txt`) mostra booleanos/floats em formato diferente do `print` padrão?
- O runtime real imprime algo por conta própria (logs) que precise entrar na comparação?
