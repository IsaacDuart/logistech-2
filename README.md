# Logistech 2 — Problema da mochila 0/1

Uma transportadora tem um veículo com capacidade limitada e precisa escolher
quais produtos levar. Cada produto tem um peso e um valor. O objetivo é
maximizar o valor transportado sem ultrapassar a capacidade.

Este projeto resolve o problema com quatro algoritmos, compara os resultados e
os tempos de execução numa interface web e verifica a corretude das respostas.

## Algoritmos

- **Força bruta** — testa todos os 2ⁿ subconjuntos de itens. Sempre acha a
  resposta certa, mas fica inviável conforme `n` cresce.
- **Memoização** — programação dinâmica de cima para baixo, guardando os
  subproblemas já resolvidos. Tempo `O(n·W)`, onde `n` é o número de itens e
  `W` a capacidade. Devolve o valor ótimo e quais itens levar.
- **Iterativo** — programação dinâmica de baixo para cima, preenchendo uma
  tabela. Mesmo tempo `O(n·W)`, sem o custo da recursão. Também devolve o valor
  ótimo e os itens.
- **Guloso** — ordena os itens por valor e vai pegando os mais valiosos que
  ainda cabem. É `O(n log n)`, rápido, mas **não garante** a solução ótima.
  Serve de comparação.

## Verificação de corretude

Para cada tamanho `n`, o experimento gera pelo menos 10 entradas distintas.
Todos os algoritmos rodam sobre o mesmo conjunto de entradas daquele tamanho,
e o tempo mostrado no gráfico é a média dessas execuções. Para cada entrada
testada, o experimento confere que:

- os algoritmos exatos retornam o **mesmo valor** (aumenta a confiança de que as
  implementações estão certas);
- o ótimo (DP) é sempre **maior ou igual** ao guloso;
- e mostra a **média e o desvio padrão** de quanto o ótimo supera o guloso.

A comparação de tempos é apresentada num gráfico onde o eixo horizontal é o
tamanho da entrada e o vertical é o tempo médio de execução.

## Como rodar

```bash
./run.sh
```

O script cria o ambiente virtual, instala as dependências e sobe o servidor.
Depois é só abrir <http://127.0.0.1:5000>.

Forma manual:

```bash
python3 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python app.py
```

## Testes

```bash
./.venv/bin/python tests.py
```

Os testes verificam que os algoritmos exatos concordam em centenas de instâncias
aleatórias, que o guloso é viável e nunca supera o ótimo, conferem um caso
conhecido e tratam casos de borda.

## Resultados estáticos

Os principais resultados já exportados ficam em:

- `docs/index.html` — relatório estático com gráfico e tabela;
- `docs/grafico-tempos.png` — imagem do gráfico de tempo médio;
- `docs/resumo-resultados.png` — imagem com os principais indicadores;
- `docs/tabela-resultados.png` — imagem com uma tabela resumida;
- `docs/resultados.csv` — dados tabulares do experimento;
- `docs/resultados.json` — dados completos, incluindo resumo de verificações.

Para regenerar esses arquivos:

```bash
./.venv/bin/python export_results.py
```

Por padrão, o exportador usa 10 entradas distintas por tamanho, `n` até 350,
uma repetição de medição por algoritmo em cada entrada e força bruta até `n = 18`.

## Estrutura

```
app.py                 servidor Flask e endpoints JSON
knapsack.py            os quatro algoritmos da mochila
instances.py           geração de instâncias aleatórias
benchmark.py           experimento de tempo médio e verificação por tamanho
export_results.py      exportação dos gráficos e resultados estáticos
tests.py               testes de corretude
templates/index.html   estrutura da página
static/css/style.css   visual
static/js/app.js        gráfico e interação
docs/index.html         relatório estático para entrega
docs/grafico-tempos.png imagem do gráfico de tempo médio
docs/resumo-resultados.png imagem com indicadores principais
docs/tabela-resultados.png imagem com tabela resumida
docs/resultados.csv     dados finais em CSV
docs/resultados.json    dados finais em JSON
```
