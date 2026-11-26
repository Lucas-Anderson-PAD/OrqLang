# SPEC 07 – Extensão D: reatribuição de variáveis

**Pré-requisitos:** SPEC 00–06 concluídas.
**Próxima spec:** 08 (integração, testes finais e documentação).
**Registro obrigatório:** `tasks/execucoes/07-ext-d-reatribuicao.md`.

## 1. Objetivo

Garantir (e provar com testes) que `VAR ID = expr` **também atualiza** uma variável já existente, **sem**
tabela de símbolos e **sem** declaração prévia. Esta é uma extensão **pequena e principalmente de
verificação**: a sintaxe é a mesma de `VAR`, e Python já tem a semântica de atribuição que queremos.

## 2. Requisitos do enunciado (seção 4.D)

> `VAR ID = expr` também pode atualizar uma variável já existente.
> **Não é exigida tabela de símbolos nem declaração prévia.**

Consequências:
- `VAR x = 1` seguido de `VAR x = 2` é **válido** (não é erro “já declarada”).
- `VAR x = x + 1` é **sintaticamente** válido mesmo que `x` nunca tenha sido atribuída antes; se não
  existir em tempo de execução, o Python levanta `NameError` e isso **propaga** (não é erro do compilador).
- A variável de saída de `SERVICO … -> ID` também pode reatribuir uma variável existente.
- Tipos podem mudar (`VAR x = 1` depois `VAR x = "a"`).
- Variáveis criadas/alteradas dentro de `SE`/`REPITA` **persistem depois do `FIM`** (Python não tem
  escopo de bloco). Isto é comportamento esperado e deve ser documentado.

## 3. O que implementar

Em princípio **nada novo na gramática, AST ou gerador**: o mesmo nó `VarAssign` serve para declaração e
atualização. O trabalho desta spec é:

1. **Auditar** o código existente e **garantir que NÃO existe**:
   - tabela de símbolos, checagem de “variável não declarada”, checagem de “já declarada”;
   - qualquer distinção entre declaração e atualização no parser/gerador.
   Registre o resultado da auditoria (`grep`) no log. Se existir, **remova**.
2. Escrever os testes abaixo (execução do Python gerado).
3. Se algum teste revelar bug nas specs anteriores (ex.: `REPITA` + reatribuição), **corrigir** e registrar.

## 4. Arquivos

- criar `tests/test_reassignment.py`
- criar programas em `tests/orq/valid/`: `reatribuicao_contador.orq`, `reatribuicao_acumulador.orq`,
  `reatribuicao_fibonacci.orq` (cada um com `.esperado.txt`) — contam para os “≥ 5 programas de teste” do entregável.
- criar `tasks/execucoes/07-ext-d-reatribuicao.md`

## 5. Casos de teste (`tests/test_reassignment.py`)

### 5.1 Execução

| # | Programa | Saída |
|---|---|---|
| 1 | `VAR x = 1` `VAR x = 2` `IMPRIMIR x` | `2` |
| 2 | `VAR x = 1` `VAR x = x + 1` `VAR x = x * 10` `IMPRIMIR x` | `20` |
| 3 | Troca de tipo: `VAR x = 1` `VAR x = "a"` `IMPRIMIR x` | `a` |
| 4 | **Acumulador:** `VAR soma = 0` `REPITA 5 VEZES VAR soma = soma + 2 FIM` `IMPRIMIR soma` | `10` |
| 5 | **Contador com `SE`:** `VAR c = 0` `REPITA 6 VEZES SE c < 3 ENTAO VAR c = c + 1 FIM FIM` `IMPRIMIR c` | `3` |
| 6 | **Fibonacci:** `VAR a = 0` `VAR b = 1` `REPITA 7 VEZES` `VAR t = a + b` `VAR a = b` `VAR b = t` `FIM` `IMPRIMIR a` | `13` |
| 7 | Saída de serviço reatribuindo: `VAR x = 5` `SERVICO dobro(x) -> x` `IMPRIMIR x` (serviço fictício `dobro`) | `10` |
| 8 | Variável nascida dentro do `SE` visível depois: `SE VERDADEIRO ENTAO VAR y = 7 FIM` `IMPRIMIR y` | `7` |
| 9 | Variável nascida dentro do `REPITA` visível depois: `REPITA 1 VEZES VAR z = 9 FIM` `IMPRIMIR z` | `9` |
| 10 | Reatribuição com expressão complexa: `VAR a = 2` `VAR a = -(a + 1) * a` `IMPRIMIR a` | `-6` |
| 11 | Reatribuir em ambos os ramos de um `SE/SENAO` | valor do ramo executado |
| 12 | Reatribuir em `REPITA` aninhado (ex.: tabuada em acumulador) | valor correto |

### 5.2 Comportamento de “não validar” (**obrigatório**)
- `VAR x = x + 1` (sem `x` antes) → **transpila com sucesso** (exit 0) e gera `x = x + 1`;
  executar o `.py` gera `NameError` (propagado, não é tratado pelo compilador).
- `IMPRIMIR y` com `y` nunca atribuída → transpila com sucesso; `NameError` só em execução.
- Dois `VAR x = …` seguidos **não** geram aviso nem erro no compilador (nenhuma saída em stderr).

### 5.3 Inválidos (continuam sendo erros **sintáticos**)
`VAR = 3` · `VAR 3 = 3` · `VAR x := 3` (`:` é caractere ilegal → erro **léxico**) · `VAR x = ` · `VAR VAR = 1`
(`VAR` é reservada, não pode ser nome) · `VAR SE = 1` · `VAR x == 3` (token inesperado `EQ`).

## 6. Critérios de aceite

- [ ] Todos os testes de 5.1 e 5.2 passam; 5.3 rejeita com linha/token.
- [ ] Auditoria registrada: **sem** tabela de símbolos / sem diagnóstico semântico no código.
- [ ] 3 programas `.orq` novos em `tests/orq/valid/` com saídas esperadas.
- [ ] Regressão (specs 01–06) sem falhas.
- [ ] `python tests/run_kit_examples.py`: registrar estado (esperado: todos exceto `PARALELO` em PASS, se o kit os tiver).
- [ ] `tasks/execucoes/07-ext-d-reatribuicao.md` criado.

## 7. Complemento de usabilidade (fora do enunciado)

Além dos requisitos desta SPEC, a CLI aceita `-` como arquivo de entrada para ler código OrqLang
da entrada padrão. Isso permite digitar ou colar o programa no terminal e executá-lo com:

```bash
PYTHONPATH=src python -m orqc - --run --kit-root OrqLang_Kit
```

Finalize a entrada com `Ctrl+D` em terminais Unix. Esse recurso é uma conveniência adicional; não
faz parte dos requisitos de reatribuição nem do enunciado original.
