# SPEC 06 – Extensão C: repetição `REPITA expr VEZES … FIM`

**Pré-requisitos:** SPEC 00–05 concluídas.
**Próxima spec:** 07 (Extensão D – reatribuição).
**Registro obrigatório:** `tasks/execucoes/06-ext-c-repeticao.md`.

## 1. Objetivo

Acrescentar o laço de repetição de contagem fixa, gerando um `for` do Python que respeite a regra mais
importante do enunciado: **a expressão de contagem é avaliada uma única vez, na entrada do bloco**, e
controla **exatamente** essa quantidade de iterações (mesmo que o corpo altere as variáveis usadas na contagem).

## 2. Requisitos do enunciado (seção 4.C)

```
comando ::= ... | REPITA expr VEZES comandos FIM
```
- `expr` deve produzir um **inteiro não negativo**; **não** é exigida validação estática do tipo.
- Avaliada **uma vez** na entrada; controla exatamente essa quantidade de iterações.
- Blocos aninháveis com `SE`, outros `REPITA`, etc.
- `comandos` do corpo: pelo menos 1 comando.

## 3. Gramática

```
comando : ...
        | REPITA expr VEZES comandos FIM
```
Manter **0 conflitos**. `VEZES` delimita o fim da expressão de contagem (já está reservada no lexer).

## 4. AST

```python
@dataclass
class Repita:  count: object; body: list; line: int
```
Atualizar `dump_ast`.

## 5. Geração de código

```
REPITA expr VEZES              for _orq_i0 in range(<expr>):
  comandos...            →         <comandos indentados>
FIM
```
Regras:
1. **`range(<expr>)`** — o `range` avalia `<expr>` **uma única vez**, antes da primeira iteração. ✔ semântica exigida.
   **Proibido** traduzir para `while i < expr:` (reavalia a expressão a cada volta e quebra a regra).
2. A variável do laço é um **nome gerado e único**: `_orq_i0`, `_orq_i1`, … (contador global por arquivo
   gerado, incrementado a cada `REPITA` na ordem em que aparecem no programa). Assim:
   - laços aninhados não colidem;
   - **não** sobrescreve nenhuma variável do usuário (nem `_` ou `i`).
3. Valores inválidos de contagem (negativo, decimal, string, booleano) **não** são validados pelo
   compilador; o comportamento é o do Python (`range(-1)` → 0 iterações; `range(2.5)` → `TypeError` em
   tempo de execução, propagado). **Documentar** isto como limitação em `tasks/execucoes/` e na doc (SPEC 08).
   > Pergunta aberta ao usuário: se `REPITA 6 / 2 VEZES` deve funcionar (`6/2 == 3.0` é float → `TypeError`).
   > Padrão desta spec: **não** tratar. Se o usuário quiser, a alternativa é gerar um helper
   > `_orq_count(n)` que aceite floats integrais e rejeite o resto com mensagem clara.

## 6. Arquivos

- alterar `src/orqc/parser.py`, `src/orqc/ast_nodes.py`, `src/orqc/codegen.py`
- criar `tests/test_repeat.py`
- criar `tasks/execucoes/06-ext-c-repeticao.md`

## 7. Casos de teste (`tests/test_repeat.py`)

### 7.1 Execução

| # | Programa (dentro de `INICIO … FIM`) | Saída |
|---|---|---|
| 1 | `REPITA 3 VEZES IMPRIMIR "x" FIM` | `x` ×3 (3 linhas) |
| 2 | `REPITA 0 VEZES IMPRIMIR "x" FIM IMPRIMIR "fim"` | só `fim` (corpo nunca executa) |
| 3 | `REPITA 1 VEZES IMPRIMIR "x" FIM` | `x` |
| 4 | `VAR n = 2` `REPITA n VEZES IMPRIMIR n FIM` | `2` ×2 |
| 5 | `REPITA 1 + 2 VEZES IMPRIMIR "x" FIM` | `x` ×3 (expressão aritmética) |
| 6 | `VAR n = 2` `REPITA n * 2 VEZES IMPRIMIR "x" FIM` | `x` ×4 |
| 7 | `REPITA 2 VEZES SERVICO log("a") FIM` com serviço fictício | `log` chamado 2× |
| 8 | **Aninhado:** `REPITA 2 VEZES REPITA 3 VEZES IMPRIMIR "x" FIM FIM` | `x` ×6 |
| 9 | **Aninhado contando:** externo 2, interno 3, imprime `"i"` no interno e `"f"` após o interno, dentro do externo | `iii f iii f` (cada em sua linha) |
| 10 | `SE` dentro de `REPITA` e `REPITA` dentro de `SE` | combinações corretas |
| 11 | Variável criada dentro do laço visível depois do `FIM` | ok |
| 12 | Nomes de variáveis `i`, `_`, `_orq` do usuário **não** são afetados pelo laço | valores preservados |
| 13 | Dois `REPITA` em sequência no mesmo nível | ok (nomes `_orq_i0`, `_orq_i1` distintos) |

### 7.2 Teste decisivo: “contagem avaliada uma única vez” (**obrigatório**)
```
INICIO
  VAR n = 3
  REPITA n VEZES
    VAR n = n + 1
    IMPRIMIR n
  FIM
  IMPRIMIR n
FIM
```
Saída esperada: `4`, `5`, `6`, e depois `6` — **exatamente 3 iterações**, mesmo com `n` mudando no corpo.
(Uma tradução com `while` rodaria indefinidamente ou mais vezes.)

Variante 2: a contagem vem de um serviço **com efeito colateral contável** (serviço fictício `contar()` que
incrementa um contador global e retorna 2): `REPITA contar() VEZES IMPRIMIR "x" FIM` ⇒ `contar` é chamado
**uma vez** e `x` aparece 2 vezes. (Prova avaliação única.)

### 7.3 Inválidos (`OrqSyntaxError`; conferir linha/token)

| Entrada | Motivo |
|---|---|
| `REPITA 3 IMPRIMIR "x" FIM` | falta `VEZES` |
| `REPITA VEZES IMPRIMIR "x" FIM` | falta a expressão |
| `REPITA 3 VEZES FIM` | corpo vazio |
| `REPITA 3 VEZES IMPRIMIR "x"` (+ `FIM` do programa) | `REPITA` sem `FIM` |
| `REPITA 3 VEZES IMPRIMIR "x" FIM FIM` | `FIM` sobrando (vira fim do programa; falta outro) – verificar mensagem coerente |
| `VEZES IMPRIMIR "x" FIM` | `VEZES` solto |
| `REPITA 3 VEZES VEZES …` | `VEZES` duplicado |
| `REPITA 1 < 2 < 3 VEZES …` | comparação encadeada |
| `REPITA 3 + VEZES …` | operador sem operando |

### 7.4 Nomes gerados
- Gerar um programa com **3 `REPITA`** (2 aninhados + 1 irmão) e conferir que o Python tem `_orq_i0`, `_orq_i1`,
  `_orq_i2` sem repetição, e que `ast.parse` passa.

## 8. Critérios de aceite

- [ ] Tabela 7.1 e testes 7.2 passam por **execução** (incluindo as 3 iterações exatas e a avaliação única).
- [ ] Inválidos 7.3 rejeitados com linha/token.
- [ ] **0 conflitos** no parser.
- [ ] Gerador usa `for … in range(<expr>)`, sem `while`.
- [ ] `python tests/run_kit_examples.py`: registre o que passou a PASS.
- [ ] Regressão das specs 01–05 sem falhas.
- [ ] `tasks/execucoes/06-ext-c-repeticao.md` criado, com a limitação sobre contagem não inteira/negativa documentada.
