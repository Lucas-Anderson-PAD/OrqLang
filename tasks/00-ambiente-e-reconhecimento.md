# SPEC 00 – Ambiente e reconhecimento do kit

**Pré-requisitos:** nenhum. **Próxima spec:** 01 (Lexer).
**Registro obrigatório:** `tasks/execucoes/00-ambiente-e-reconhecimento.md` (modelo em `tasks/copilot-instructions.md`, seção 6).

## 1. Objetivo

Antes de escrever qualquer linha do compilador, entender **exatamente** o que o professor forneceu
(`orqlang-kit`), deixar o ambiente pronto e criar o esqueleto do projeto. Esta spec **não implementa
lexer nem parser**.

## 2. Contexto

O enunciado diz que o kit contém `runtime/servicos.py`, `runtime/orqlang_runtime.py` (bônus),
documentação, `exemplos/` e `testes/` (com arquivos `*.esperado.txt`). O enunciado **não** diz como
os arquivos estão nomeados nem a estrutura exata, então precisamos descobrir. O programa Python
gerado deve ser executado **com a raiz do kit no `PYTHONPATH`**.

## 3. Escopo

**Dentro:** inspeção do repositório, leitura dos arquivos do professor, inventário dos exemplos,
configuração do ambiente Python, esqueleto de pastas, `.gitignore`, `requirements.txt`, cópia das
instruções do Copilot.
**Fora:** qualquer código de lexer/parser/gerador; modificar arquivos do professor.

## 4. Passos

### 4.1 Descobrir a estrutura
1. Liste a árvore do workspace (2–3 níveis). Localize: o PDF do enunciado, `runtime/`, `exemplos/`,
   `testes/`, documentação do kit. Defina a **raiz do kit** = diretório que contém `runtime/servicos.py`.
2. Registre a árvore e a raiz do kit no log.

### 4.2 Ler o que o professor entregou (somente leitura)
1. Leia **toda** a documentação do kit (README, docs).
2. Leia `runtime/servicos.py`: liste cada função pública (nome, parâmetros, o que retorna, se tem
   efeito colateral como `print`, `sleep`, aleatoriedade, estado global). **Isso afeta como comparamos saídas.**
3. Apenas **observe** `runtime/orqlang_runtime.py` (é do bônus; não usar agora).
4. Verifique se o kit traz algum script de teste/execução (ex.: runner) e como é usado.

### 4.3 Inventário dos exemplos e testes
Leia **cada** arquivo `.orq` em `exemplos/` e o respectivo `.esperado.txt` em `testes/`.
Produza no log uma tabela:

| exemplo (.orq) | esperado (.txt) | usa… VAR / SERVICO (com `->`?) / IMPRIMIR / operadores / comparações / `SE`/`SENAO` / `REPITA` / `PARALELO` / strings / decimais / comentários `#` | é inválido de propósito? |
|---|---|---|---|

Também registre, **procurando ativamente por estas armadilhas**:
- strings contendo `\`, `\"`, `#`, acentos, ou espaços;
- números como `007`, `.5`, `5.`, `1e3`;
- `INICIO`/blocos **vazios** (ex.: `SE … ENTAO FIM`);
- unário `+`, `--x`, `NAO`/`E`/`OU`;
- identificadores com acento ou que coincidam com palavras reservadas do Python;
- saídas esperadas que mostrem booleanos (`True` ou `VERDADEIRO`?) e floats (`180.0`);
- qualquer sintaxe **não prevista** na gramática do enunciado.
Cada achado que contradiga as specs ⇒ registrar em “Divergências” **e perguntar ao usuário**.

### 4.4 Validar o runtime manualmente
Escreva (fora de `exemplos/`) um script Python equivalente ao “Exemplo completo” da seção 7 do
enunciado (o do `SE total >= 150`), por exemplo em `out/manual_exemplo_completo.py`, e execute:
```bash
PYTHONPATH=<raiz-do-kit> python out/manual_exemplo_completo.py
```
A saída esperada é `180.0`. Se o resultado for diferente, descubra por quê (versão dos serviços,
dependência faltando) e registre.

### 4.5 Ambiente Python
1. Registre `python --version`. (Use a versão do ambiente; o projeto deve rodar em 3.8+.)
2. Crie `requirements.txt` com `ply==3.11` e instale (`pip install -r requirements.txt`).
   Confirme: `python -c "import ply; print(ply.__version__)"`.
3. Crie `.gitignore` incluindo: `__pycache__/`, `*.pyc`, `out/`, `parser.out`, `parsetab.py`,
   `parser_tab.py`, `.venv/`.

### 4.6 Esqueleto do projeto (apenas arquivos vazios/mínimos)
O kit do professor deve ficar intacto em `OrqLang_Kit/`. Na raiz do repositório, crie conforme a
seção 5 de `tasks/copilot-instructions.md`: `src/orqc/__init__.py`, `src/orqc/errors.py`,
`tests/__init__.py`, `tasks/execucoes/` e `.github/copilot-instructions.md` (copie as instruções de
`tasks/copilot-instructions.md` se ainda não existir). As especificações permanecem em `tasks/`.

`src/orqc/errors.py` **deve** conter já agora (é o único código desta spec):
```python
class OrqError(Exception):
    """Erro base do compilador OrqLang."""
    def __init__(self, message, line=None, column=None, token=None):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.token = token

class OrqLexError(OrqError):
    """Erro léxico (caractere ilegal, string não terminada...)."""

class OrqSyntaxError(OrqError):
    """Erro sintático (token inesperado, fim de arquivo inesperado...)."""
```
(Opcional: um método `format(filename)` que devolva a mensagem no padrão
`<arquivo>: Erro léxico|sintático (linha L, coluna C): <mensagem>`; omita partes desconhecidas.)

## 5. Critérios de aceite

- [ ] Árvore do repositório e **raiz do kit** registradas no log.
- [ ] Funções de `OrqLang_Kit/runtime/servicos.py` listadas (nome + o que fazem + efeitos colaterais).
- [ ] Tabela de inventário preenchida para **todos** os `.orq` de `OrqLang_Kit/exemplos/`, com mapeamento
      exemplo ↔ `.esperado.txt`.
- [ ] Armadilhas da seção 4.3 verificadas e resultado registrado (mesmo que “nenhuma encontrada”).
- [ ] Script manual do enunciado rodou e imprimiu `180.0` (ou divergência explicada).
- [ ] `pip install -r requirements.txt` funciona; `import ply` ok.
- [ ] `PYTHONPATH=src python -c "import orqc.errors"` funciona a partir da raiz do repositório.
- [ ] Nenhum conteúdo do professor foi modificado; mudanças de localização devem preservar os arquivos originais.
- [ ] `tasks/execucoes/00-ambiente-e-reconhecimento.md` criado.

## 6. Perguntas que o Copilot deve fazer ao usuário se ocorrerem

- Algum exemplo usa sintaxe fora do enunciado (ex.: strings com escapes, unário `+`, blocos vazios)?
- A saída esperada de booleanos/floats não bate com `print` padrão do Python?
- O runtime exige algo além de `from runtime.servicos import *` (variável de ambiente, arquivos)?
