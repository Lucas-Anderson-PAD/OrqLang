# SPEC 01 – Analisador léxico (lexer)

**Pré-requisitos:** SPEC 00 concluída (`src/orqc/errors.py` existe, PLY instalado).
**Próxima spec:** 02 (AST + parser base).
**Registro obrigatório:** `tasks/execucoes/01-lexer.md`.
**Peso na avaliação:** 15% (tokens, comentários, erros léxicos).

## 1. Objetivo

Implementar `src/orqc/lexer.py` com **PLY (`ply.lex`)** reconhecendo **todos os tokens da linguagem até a
extensão D** (já inclui operadores, comparações, parênteses, `SE/ENTAO/SENAO`, `REPITA/VEZES`), para
não precisar mexer no lexer nas specs seguintes. Também reservar `PARALELO` (bônus), que será
reconhecido como token mas **rejeitado pelo parser** por enquanto.

Referência no material da disciplina: slides de ER e AFD (cada token é uma expressão regular → AFD),
slide “Seu próprio yylex()” (o lexer entrega tokens ao parser; `0` = fim da entrada, erro = ilegal).

## 2. Especificação léxica

### 2.1 Regras gerais (do enunciado)
- Espaços e quebras de linha **separam tokens**, mas **não delimitam comandos**.
- Comentário: `#` até o fim da linha → **ignorado** (não gera token).
- **Palavras reservadas são sensíveis a maiúsculas/minúsculas** e devem ser escritas como mostrado:
  `inicio` e `Fim` são **identificadores**, não reservadas.

### 2.2 Palavras reservadas (cada uma é um tipo de token com o mesmo nome)

`INICIO  FIM  VAR  SERVICO  IMPRIMIR  VERDADEIRO  FALSO  SE  ENTAO  SENAO  REPITA  VEZES  PARALELO`

> `E`, `OU`, `NAO` (operadores lógicos opcionais) **não** são reservadas nesta fase. Continuam sendo `ID`.

### 2.3 Tokens com valor

| Token | Regex (referência) | Valor (`t.value`) | Observações |
|---|---|---|---|
| `ID` | `[A-Za-z_][A-Za-z0-9_]*` | `str` | “iniciados por letra ou sublinhado”. **Só ASCII** nesta versão. Se o lexema estiver em `reserved`, o tipo vira a palavra reservada. |
| `NUM` | `\d+\.\d+` ou `\d+` (tentar o decimal primeiro) | `float` se tiver `.`, senão `int` | **Sem sinal** no token (o `-` é operador). `007` vira `7`; `2.50` vira `2.5`. `.5`, `5.` **não** são NUM (o `.` solto será caractere ilegal). |
| `STR` | `"[^"\n]*"` | conteúdo **sem** as aspas externas | Aspas duplas, uma linha só. **Sem processamento de escapes** (a `\` é caractere comum). Se os exemplos do kit usarem escapes, ver SPEC 00 → perguntar ao usuário. |

> Por que converter `NUM` no lexer: Python **não aceita** `007` como literal inteiro; o gerador
> imprimirá `repr(valor)`, que é sempre válido.

### 2.4 Operadores e delimitadores

| Token | Lexema | | Token | Lexema |
|---|---|---|---|---|
| `ASSIGN` | `=` | | `PLUS` | `+` |
| `EQ` | `==` | | `MINUS` | `-` |
| `NE` | `!=` | | `TIMES` | `*` |
| `LT` | `<` | | `DIVIDE` | `/` |
| `LE` | `<=` | | `LPAREN` | `(` |
| `GT` | `>` | | `RPAREN` | `)` |
| `GE` | `>=` | | `COMMA` | `,` |
| `ARROW` | `->` | | | |

**Maior casamento (maximal munch):** `==`, `!=`, `<=`, `>=`, `->` devem vencer `=`, `<`, `>`, `-`.
No PLY, tokens definidos por *string* são ordenados por tamanho decrescente da regex (então `==` vence
`=`); tokens por *função* seguem a ordem de definição. **Teste isso explicitamente** (seção 5).
`!` sozinho **não** é token válido ⇒ erro léxico.

### 2.5 Ignorados
- `t_ignore = ' \t\r'` (espaço, tab, CR – suporta arquivos com CRLF).
- Comentário: `t_ignore_COMMENT = r'\#[^\n]*'`.
- Quebra de linha: função `t_newline` que faz `t.lexer.lineno += len(t.value)`.
- Ao ler o arquivo, use `encoding='utf-8-sig'` (descarta BOM) — isso é responsabilidade do CLI/loader,
  mas o lexer deve funcionar com `str` que comece sem BOM.

### 2.6 Erros léxicos (sem recuperação)
`t_error(t)` **não pode** simplesmente pular o caractere. Deve levantar `OrqLexError` com **linha e
coluna (1-based)** do problema:
- caractere ilegal (`@`, `$`, `!` isolado, `.`, `&`, `;`, `{`, `[`, `'`, acentos fora de strings etc.):
  `caractere ilegal '@'`
- se o caractere ilegal for `"`: `string não terminada` (a regex de `STR` não casou porque faltou o
  fechamento na mesma linha).

Calcule a coluna com um helper `find_column(source, lexpos)` (posição desde o último `\n`, + 1).
Formato final da mensagem (via `OrqError.format(arquivo)` ou equivalente):
`<arquivo>: Erro léxico (linha 3, coluna 7): caractere ilegal '@'`

## 3. API pública do módulo

```python
# src/orqc/lexer.py
tokens = (...)                       # tupla exigida pelo PLY
reserved = {"INICIO": "INICIO", ...}  # dict palavra -> tipo

def build_lexer():                   # retorna um lexer NOVO (lineno = 1) a cada chamada
def find_column(source: str, lexpos: int) -> int
def tokenize(source: str) -> list:   # lista de objetos simples: type, value, line, column
```

- Nada de estado global compartilhado entre chamadas: dois `tokenize()` seguidos devem dar linhas
  corretas (cada um começa na linha 1).
- Execução de depuração: `PYTHONPATH=src python -m orqc.lexer arquivo.orq` imprime **um token por linha**:
  `LINHA:COL  TIPO  valor` (ex.: `3:5  ID  'preco'`). Em erro léxico: mensagem no formato da 2.6 em
  `stderr` e código de saída `1`. (O CLI final com `--tokens` será feito na SPEC 03, reaproveitando `tokenize`.)

## 4. Arquivos

- criar `src/orqc/lexer.py`
- criar `tests/test_lexer.py` (unittest)
- criar `tasks/execucoes/01-lexer.md`

## 5. Casos de teste obrigatórios (`tests/test_lexer.py`)

### 5.1 Sequências de tokens (entrada → tipos esperados)

| Entrada | Tipos esperados |
|---|---|
| `INICIO FIM` | `INICIO FIM` |
| `inicio Fim` | `ID ID` (case-sensitive) |
| `VAR x = 10` | `VAR ID ASSIGN NUM` (valor `10`, `int`) |
| `VAR p = 2.5` | `... NUM` com valor `2.5` (`float`) |
| `007` / `2.50` | `NUM(7)` / `NUM(2.5)` |
| `"Ana # não é comentário"` | `STR` com valor `Ana # não é comentário` |
| `""` | `STR` com valor `''` |
| `x # comentário até o fim` | `ID` (comentário some) |
| `# só comentário` | nenhum token |
| `a==b a!=b a<=b a>=b a<b a>b a=b` | `ID EQ ID  ID NE ID  ID LE ID  ID GE ID  ID LT ID  ID GT ID  ID ASSIGN ID` |
| `SERVICO f(x) -> y` | `SERVICO ID LPAREN ID RPAREN ARROW ID` |
| `x->y` | `ID ARROW ID` (sem espaços) |
| `5-3` | `NUM MINUS NUM` (NUM **não** carrega sinal) |
| `a - >b` | `ID MINUS GT ID` (com espaço não é ARROW) |
| `1+2*3/4` | `NUM PLUS NUM TIMES NUM DIVIDE NUM` |
| `f(1, "a", VERDADEIRO, FALSO)` | `ID LPAREN NUM COMMA STR COMMA VERDADEIRO COMMA FALSO RPAREN` |
| `SE ENTAO SENAO REPITA VEZES PARALELO` | os 6 tipos homônimos |
| `_x abc_9 A1` | `ID ID ID` |
| `9x` | `NUM ID` (o lexer aceita; quem rejeita é o parser) |
| `E OU NAO` | `ID ID ID` |

### 5.2 Linhas e colunas
- Programa de 5 linhas com linhas em branco e comentários no meio: cada token com `line` correto.
- Primeiro token na coluna 1; token após 4 espaços na coluna 5.
- Arquivo com `\r\n`: mesmas linhas/colunas do equivalente com `\n`.
- Duas chamadas consecutivas a `tokenize` começam ambas na linha 1.

### 5.3 Erros (cada um deve levantar `OrqLexError` com `line` e `column` corretos)

| Entrada | Esperado |
|---|---|
| `VAR x = 3 @` | ilegal `'@'` na linha 1, coluna 11 |
| `INICIO\n  VAR x = $` | linha 2 |
| `x ! y` | ilegal `'!'` |
| `"sem fechar` | `string não terminada`, linha 1, coluna 1 |
| `a = "abc\ndef"` | `string não terminada` (string não atravessa linha) |
| `1.` ou `.5` | ilegal `'.'` |
| `a ; b`, `{`, `[`, `'a'` | ilegal |

## 6. Critérios de aceite

- [ ] `PYTHONPATH=src python -m unittest tests.test_lexer -v` com **todos** os casos acima passando (cole a saída em `tasks/execucoes/01-lexer.md`).
- [ ] Todos os `.orq` válidos de `OrqLang_Kit/exemplos/` **tokenizam sem erro** (inclusive o de `PARALELO`):
      rode `PYTHONPATH=src python -m orqc.lexer OrqLang_Kit/exemplos/<x>.orq` em cada um e registre o resultado.
- [ ] Os `.orq` inválidos com **caractere ilegal** dos exemplos ou testes do kit falham com erro léxico
      e linha correta (registre quais).
- [ ] Nenhum token é gerado para comentários; `#` dentro de string não vira comentário.
- [ ] Nenhum warning do PLY no `stderr` ao construir o lexer.
- [ ] Mensagens seguem o padrão da seção 2.6.
- [ ] `tasks/execucoes/01-lexer.md` criado.

## 7. Armadilhas conhecidas

- Esquecer de zerar `lineno` ao criar o lexer ⇒ linhas erradas na 2ª execução.
- Colocar `t_ignore_COMMENT` depois de regras que casem `#` (não há, mas confirme).
- Deixar o `t_error` do PLY padrão (pula o caractere e imprime algo) ⇒ erro silencioso.
- `r'\-\>'` vs `r'\-'`: confira a ordem de casamento com o teste `x->y`.
