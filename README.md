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

## Configuração e testes

Na raiz do repositório, instale a dependência e execute os testes do lexer:

```bash
python -m pip install -r requirements.txt
PYTHONPATH=src python -m unittest tests.test_lexer -v
```

Para tokenizar um exemplo do kit:

```bash
PYTHONPATH=src python -m orqc.lexer OrqLang_Kit/exemplos/01_basico.orq
```

Execute os testes fornecidos pelo professor separadamente, dentro do kit:

```bash
cd OrqLang_Kit
python -m unittest discover -s testes -p 'test_*.py' -v
```

Para executar um Python gerado que importe `runtime.servicos`, use `PYTHONPATH=OrqLang_Kit`
partindo da raiz do repositório.
