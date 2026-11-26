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

## Arquivos movidos sem alteração de conteúdo

Os 21 arquivos originais do kit foram movidos de
`OrqLang_Kit/OrqLang_Kit/orqlang-kit/` para `OrqLang_Kit/`. Os hashes foram comparados com o commit
original e todos permaneceram idênticos:

- `README.md`
- `docs/servicos.md`
- `exemplos/01_basico.orq`
- `exemplos/02_loja.orq`
- `exemplos/03_monitoramento.orq`
- `exemplos/04_repeticao.orq`
- `exemplos/05_dados.orq`
- `exemplos/06_paralelo_bonus.orq`
- `exemplos/07_sem_retorno.orq`
- `runtime/__init__.py`
- `runtime/orqlang_runtime.py`
- `runtime/servicos.py`
- `testes/01_basico.esperado.txt`
- `testes/02_loja.esperado.txt`
- `testes/03_monitoramento.esperado.txt`
- `testes/04_repeticao.esperado.txt`
- `testes/05_dados.esperado.txt`
- `testes/06_paralelo_bonus.esperado.txt`
- `testes/07_sem_retorno.esperado.txt`
- `testes/invalidos.orq.txt`
- `testes/test_servicos.py`

Também foram movidos para fora do kit os arquivos de implementação, testes e registros que haviam
sido criados nas execuções 00 e 01:

- `.gitignore` e `requirements.txt` – da raiz aninhada do kit para a raiz do repositório.
- `.github/copilot-instructions.md` – de
  `OrqLang_Kit/OrqLang_Kit/orqlang-kit/.github/copilot-instructions.md` para
  `.github/copilot-instructions.md`; conteúdo atualizado.
- `orqc/__init__.py`, `orqc/errors.py`, `orqc/lexer.py` – de
  `OrqLang_Kit/OrqLang_Kit/orqlang-kit/orqc/` para `src/orqc/`.
- `tests/__init__.py`, `tests/test_lexer.py` – de
  `OrqLang_Kit/OrqLang_Kit/orqlang-kit/tests/` para `tests/`.
- `00-ambiente-e-reconhecimento.md`, `01-lexer.md` – de
  `OrqLang_Kit/OrqLang_Kit/orqlang-kit/tasks/` para `tasks/execucoes/`.

## Arquivos criados nesta reorganização

- `tasks/execucoes/estrutura.md` – este relatório.

## Arquivos modificados nesta reorganização

- `README.md` – adicionados layout e comandos para instalar e testar o projeto.
- `tasks/copilot-instructions.md` – instruções atualizadas para `src/`, `OrqLang_Kit/` e
  `tasks/execucoes/`.
- `.github/copilot-instructions.md` – cópia alinhada com as instruções atualizadas.
- `tasks/00-ambiente-e-reconhecimento.md`
- `tasks/01-lexer.md`
- `tasks/02-ast-e-parser-base.md`
- `tasks/03-gerador-e-cli.md`
- `tasks/04-ext-a-expressoes.md`
- `tasks/05-ext-b-condicional.md`
- `tasks/06-ext-c-repeticao.md`
- `tasks/07-ext-d-reatribuicao.md` – caminhos e comandos das specs atualizados para o layout atual.
- `tasks/execucoes/00-ambiente-e-reconhecimento.md`
- `tasks/execucoes/01-lexer.md` – caminhos finais e registros das revisões adicionados.
- `src/orqc/lexer.py` – removida sintaxe de walrus para manter compatibilidade declarada com Python
  3.8.

## Arquivos temporários removidos

- Cópias duplicadas das specs em `OrqLang_Kit/OrqLang_Kit/orqlang-kit/specs/`.
- Diretórios aninhados `OrqLang_Kit/OrqLang_Kit/orqlang-kit/` e `OrqLang_Kit/OrqLang_Kit/`.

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
