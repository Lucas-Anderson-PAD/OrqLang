# Instruções permanentes do projeto OrqLang (INF1022 – Trabalho Final 2026.2)

> **Onde colocar:** copie este arquivo para `.github/copilot-instructions.md` na raiz do repositório
> (o Copilot lê esse arquivo automaticamente em todas as conversas). A tarefa `00` também pede
> que isso seja feito caso ainda não exista.

## 1. O que é o projeto

Estamos construindo o **front-end de um compilador (transpilador)** para a linguagem **OrqLang**,
uma DSL de orquestração de tarefas e serviços. O programa recebe um arquivo `.orq` e gera um
arquivo `.py` executável que usa `from runtime.servicos import *`.

```
arquivo.orq --> [lexer + parser + gerador] --> arquivo.py  (executa com runtime.servicos)
```

- O que é avaliado: **análise léxica, análise sintática, geração de Python e rejeição de programas
  inválidos**. A implementação dos serviços **não** faz parte do trabalho (vem pronta do professor).
- Escopo atual: **gramática inicial + extensões obrigatórias A (expressões), B (condicional),
  C (repetição) e D (reatribuição)**. Fora de escopo por enquanto: bônus `PARALELO`, operadores
  lógicos `E`/`OU`/`NAO`, relatório final e ZIP de entrega.

## 2. Fonte da verdade e hierarquia

1. **O enunciado** (`enunciado/INF1022_Trabalho_Final_OrqLang_2026_2.pdf`) manda em tudo.
2. Depois, os arquivos somente-leitura do kit do professor (`OrqLang_Kit/exemplos/`,
   `OrqLang_Kit/testes/*.esperado.txt`, docs do kit).
3. Depois, as especificações numeradas (`tasks/NN-*.md`).
4. Se uma spec contradisser o enunciado ou o kit: **siga o enunciado/kit, registre a divergência
   em `tasks/execucoes/` e avise o usuário no chat**. Nunca “resolva em silêncio”.

## 3. Regras invioláveis

- **Não modifique** nada que pertença ao professor: arquivos dentro de `OrqLang_Kit/` e o PDF do
  enunciado. O kit é somente leitura para nós.
- **Não substitua o analisador por regex sobre o programa inteiro.** Use **PLY** (`ply==3.11`):
  `ply.lex` para o lexer e `ply.yacc` (LALR(1)) para o parser. Regex só para definir tokens.
- O **gerador não pode ter regras específicas para nomes de serviços** (`buscar_usuario`, etc.).
  Qualquer `ID` válido é uma função Python chamada pelo mesmo nome.
- **Sem tabela de símbolos e sem validação semântica** (existência de variável, tipos, número de
  argumentos, etc.). O enunciado diz explicitamente que não é necessário. Erros de execução
  (NameError, TypeError, ZeroDivisionError…) simplesmente propagam.
- **Sem recuperação de erros**: no primeiro erro léxico ou sintático, aborta com mensagem clara.
  Nunca grave um `.py` parcial quando houver erro.
- Dependências: apenas biblioteca padrão do Python + `ply==3.11`.
- Não invente requisitos. Se algo estiver ambíguo, **pare e pergunte** (ver seção 7).

## 4. Convenções de código

- Python 3.8+ (use a versão do Codespace; evite sintaxe mais nova que 3.8 sem necessidade).
- Pacote do compilador: `src/orqc/`, fora do kit. O material do professor fica isolado em
  `OrqLang_Kit/`; ao executar Python gerado, inclua essa pasta em `PYTHONPATH` para resolver
  `runtime.servicos`.
- Identificadores de código (classes, funções, variáveis) em **inglês**; **comentários, docstrings,
  mensagens de erro e documentação em português**.
- Type hints e `dataclasses` para os nós da AST. Funções pequenas e com docstring curta.
- Nomes de tokens exatamente como as palavras reservadas do enunciado (`INICIO`, `FIM`, `VAR`…).
- Mensagens de erro para o usuário, padrão fixo:
  - `<arquivo>: Erro léxico (linha L, coluna C): <descrição>`
  - `<arquivo>: Erro sintático (linha L, coluna C): <descrição>` (inclui o token inesperado)
  - Erros são exceções (`OrqLexError`, `OrqSyntaxError`, ambas filhas de `OrqError`) que o CLI captura.
- Códigos de saída do CLI: `0` sucesso · `1` erro léxico/sintático · `2` uso incorreto / arquivo inexistente.

## 5. Estrutura de pastas alvo

```
<raiz-do-repositório>/
├── OrqLang_Kit/             # Kit original do professor – não mexer
│   ├── runtime/
│   ├── exemplos/
│   ├── testes/               # Inclui *.esperado.txt e testes do runtime
│   ├── docs/
│   └── README.md
├── src/
│   └── orqc/                 # Nosso compilador
│       ├── __init__.py
│       ├── __main__.py      # python -m orqc ...
│       ├── errors.py        # OrqError, OrqLexError, OrqSyntaxError
│       ├── lexer.py
│       ├── ast_nodes.py
│       ├── parser.py
│       ├── codegen.py
│       └── cli.py
├── tests/                    # Nossos testes (unittest)
│   ├── test_*.py
│   └── run_kit_examples.py  # executa exemplos de OrqLang_Kit/
├── tasks/                    # Especificações fornecidas
│   ├── NN-*.md
│   └── execucoes/            # Registros das tarefas concluídas
├── enunciado/                # PDF do projeto
├── requirements.txt          # ply==3.11
└── README.md
```

O código do compilador, os testes desenvolvidos e os registros de execução ficam fora de
`OrqLang_Kit/`. Os programas Python gerados importam `runtime.servicos` do kit e devem ser
executados com `PYTHONPATH=OrqLang_Kit` a partir da raiz do repositório.

## 6. REGRA OBRIGATÓRIA: registro em `tasks/execucoes/`

**Ao terminar cada tarefa/spec, crie (ou atualize) um arquivo em `tasks/execucoes/`** descrevendo
tudo o que foi feito. Se as pastas `tasks/execucoes/` não existirem, **crie-as**.

- Nome: `tasks/execucoes/NN-slug.md`, com o mesmo número da spec (ex.:
  `tasks/execucoes/01-lexer.md`). As especificações originais permanecem como `tasks/NN-*.md`.
- Se a tarefa for refeita/ajustada depois, **atualize o mesmo arquivo** (adicione uma seção
  “Revisão N”) em vez de criar outro.
- Conteúdo mínimo (use este modelo):

```markdown
# Tarefa NN – <título>

- **Spec:** tasks/NN-....md
- **Data:** AAAA-MM-DD
- **Status:** concluída | parcial | bloqueada

## Resumo
O que foi feito, em 3–6 linhas.

## Arquivos criados/alterados
- `caminho/arquivo.py` – o que contém / o que mudou

## Decisões tomadas
- Decisão e motivo (principalmente onde a spec deixava margem).

## Como testar
Comandos exatos executados e a **saída real** colada (não resumida).

## Resultado dos testes
Tabela ou lista: caso → PASS/FAIL. Totais.

## Divergências, dúvidas e pendências
- Qualquer divergência spec × enunciado/kit, perguntas ao usuário, limitações conhecidas.

## Mensagem de commit sugerida
`feat(lexer): ...`
```

- **Nunca escreva “testes passaram” sem ter rodado.** Cole a saída real dos comandos.
- Ao final da resposta no chat, resuma em poucas linhas e aponte o arquivo de `tasks/execucoes/` gerado.

## 7. Quando tiver dúvida

Pare e pergunte ao usuário (em português, objetivamente, com a sua sugestão de resposta padrão)
quando houver: ambiguidade no enunciado, conflito entre exemplos do kit e a gramática, saída
esperada diferente do que o gerador produz, ou necessidade de alterar arquivos do professor.
Registre a dúvida também em `tasks/execucoes/` na seção “Divergências, dúvidas e pendências”.

## 8. Fluxo de trabalho padrão para cada spec

1. Leia a spec inteira e o enunciado; confirme pré-requisitos (specs anteriores concluídas).
2. Escreva/ajuste os **testes primeiro** (ou junto), conforme a tabela de casos da spec.
3. Implemente em `src/`. Rode `PYTHONPATH=src python -m unittest discover -s tests -v`.
4. Confira todos os **critérios de aceite** da spec, um por um.
5. Se validar um programa Python gerado com o runtime do professor, use
   `PYTHONPATH=OrqLang_Kit`. Escreva o registro em `tasks/execucoes/` e informe o usuário.
