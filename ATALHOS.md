# Guia rápido de comandos OrqLang

Execute os comandos abaixo no terminal, a partir da pasta raiz do repositório.

## Preparar o ambiente

Instale as dependências do projeto:

```bash
python -m pip install -r requirements.txt
```

## Compilar um arquivo `.orq`

O comando gera um arquivo Python em `out/`, sem executá-lo:

```bash
PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq
```

Por padrão, o resultado será `out/exemplo_enunciado.py`. Para escolher outro caminho:

```bash
PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq -o out/meu_programa.py
```

## Compilar e executar um arquivo

Use `--run` para executar o Python gerado. `--kit-root` informa onde está o runtime do professor:

```bash
PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq --run --kit-root OrqLang_Kit
```

O exemplo completo imprime `180.0`.

## Digitar um programa diretamente no terminal

Inicie o compilador com `-` no lugar do caminho do arquivo:

```bash
PYTHONPATH=src python -m orqc - --run --kit-root OrqLang_Kit
```

Agora digite ou cole **código OrqLang** (não Python), por exemplo:

```text
INICIO
IMPRIMIR 3
FIM
```

Pressione `Ctrl+D` para encerrar a entrada. O compilador executa o programa e salva o Python
gerado em `out/stdin.py`.

## Executar um Python já gerado

Se você compilou sem `--run`, execute o arquivo gerado com Python e informe a pasta do runtime:

```bash
PYTHONPATH=OrqLang_Kit python out/exemplo_enunciado.py
```

Não cole o conteúdo do arquivo `.py` diretamente no Bash: Bash não interpreta código Python.

## Inspecionar e testar

Exibir tokens ou a árvore sintática sem gerar o Python:

```bash
PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq --tokens
PYTHONPATH=src python -m orqc tests/orq/valid/exemplo_enunciado.orq --ast
```

Executar os testes do compilador:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Executar os exemplos do kit e compará-los com as saídas esperadas:

```bash
python tests/run_kit_examples.py
```

`UNSUPPORTED` significa que o exemplo usa uma construção ainda não implementada; `PARALELO` é
um recurso bônus opcional.
