# SPEC 05 – Extensão B: condicional `SE … ENTAO … [SENAO …] FIM`

**Pré-requisitos:** SPEC 00–04 concluídas (precisa de comparações para `SE total >= 150`).
**Próxima spec:** 06 (Extensão C – repetição).
**Registro obrigatório:** `tasks/execucoes/05-ext-b-condicional.md`.

## 1. Objetivo

Acrescentar o comando condicional com blocos aninháveis, e gerar `if/else` com indentação correta.
Ao final, o **“Exemplo completo” da seção 7 do enunciado** deve funcionar ponta a ponta (saída `180.0`).

Referência no material: slides *LLC → Ambiguidade* (“if-then-else ambíguo”) e *Parsers descendentes →
exercícios com `if E th L el L fi`*. O problema clássico do “else pendente” **não existe aqui**, porque
cada `SE` termina com seu próprio `FIM` (como o `fi` do exercício). Por isso “o `SENAO` pertence ao `SE`
mais próximo ainda aberto” sai **naturalmente da gramática**, sem regra de desempate.

## 2. Requisitos do enunciado (seção 4.B)

```
comando ::= ... | SE expr ENTAO comandos [ SENAO comandos ] FIM
```
- Blocos podem ser **aninhados** (um `SE` dentro de outro, dentro de `SENAO`, etc.).
- O `SENAO` pertence ao **`SE` mais próximo ainda aberto**.
- A condição segue **a regra de verdade do Python** (`0`, `0.0`, `""`, `False` são falsos…): gere `if <expr>:`
  diretamente — **não** compare com `True`.
- Os blocos `comandos` seguem a regra do enunciado: **pelo menos um comando** (`SE x ENTAO FIM` é inválido).

## 3. Gramática

Acrescentar a `comando`:
```
comando : ...
        | SE expr ENTAO comandos FIM
        | SE expr ENTAO comandos SENAO comandos FIM
```
Deve manter **0 conflitos**. (Se aparecer conflito, a causa é erro de gramática — não use `precedence`.)

## 4. AST

```python
@dataclass
class Se:  cond: object; then_body: list; else_body: Optional[list]; line: int   # else_body=None se não houver SENAO
```
Atualizar `dump_ast`.

## 5. Geração de código

```
SE expr ENTAO              if <expr>:
  comandos...        →         <comandos indentados 4 espaços>
SENAO                      else:
  comandos...                  <comandos indentados>
FIM
```
- Corpo sempre tem ≥ 1 comando ⇒ não precisa de `pass`.
- Usar o emissor com `with self.indent():` da SPEC 03. `if` aninhado ⇒ indentação cumulativa.
- Sem `elif` (um `SE` dentro do `SENAO` vira `if` aninhado dentro do `else`) — mantém a tradução literal.
- Variáveis criadas dentro de um bloco **continuam visíveis depois** (Python não tem escopo de bloco). Documentar.

Exemplo (enunciado, seção 7) — o Python gerado deve ser **equivalente** a:
```python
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

## 6. Arquivos

- alterar `src/orqc/parser.py`, `src/orqc/ast_nodes.py`, `src/orqc/codegen.py`
- criar `tests/test_conditional.py`
- criar `tests/orq/valid/exemplo_enunciado.orq` (cópia do exemplo completo da seção 7) com `.esperado.txt` (`180.0`)
- criar `tasks/execucoes/05-ext-b-condicional.md`

## 7. Casos de teste (`tests/test_conditional.py`)

Executar o Python gerado com serviços fictícios (como na SPEC 03) e conferir o stdout.

### 7.1 Execução

| # | Programa (dentro de `INICIO … FIM`) | Saída |
|---|---|---|
| 1 | `SE VERDADEIRO ENTAO IMPRIMIR "sim" FIM` | `sim` |
| 2 | `SE FALSO ENTAO IMPRIMIR "sim" FIM` | *(nada)* |
| 3 | `SE 1 > 2 ENTAO IMPRIMIR "a" SENAO IMPRIMIR "b" FIM` | `b` |
| 4 | `SE 2 > 1 ENTAO IMPRIMIR "a" SENAO IMPRIMIR "b" FIM` | `a` |
| 5 | `VAR t = 200` `SE t >= 150 ENTAO IMPRIMIR "caro" SENAO IMPRIMIR "barato" FIM` | `caro` |
| 6 | **Verdade Python:** `SE 0 ENTAO IMPRIMIR "x" SENAO IMPRIMIR "y" FIM` | `y` |
| 7 | `SE "" ENTAO … SENAO …` (string vazia) | ramo `SENAO` |
| 8 | `SE "a" ENTAO IMPRIMIR "x" SENAO IMPRIMIR "y" FIM` | `x` |
| 9 | `SE 0.0 ENTAO … SENAO …` | ramo `SENAO` |
| 10 | `SE x ENTAO …` em que `x` vem de `SERVICO f() -> x` retornando `[]`/`None` | ramo `SENAO` |
| 11 | Vários comandos nos dois ramos (incl. `SERVICO` e `VAR`) | ordem preservada |
| 12 | Comandos **antes e depois** do `SE` | ordem preservada |

### 7.2 Aninhamento e “SENAO do SE mais próximo” (**obrigatório**)

**Caso A — `SENAO` pertence ao SE interno:**
```
SE a ENTAO
  SE b ENTAO
    IMPRIMIR "ab"
  SENAO
    IMPRIMIR "a-nao-b"
  FIM
FIM
```
Executar com `(a,b)` = `(1,1)` → `ab` · `(1,0)` → `a-nao-b` · `(0,1)` → *(nada)* · `(0,0)` → *(nada)*.

**Caso B — `SENAO` pertence ao SE externo** (o interno já foi fechado):
```
SE a ENTAO
  SE b ENTAO
    IMPRIMIR "ab"
  FIM
SENAO
  IMPRIMIR "nao-a"
FIM
```
`(1,1)` → `ab` · `(1,0)` → *(nada)* · `(0,1)` → `nao-a` · `(0,0)` → `nao-a`.

**Caso C — três níveis** com `SE` dentro do `SENAO` e dentro do `ENTAO` ao mesmo tempo; conferir
indentação do Python (conferir também que `ast.parse` passa) e saída.

**Caso D — `SE` dentro de `SE` dentro de `SE` sem `SENAO` e com `FIM FIM FIM` seguidos** (programa em uma única linha).

Para cada caso, `a` e `b` entram via `VAR a = 1` etc. no início do programa de teste.

### 7.3 Inválidos (`OrqSyntaxError`; conferir linha/token)

| Entrada | Motivo |
|---|---|
| `SE x IMPRIMIR 1 FIM` | **ausência de `ENTAO`** (token inesperado `IMPRIMIR`) |
| `SE ENTAO IMPRIMIR 1 FIM` | falta condição |
| `SE x ENTAO FIM` | bloco vazio |
| `SE x ENTAO IMPRIMIR 1 SENAO FIM` | `SENAO` vazio |
| `SE x ENTAO IMPRIMIR 1` (+ `FIM` do programa) | `SE` sem `FIM` (o `FIM` do programa fecha o `SE` e o arquivo acaba) → fim de arquivo inesperado |
| `INICIO SE x ENTAO IMPRIMIR 1 FIM` | falta o `FIM` do programa |
| `SENAO IMPRIMIR 1 FIM` | `SENAO` solto |
| `SE x ENTAO IMPRIMIR 1 SENAO IMPRIMIR 2 SENAO IMPRIMIR 3 FIM` | dois `SENAO` |
| `SE x ENTAO IMPRIMIR 1 ENTAO FIM` | `ENTAO` duplicado |
| `ENTAO IMPRIMIR 1 FIM` | `ENTAO` solto |
| `SE x < y < z ENTAO IMPRIMIR 1 FIM` | comparação encadeada na condição |
| `SE x == ENTAO …` | operador sem operando na condição |

### 7.4 Exemplo do enunciado (ponta a ponta)
`PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq --run --kit-root OrqLang_Kit` com o **runtime real** deve imprimir `180.0`.
Registrar a saída real no log. Comparar o Python gerado com o do enunciado (equivalência, não texto idêntico).

## 8. Critérios de aceite

- [ ] Casos 7.1 e 7.2 (A, B, C, D) passam por execução; `ast.parse` ok em todos.
- [ ] Inválidos de 7.3 rejeitados com linha e token.
- [ ] **0 conflitos** no parser.
- [ ] Exemplo da seção 7 do enunciado imprime `180.0` com o runtime real.
- [ ] `python tests/run_kit_examples.py`: registre o que passou a PASS (esperado: exemplos com `SE`).
- [ ] Regressão das specs 01–04 sem falhas.
- [ ] `tasks/execucoes/05-ext-b-condicional.md` criado.
