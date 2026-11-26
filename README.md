# OrqLang
Disciplina: Analisadores Léxicos e Sintáticos | Semestre: 2026.2

## Estrutura

- `OrqLang_Kit/` contém somente o kit original do professor (runtime, exemplos, testes e documentação).
- `src/orqc/` contém a implementação do compilador.
- `tests/` contém os testes do compilador.
- `tasks/` contém as especificações; os relatórios das tarefas ficam em `tasks/execucoes/`.
- `enunciado/` contém o PDF oficial do projeto.

O kit é usado como entrada para testar o compilador. Programas Python gerados importam os serviços
fornecidos pelo kit, sem copiar ou modificar seus arquivos.

Para comandos de uso frequente e exemplos passo a passo, consulte o [guia rápido](./ATALHOS.md).

## Configuração e testes

Na raiz do repositório, instale a dependência e execute os testes do lexer:

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m unittest tests.test_lexer -v
```

Para usar o compilador:

```bash
PYTHONPATH=src python -m orqc OrqLang_Kit/exemplos/01_basico.orq
PYTHONPATH=src python -m orqc OrqLang_Kit/exemplos/01_basico.orq --run --kit-root OrqLang_Kit
```

Para digitar ou colar um programa diretamente no terminal, use `-` como entrada e finalize
com `Ctrl+D`:

```bash
PYTHONPATH=src python -m orqc - --run --kit-root OrqLang_Kit
```

O comando gera por padrão `out/01_basico.py`. Para conferir o lexer ou a AST, use `--tokens` ou
`--ast`. O runner `python tests/run_kit_examples.py` transpila e compara todos os exemplos do kit
com as respectivas saídas esperadas; construções ainda não implementadas são reportadas como
`UNSUPPORTED`.

`REPITA` gera um laço Python `for` sobre `range`, avaliando a contagem uma vez antes do bloco.
A contagem não é validada estaticamente: valores negativos resultam em zero iterações, enquanto
valores não inteiros podem propagar `TypeError` em tempo de execução.

Execute os testes fornecidos pelo professor separadamente, dentro do kit:

```bash
cd OrqLang_Kit
python -m unittest discover -s testes -p 'test_*.py' -v
```

Para executar um Python gerado que importe `runtime.servicos`, use `PYTHONPATH=OrqLang_Kit`
partindo da raiz do repositório.
