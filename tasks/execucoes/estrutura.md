# Ajuste de estrutura – Separação do kit e do compilador

- **Solicitação:** reorganizar o repositório para manter o kit separado do código-fonte e das tarefas.
- **Data:** 2026-11-26
- **Status:** concluída

## Resumo

Consolidada a cópia do kit do professor diretamente em `OrqLang_Kit/`, removendo as duas pastas
aninhadas com nomes semelhantes. A implementação do compilador agora fica em `src/orqc/`, e os testes
do lexer ficam em `tests/`, fora do kit.

As especificações fornecidas foram preservadas em `tasks/`; os relatórios de execução ficam em
`tasks/execucoes/`. O runtime do kit continua disponível para os programas Python gerados através de
`PYTHONPATH=OrqLang_Kit`. O conteúdo dos arquivos do professor foi preservado.

## Estrutura resultante

```text
.
├── .github/copilot-instructions.md
├── OrqLang_Kit/              # Apenas README, docs, exemplos, runtime e testes do professor
├── enunciado/
├── src/orqc/                 # Implementação
├── tasks/                    # Especificações e instruções do projeto
│   └── execucoes/            # Relatórios de execução
├── tests/                    # Testes do compilador
├── .gitignore
├── README.md
└── requirements.txt
```

## Arquivos alterados

- `OrqLang_Kit/` – kit consolidado no nível raiz.
- `src/orqc/` – implementação separada do kit.
- `tests/` – testes do compilador separados dos testes do professor.
- `tasks/execucoes/` – relatórios das specs 00 e 01 movidos para fora do kit.
- `tasks/00-*.md` a `tasks/07-*.md` – especificações alinhadas com a nova estrutura.
- `tasks/copilot-instructions.md` e `.github/copilot-instructions.md` – convenções e comandos de teste atualizados.
- `README.md`, `.gitignore`, `requirements.txt` – documentação e configuração na raiz do projeto.
- `src/orqc/lexer.py` – removida sintaxe de walrus para manter compatibilidade declarada com Python 3.8.

## Validação

```text
$ PYTHONPATH=src python -m unittest tests.test_lexer -v
Ran 10 tests in 0.035s
OK

$ cd OrqLang_Kit && python -m unittest discover -s testes -p 'test_*.py' -v
Ran 4 tests in 0.001s
OK

$ for file in OrqLang_Kit/exemplos/*.orq; do PYTHONPATH=src python -m orqc.lexer "$file" >/dev/null; done
OK OrqLang_Kit/exemplos/01_basico.orq
OK OrqLang_Kit/exemplos/02_loja.orq
OK OrqLang_Kit/exemplos/03_monitoramento.orq
OK OrqLang_Kit/exemplos/04_repeticao.orq
OK OrqLang_Kit/exemplos/05_dados.orq
OK OrqLang_Kit/exemplos/06_paralelo_bonus.orq
OK OrqLang_Kit/exemplos/07_sem_retorno.orq

$ PYTHONPATH=OrqLang_Kit python -c 'from runtime.servicos import *; usuario=1; quantidade=2; nome=buscar_usuario(usuario); preco=buscar_preco(10); total=calcular_total(preco, quantidade); print(aplicar_desconto(total, 10) if total >= 150 else total)'
180.0

$ git hash-object (arquivos originais do kit comparados com o commit)
Kit preservado: 21 arquivos idênticos ao commit original.
```

## Pendências

- Nenhuma. O parser e as extensões posteriores ainda serão implementados em `src/orqc/` conforme as specs.
