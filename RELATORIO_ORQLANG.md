# Trabalho Final — OrqLang

**Aluno:** Lucas Anderson Pacheco Amor Delphino
**Matrícula:** 2410937
**Disciplina:** Analisadores Léxicos e Sintáticos — 2026.2

## Objetivo e escopo

O projeto implementa o front-end de um transpilador para a linguagem OrqLang. Recebe um arquivo `.orq`, realiza análise léxica e sintática e gera um arquivo `.py` executável que utiliza `from runtime.servicos import *`. O runtime e os serviços são fornecidos pelo kit do professor; não foram implementados ou alterados. Foram atendidas a gramática inicial e as extensões obrigatórias A (expressões), B (`SE/SENAO`), C (`REPITA`) e D (reatribuição). Os bônus `PARALELO`, operadores lógicos opcionais e relatório final não integram a implementação realizada.

## Implementação

O analisador foi construído com PLY (`ply.lex` e `ply.yacc`, em modo LALR). O lexer reconhece palavras reservadas, identificadores ASCII, inteiros, decimais, strings, comentários e operadores, além de informar linha e coluna e rejeitar o primeiro erro léxico sem recuperação. O parser usa uma AST tipada em dataclasses e não possui tabela de símbolos nem validação semântica. Assim, variáveis podem ser criadas ou atualizadas com `VAR`; erros como `NameError` ficam para a execução do Python.

As expressões têm precedência por níveis não associados ao operador `precedence` do PLY: comparação, soma/subtração, multiplicação/divisão, sinal negativo e átomos. Comparações encadeadas são rejeitadas. O gerador produz código Python por visita da AST, preservando precedência e associatividade, indentação de blocos, nomes de serviços e ordem sequencial. Identificadores conflitantes com palavras-chave são normalizados com o sufixo `_`, sem regras específicas para serviços.

O condicional gera `if/else`, admite blocos aninhados e usa a regra de verdade do Python. A repetição gera `for _orq_iN in range(<expr>)`; dessa forma, a contagem é avaliada uma vez na entrada do bloco e quantidades negativas produzem zero iterações. Contagens decimais podem gerar `TypeError` em execução, pois não há validação estática. `VAR` é usado tanto para criação quanto para reatribuição, inclusive em estruturas de bloco.

## Gramática final principal

```text
programa ::= INICIO comandos FIM
comandos ::= comando { comando }
comando ::= VAR ID = expr
          | SERVICO ID ( [ argumentos ] ) [ -> ID ]
          | IMPRIMIR expr
          | SE expr ENTAO comandos [ SENAO comandos ] FIM
          | REPITA expr VEZES comandos FIM
expr, comparação, soma, termo e unário seguem os níveis de precedência descritos
pela especificação. Átomos são ID, NUM, STR, VERDADEIRO e FALSO.
```

Os erros léxicos e sintáticos são exibidos no formato `<arquivo>: Erro ... (linha L, coluna C)`, interrompem a compilação e não gravam arquivo parcial. O CLI aceita leitura de arquivo ou entrada padrão, gera o Python em `out/` por padrão e pode executar com o runtime do kit.

## Testes e resultados

A suíte final do compilador executou **82 testes**, todos aprovados. Os quatro testes fornecidos pelo professor também passaram. O runner dos exemplos obteve **6 PASS** e **1 UNSUPPORTED**: somente `06_paralelo_bonus.orq` não foi suportado, pois utiliza a extensão opcional `PARALELO`. Os exemplos obrigatórios `02_loja`, `03_monitoramento` e `04_repeticao` passaram após a implementação das extensões correspondentes.

O exemplo completo da seção 7 do enunciado foi compilado e executado com o runtime real, produzindo exatamente `180.0`. Foram ainda fornecidos testes `.orq` para contador, acumulador e Fibonacci, além de um programa completo do enunciado. O código gerado foi validado como sintaticamente válido em Python.

## Decisões e limitações

Não foi criada recuperação de erros nem análise semântica. Não são validadas declaração prévia, tipos, aridade ou existência de serviços. Não foi implementado `PARALELO`. A contagem de `REPITA` não é convertida ou validada, seguindo o comportamento de `range()` do Python. O bônus permanece corretamente fora do escopo obrigatório.

## Como executar

```text
PYTHONPATH=src python -m orqc programa.orq
PYTHONPATH=src python -m orqc programa.orq --run --kit-root OrqLang_Kit
PYTHONPATH=src python -m unittest discover -s tests -v
python tests/run_kit_examples.py
```
