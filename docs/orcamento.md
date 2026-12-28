# Orçamento de 2027: a mesma verba, dividida de outro jeito

Dados simulados. Verba de R$ 108 milhões, igual à dos últimos 12 meses (52 semanas até 06/12/2026). As regras foram escritas em `orcamento/resposta.py` antes do cálculo.

## Recomendação (cada canal muda até 30%)
| Canal | Hoje (R$ mi) | 2027 (R$ mi) | Mudança | Contas por ano, previsão |
|---|---|---|---|---|
| TV | 24,6 | 30,0 | +22% | +39,6 mil |
| YouTube | 15,7 | 20,4 | +30% | +47,2 mil |
| TikTok | 12,2 | 15,8 | +30% | +31,5 mil |
| CRM | 2,8 | 3,6 | +29% | +8,3 mil |
| Google Search | 16,5 | 12,8 | -22% | -23,9 mil |
| Influenciadores | 9,2 | 6,5 | -29% | -10,1 mil |
| Meta | 27,0 | 18,9 | -30% | -32,5 mil |
| **Total** | **108,0** | **108,0** | | **+60,1 mil** |

## Planos comparados
| Plano | Ganho previsto (faixa de 90%) | Ganho verdadeiro no gabarito |
|---|---|---|
| Conservador, até 15% por canal | +34 mil (22 a 47) | +37 mil |
| **Recomendado, até 30%** | **+60 mil (35 a 85)** | **+63 mil** |
| Arrojado, até 50% | +81 mil (41 a 121) | +79 mil |
| Seguir o último clique, até 30% | -39 mil (-57 a -19) | -29 mil |

Contas por ano. O ganho recomendado equivale a 1,7% das 3,48 milhões de contas abertas nos últimos 12 meses e a 4,8% das contas trazidas pela mídia. A recomendação captura 99% do melhor ganho possível com o limite de 30%.

## A recomendação é estável?
- Três variações do modelo (mais nós, expectativa de retorno menor e maior): a mesma divisão ganha entre 59 mil e 76 mil contas.
- Direção por canal, em 400 amostras do modelo: YouTube sobe e Meta e Influenciadores caem em 100%; TV sobe em 96%; TikTok sobe em 94%; CRM sobe em 86%; Google Search cai em 84%.
- O otimizador do próprio Meridian chegou à mesma divisão, com diferença de até R$ 0,1 milhão por canal.

## E se a verba total mudar? (melhor divisão em cada nível, contra hoje)
| Verba | Contas por ano |
|---|---|
| R$ 86,4 mi (-20%) | -116 mil (-139 a -95) |
| R$ 97,2 mi (-10%) | -20 mil (-48 a +7) |
| R$ 108,0 mi (igual) | +60 mil (+35 a +85) |
| R$ 118,8 mi (+10%) | +124 mil (+99 a +150) |
| R$ 129,6 mi (+20%) | +166 mil (+147 a +186) |

Com 10% menos verba e a divisão nova, a perda seria de cerca de 0,6% das contas.

## Limites
1. É a resposta para "como dividir a mesma verba", não para "quanto investir". Com R$ 85 de valor por conta em 12 meses, a conta média da mídia custa cerca de R$ 83 no plano recomendado, e a próxima conta da TV leva mais de 12 meses para se pagar.
2. O ganho supõe mercado, preços de mídia e calendário iguais aos dos últimos 12 meses. Não é previsão do total de contas de 2027.
3. Com +30%, o gasto médio semanal do TikTok fica acima do maior já observado. A previsão ali é extrapolação: subir aos poucos e acompanhar.
4. O plano arrojado se afasta mais do que o modelo já viu. O ganho é maior, mas a faixa de incerteza também.
5. O valor verdadeiro só é conhecido porque a base é simulada. Numa empresa real, a confirmação viria de testes por região, a começar pelo corte do Meta.
