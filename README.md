# Marketing Mix Model & Orçamento 2027 — NovaPay Brasil

> **Aviso:** todos os dados de contas, mídia e atribuição são **simulados**. A NovaPay Brasil é uma fintech fictícia, criada para fins de portfólio; nenhum número representa uma empresa real.

> **Estudo de caso de portfólio** de **Gabriel Teixeira**. É o segundo case da NovaPay: o primeiro mostra como o cliente é atendido ([CX Analytics & VoC](https://github.com/gteixeira0/portfolio-cx-analytics)); este mostra como ele chega.

**Links:** [Dashboard no Looker Studio](https://lookerstudio.google.com/reporting/31560806-1f1c-44d9-b823-d802104d6951) · [Notebook comentado](notebook/mmm_novapay.ipynb) · [LinkedIn](https://www.linkedin.com/in/gt-oliveira/) · [GitHub](https://github.com/gteixeira0)

[![Visão Executiva do dashboard de MMM da NovaPay Brasil](docs/telas/aba1.png)](https://lookerstudio.google.com/reporting/31560806-1f1c-44d9-b823-d802104d6951)

---

## A pergunta

A NovaPay investe cerca de R$ 108 milhões por ano em sete canais para abrir novas contas. A verba era decidida pelo relatório de último clique, que mostra quem recebeu o clique final, e não quem causou a conta.

**Com a mesma verba em 2027, onde cada real traz mais contas novas?**

## Principais resultados

| Achado | Evidência | Recomendação |
| :--- | :--- | :--- |
| O último clique superestima o Google Search | R$ **29** por conta no relatório, R$ **93** no modelo (faixa de R$ 51 a R$ 162) | Reduzir 22% da verba |
| TV e YouTube trazem contas que o relatório não enxerga | A TV nem aparece; o YouTube sai a R$ **350** no último clique e a R$ **68** no modelo | Aumentar TV em 22% e YouTube em 30% |
| A Meta está saturada | A conta média custa R$ **154**, mas a próxima custa R$ **295** | Reduzir 30% e confirmar com teste por região |
| Redistribuir vale mais do que seguir o relatório | **+60 mil contas por ano** (faixa de 35 a 85 mil) com os mesmos R$ 108 milhões; seguir o último clique perderia 39 mil | Mudar no máximo 30% por canal |

Como a base é simulada, o efeito verdadeiro de cada canal é conhecido, e dá para conferir a resposta. O modelo erra em média **19%** no custo por conta; o último clique erra **102%** (sem a TV, que ele não mede). O plano recomendado ganha de verdade **63 mil contas**.

---

## Inspiração: do dado ao modelo

Numa fintech, estruturei e governei as bases de mídia (Paid, Social e Influenciadores) que alimentavam os modelos de MMM do time de Data Science. Eu preparava os dados; o modelo era de outro time. Este case percorre o caminho inteiro: base confiável, modelo e decisão de verba.

| Na fintech | No case NovaPay |
| :--- | :--- |
| Estruturação e governança das bases de Paid, Social e Influenciadores | Taxonomia de campanhas e dicionário de canais |
| Qualidade dos dados antes de chegarem ao modelo | 11 checagens automáticas: 290 problemas corrigidos, em R$ 3,5 milhões de investimento |
| Base entregue para o MMM feito por Data Science | Modelo treinado, validado e usado para recomendar o orçamento |

**Por que a governança importa aqui:** sem avisar o modelo sobre a Crise PIX de março de 2026, o custo estimado da Meta cai de R$ 154 para R$ 49. Um evento não registrado faria o canal parecer três vezes mais barato.

## Autoria e uso de IA

Este case parte da minha experiência estruturando e governando bases de mídia para modelos de MMM. Meu papel foi questionar as premissas de negócio, decidir entre as alternativas e validar cada etapa antes da seguinte.

Um exemplo: o valor por conta começou em R$ 200, sem origem clara. Questionei, e ele foi recalculado para **R$ 85** em 12 meses, com indicadores públicos. Com R$ 200, todos os canais se pagariam no primeiro ano; com R$ 85, quatro dos sete não se pagam.

A implementação (simulação, modelo, otimizador e painel) foi feita com o **Claude Code** (Anthropic), que também propôs as escolhas estatísticas, documentadas em [docs/modelo.md](docs/modelo.md).

| Camada | Tecnologias |
| :--- | :--- |
| Simulação e qualidade | **Python** (NumPy) |
| Data warehouse | **Google BigQuery** (tabelas tipadas e views SQL versionadas) |
| Modelo | **Google Meridian 2.2.2** (MMM bayesiano) |
| Orçamento | Otimizador próprio em **Python**, conferido com o do Meridian |
| Visualização | **Looker Studio** (6 abas) e **Matplotlib** no notebook |
| Desenvolvimento assistido por IA | **Claude Code** (Anthropic) |

---

## Como funciona

```
simulação ──► checagens de qualidade ──► BigQuery ──► modelo (Meridian) ──► orçamento 2027 ──► Looker Studio
    └── gabarito (efeito verdadeiro), aberto só depois do modelo gravado ──► conferência
```

1. **Base:** 153 semanas (janeiro de 2024 a dezembro de 2026), 5 regiões, 7 canais e 9,5 milhões de contas novas. Inclui Black Friday, 13º salário, Carnaval, Selic, ações de concorrentes e a Crise PIX.
2. **Qualidade:** nomes fora do padrão, linhas duplicadas, custo em moeda errada e dias sem dado são encontrados, corrigidos e registrados em log.
3. **Modelo:** separa as contas que viriam sem mídia das que a mídia trouxe. Para cada canal, estima quanto tempo o efeito dura (*adstock*) e em que ponto o investimento satura.
4. **Orçamento:** segue o custo da **próxima** conta, não o da média, porque cada real a mais rende menos do que o anterior.
5. **Conferência:** só no fim o gabarito é aberto. Nada foi reajustado depois disso.

O [notebook comentado](notebook/mmm_novapay.ipynb) percorre esse raciocínio com gráficos e refaz o cálculo do orçamento.

## O modelo é confiável?

| Teste | Resultado |
| :--- | :--- |
| Convergência do cálculo (R-hat máximo) | 1,02 (ideal abaixo de 1,1) |
| Erro nacional por semana | 1,6% |
| Semanas reais dentro da faixa de 90% | 93% |
| Erro em combinações de região e semana que não viu | 3,0% |
| Custo verdadeiro dentro da faixa do modelo | 7 de 7 canais |

**Onde ele falha:**
- **Meta:** o custo médio foi estimado 71% acima do verdadeiro (R$ 154 contra R$ 90). A direção da recomendação continua certa, porque a próxima conta custa de verdade R$ 342.
- **TV:** a curva verdadeira tem forma de S, que esta versão do modelo não reproduz.
- **Previsão:** nas últimas 13 semanas, o erro foi de 4,9%, quase igual aos 5,2% de repetir o ano anterior com o crescimento. O modelo serve para explicar a mídia, não para prever o total de contas.

Detalhes em [docs/modelo.md](docs/modelo.md).

## O orçamento de 2027

| Canal | Hoje (R$ mi) | 2027 (R$ mi) | Mudança |
| :--- | ---: | ---: | ---: |
| TV | 24,6 | 30,0 | +22% |
| YouTube | 15,7 | 20,4 | +30% |
| TikTok | 12,2 | 15,8 | +30% |
| CRM | 2,8 | 3,6 | +29% |
| Google Search | 16,5 | 12,8 | -22% |
| Influenciadores | 9,2 | 6,5 | -29% |
| Meta | 27,0 | 18,9 | -30% |
| **Total** | **108,0** | **108,0** | |

O plano responde "como dividir a mesma verba", não "quanto investir", e supõe mercado e preços de mídia iguais aos dos últimos 12 meses. Numa empresa real, eu começaria por um teste por região no corte da Meta. Planos comparados, estabilidade e limites em [docs/orcamento.md](docs/orcamento.md).

---

## Dashboard

| Canais | Orçamento 2027 |
| :---: | :---: |
| ![Canais](docs/telas/aba2.png) | ![Orçamento 2027](docs/telas/aba3.png) |
| **Confiabilidade do modelo** | **Governança de dados** |
| ![Confiabilidade do modelo](docs/telas/aba4.png) | ![Governança de dados](docs/telas/aba5.png) |

## Estrutura do repositório

| Pasta | O que tem |
| :--- | :--- |
| `notebook/` | Notebook comentado, com o raciocínio de ponta a ponta |
| `simulacao/` | Premissas e geração da base |
| `qualidade/` | Checagens, correções e validação da base |
| `modelo/` | Escolha da versão, treino, sensibilidade e conferência com o gabarito |
| `orcamento/` | Otimizador, robustez e conferência do ganho |
| `bigquery/` | Schemas, cargas e views, inclusive as do painel |
| `dados/` | Base bruta, base tratada, resultados e gabarito |
| `docs/` | Modelo, orçamento, premissas e telas do painel |

## Como reproduzir

O notebook usa os resultados salvos em `dados/` e roda em segundos, sem treinar o modelo nem acessar o BigQuery. Com o [uv](https://docs.astral.sh/uv/) instalado:

```bash
uv sync
uv run --with jupyterlab jupyter lab notebook/mmm_novapay.ipynb
```

Para refazer tudo do zero (precisa de um projeto no Google Cloud; as versões estão fixadas em `uv.lock`):

```bash
uv run python simulacao/gerar_base.py               # base bruta e gabarito
uv run python qualidade/checar_e_limpar.py          # checa, corrige e registra no log
uv run python qualidade/validar.py                  # compara a base com o gabarito
./bigquery/carregar_bigquery.sh <projeto>

./modelo/0_exportar_entrada.sh <projeto>            # lê só a view de entrada
uv run python modelo/1_escolher_versao.py           # compara 4 versões em dados não vistos (cerca de 16 min)
uv run python modelo/2_treinar_final.py             # treina a escolhida com as 153 semanas
uv run python modelo/4_sensibilidade.py             # muda as suposições e compara
uv run python modelo/3_conferir_gabarito.py         # só aqui o gabarito é aberto
uv run python modelo/5_resumir.py
./bigquery/carregar_modelo.sh <projeto>

uv run python orcamento/1_otimizar.py               # divide a verba de 2027
uv run python orcamento/2_robustez.py               # testa a recomendação em outras versões do modelo
uv run python orcamento/3_conferir_gabarito.py      # confere o ganho verdadeiro
./bigquery/carregar_orcamento.sh <projeto>
bq query --use_legacy_sql=false --project_id=<projeto> < bigquery/painel.sql
```

A semente é fixa. A base publicada foi gerada com NumPy 2.5.4; com a versão do `uv.lock`, 7 linhas do arquivo de último clique saem um pouco diferentes (33 contas em 9,5 milhões) e nenhum custo por canal muda.

## Premissas e escala

- **Dados reais usados:** Selic e dólar (Banco Central) e população por região (IBGE, Censo 2022). O resto é premissa da simulação, em `simulacao/parametros.py`.
- **Valor por conta:** R$ 85 em 12 meses, calculado a partir de indicadores públicos de um banco digital listado. A conta está em [docs/premissas.md](docs/premissas.md).
- **Escala em relação ao case de CX:** este case usa a operação inteira, com mais de 3 milhões de contas novas por ano. O case de CX trabalha com uma **amostra de tickets** da mesma operação, por isso os volumes dos dois não são comparáveis diretamente.
- **Limite do teste:** quem desenhou a simulação também desenhou o modelo. O gabarito ficou separado durante a modelagem, mas isso não equivale a um teste cego completo.

---

## Autor

**Gabriel Teixeira** · Customer & Marketing Insights com dados e IA.

[LinkedIn](https://www.linkedin.com/in/gt-oliveira/) · [GitHub](https://github.com/gteixeira0)
