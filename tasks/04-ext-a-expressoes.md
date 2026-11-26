# SPEC 04 – Extensão A: expressões (aritmética, comparações, parênteses, unário)

**Pré-requisitos:** SPEC 00–03 concluídas (MVP 0 funcionando).
**Próxima spec:** 05 (Extensão B – condicional).
**Registro obrigatório:** `tasks/execucoes/04-ext-a-expressoes.md`.

## 1. Objetivo

Substituir `expr : atomo` por uma hierarquia de **níveis de precedência** na gramática, acrescentar
`BinOp`/`UnaryOp` à AST e fazer o gerador emitir Python **semanticamente idêntico** (parênteses corretos).
O lexer **já** reconhece todos os operadores (SPEC 01) — não deve ser necessário mexer nele.

Referência no material: slides *Técnicas de Projeto de Gramáticas → “Descrevendo Expressões Aritméticas”*
(precedência obtida **por níveis de não-terminais**: `E → E B T | T`, `T → T P F | F`, `F → x | (E)`),
e *LLC → Ambiguidade* (`E → a | EAE` é ambígua — **não** usar esse estilo). Aqui usamos LALR, então
**recursão à esquerda é a forma natural** de obter associatividade à esquerda.

## 2. Requisitos do enunciado (seção 4.A)

Precedência, da **menor** para a **maior**:

| Nível | Operadores | Associatividade |
|---|---|---|
| 1 (menor) | comparações `==  !=  <  <=  >  >=` | **não associativas** (sem encadeamento) |
| 2 | `+  -` (binários) | esquerda |
| 3 | `*  /` | esquerda |
| 4 | `-` **unário** (sinal negativo) | prefixo |
| 5 (maior) | valores, identificadores, `( expr )` | — |

- **Não são aceitas comparações encadeadas**: `1 < x < 10` é **erro sintático**.
- `/` segue Python: `5 / 2` → `2.5`. Comparações produzem booleanos.
- Exemplos do enunciado: `2 + 3 * 4` = 14; `(2 + 3) * 4` = 20; `10 - 3 - 2` = 5; `-5 + 8` = 3; `-2 * 3` = `(-2) * 3`.
- Unário: aplicado a um valor ou expressão: `-5`, `-preco`, `-(2 + 3)`.
- **Fora de escopo**: unário `+`, `**`, `%`, `//`, operadores lógicos `E/OU/NAO` (opcionais; não implementar agora).

## 3. Gramática (BNF para PLY)

Substitua a produção `expr : atomo` por:

```
expr        : comparacao
comparacao  : soma
            | soma EQ soma
            | soma NE soma
            | soma LT soma
            | soma LE soma
            | soma GT soma
            | soma GE soma
soma        : soma PLUS termo
            | soma MINUS termo
            | termo
termo       : termo TIMES unario
            | termo DIVIDE unario
            | unario
unario      : MINUS unario
            | atomo
atomo       : ID | NUM | STR | VERDADEIRO | FALSO
            | LPAREN expr RPAREN
```

Por que isto resolve o enunciado **sem** `precedence = (...)`:
- `comparacao` aceita **no máximo um** operador de comparação entre dois `soma` ⇒ `a < b < c` não faz parse.
- `soma`/`termo` recursivos à esquerda ⇒ `10 - 3 - 2` = `(10 - 3) - 2`.
- `unario` é mais forte que `*`: `-2 * 3` = `(-2) * 3`. `MINUS unario` permite `- - 4` (decisão: aceito).
- Parênteses reabrem `expr` completo, então `(a < b) == c` é aceito (e **não** é encadeamento).

Pontos de atenção (devem continuar **0 conflitos** no teste de conflitos da SPEC 02):
- `-` aparece como binário (`soma`) e unário (`unario`); a distinção é pela posição (após operando = binário;
  início de operando = unário). Sem delimitador entre comandos, `IMPRIMIR a` seguido de comando novo nunca
  começa com `-` ou `(`, porque comandos começam com palavra reservada ⇒ sem ambiguidade.
- `PLUS` unário **não existe** ⇒ `+ 3` é erro sintático.
- Argumentos de `SERVICO` e demais usos de `expr` ganham os novos operadores automaticamente.

## 4. AST

Acrescentar em `src/orqc/ast_nodes.py`:
```python
@dataclass
class BinOp:    op: str; left: object; right: object    # op ∈ {"+","-","*","/","==","!=","<","<=",">",">="}
@dataclass
class UnaryOp:  op: str; operand: object                # op == "-"
```
`( expr )` **não** cria nó (a estrutura da árvore já registra o agrupamento).
Atualize `dump_ast`.

## 5. Gerador: parênteses mínimos e corretos

Python tem a **mesma ordem de precedência** para esses operadores, **mas** Python *encadeia* comparações
(`a < b < c`) e o nosso AST pode ter `(a < b) < c`. Se o gerador não preservar os parênteses, o
significado muda. Use **geração com nível de precedência**:

```
prec: comparação = 1, soma = 2, termo(* /) = 3, unário = 4, átomo = 5

gen(node, min_prec):  s = texto do nó; se prec(node) < min_prec: devolver "(" + s + ")"
  BinOp comparação:   gen(left, 2)  op  gen(right, 2)      # comparação dentro de comparação SEMPRE ganha parênteses
  BinOp + e -:        gen(left, 2)  op  gen(right, 3)      # filho direito do mesmo nível ganha parênteses (a - (b - c))
  BinOp * e /:        gen(left, 3)  op  gen(right, 4)
  UnaryOp:            "-" + gen(operand, 5)                # operando não-átomo ganha parênteses: -(a + b), -(-x), -(a * b)
  átomos:             nunca parênteses
```
Separe operadores por **um espaço** (`a + b`), exceto o unário (`-x`).

### Regras que **não** podem ser quebradas
1. Preservar exatamente a estrutura da AST (inclusive `a - (b - c)` e `a / (b / c)`; **não** simplificar).
2. Comparação como operando direto de outra comparação ⇒ **sempre** entre parênteses (evita encadeamento do Python).
3. Números: `repr(valor)`; strings: `repr(valor)` (já da SPEC 03).

## 6. Arquivos

- alterar `src/orqc/parser.py`, `src/orqc/ast_nodes.py`, `src/orqc/codegen.py`
- criar `tests/test_expressions.py`
- criar `tasks/execucoes/04-ext-a-expressoes.md`
- (lexer **não** deve precisar de alteração; se precisar, registre o motivo)

## 7. Casos de teste (`tests/test_expressions.py`)

Cada caso: gerar Python para `INICIO IMPRIMIR <expr> FIM`, validar com `ast.parse`, **executar** o código
gerado (stdout) e comparar com o valor esperado. A coluna “Python recomendado” é só referência de forma;
os testes **obrigatórios de texto** estão marcados com ★.

### 7.1 Valores (execução)

| OrqLang | Saída esperada (`print`) | Python recomendado |
|---|---|---|
| `2 + 3 * 4` | `14` | `2 + 3 * 4` |
| `(2 + 3) * 4` | `20` | `(2 + 3) * 4` |
| `10 - 3 - 2` | `5` | `10 - 3 - 2` |
| ★ `10 - (3 - 2)` | `9` | `10 - (3 - 2)` |
| `-5 + 8` | `3` | `-5 + 8` |
| `-2 * 3` | `-6` | `-2 * 3` |
| `-(2 + 3)` | `-5` | `-(2 + 3)` |
| `-(2 * 3)` | `-6` | `-(2 * 3)` |
| `2 * -3` | `-6` | `2 * -3` |
| `1 - -1` | `2` | `1 - -1` |
| `- - 4` | `4` | `-(-4)` |
| `5 / 2` | `2.5` | `5 / 2` |
| `8 / 2 / 2` | `2.0` | `8 / 2 / 2` |
| ★ `8 / (2 / 2)` | `8.0` | `8 / (2 / 2)` |
| `2 * (3 + 4) * 5` | `70` | `2 * (3 + 4) * 5` |
| `7 - 2 * 3 + 1` | `2` | `7 - 2 * 3 + 1` |
| `((1))` | `1` | `1` |
| `2.5 * 2` | `5.0` | `2.5 * 2` |
| `1 < 2` | `True` | `1 < 2` |
| `2 < 1` | `False` | |
| `3 >= 3` | `True` | |
| `2 != 2` | `False` | |
| `1 + 1 == 2` | `True` | `1 + 1 == 2` (comparação de menor precedência) |
| ★ `(1 < 2) == VERDADEIRO` | `True` | `(1 < 2) == True` (**parênteses obrigatórios**) |
| ★ `(1 < 2) < 3` | `True` | `(1 < 2) < 3` (`True < 3`; sem encadeamento) |
| `"a" + "b"` | `ab` | `'a' + 'b'` |
| `VERDADEIRO == FALSO` | `False` | |

### 7.2 Com variáveis
```
INICIO
  VAR x = 2
  VAR y = 3
  IMPRIMIR -x * y        → -6
  IMPRIMIR x + y * x     → 8
  IMPRIMIR (x + y) * x   → 10
  IMPRIMIR x * y == 6    → True
  SERVICO f(x + 1, -y, x < y)   # gera f(x + 1, -y, x < y); testar com serviço fictício que imprime os args
FIM
```

### 7.3 Inválidos (todos `OrqSyntaxError`; conferir linha/token)

| Entrada (`INICIO IMPRIMIR … FIM`) | Motivo |
|---|---|
| `1 < x < 10` | **comparação encadeada** (erro no segundo `<`) |
| `1 == 2 == 3` | encadeada |
| `1 < 2 > 0` | encadeada |
| `a == b != c` | encadeada |
| `1 +` | operador sem operando direito (`FIM` inesperado) |
| `* 2` | operador sem operando esquerdo |
| `2 * * 3` | dois operadores seguidos |
| `1 + + 2` / `+ 3` | unário `+` não existe |
| `(1 + 2` | parêntese não fechado |
| `1 + 2)` | parêntese sobrando |
| `()` | parênteses vazios |
| `1 2` | falta operador |
| `1 <` / `< 1` | comparação sem operando |
| `VAR x = 3 *` (e `FIM`) | operador sem operando em `VAR` |
| `SERVICO f(1 +)` | operador sem operando em argumento |
| `1 -> 2` | `->` fora de lugar |

### 7.4 Regressão
Todos os testes das specs 01–03 continuam passando. O runner dos exemplos do kit
(`python tests/run_kit_examples.py`) é executado de novo: registre quais exemplos **passaram a PASS**.

## 8. Critérios de aceite

- [ ] Todos os casos de 7.1 (valor) e 7.2 passam por **execução**, e os casos ★ também por **texto**.
- [ ] Todos os inválidos de 7.3 falham com `OrqSyntaxError` com linha e token.
- [ ] **0 conflitos** no teste de conflitos do parser.
- [ ] Sem `precedence = ...` no parser (precedência por níveis de não-terminais).
- [ ] Nenhum teste anterior quebrou; exemplos do kit que dependiam só de expressões agora PASS.
- [ ] `tasks/execucoes/04-ext-a-expressoes.md` criado, incluindo a **tabela de precedência final** e a gramática final de `expr`.

## 9. Dúvidas para perguntar ao usuário (se ocorrerem)

- Algum exemplo do kit usa `- - x`, `+x`, `**`, `%` ou comparação encadeada **válida**?
- Algum `.esperado.txt` imprime booleanos como `VERDADEIRO`/`FALSO` em vez de `True`/`False`?
