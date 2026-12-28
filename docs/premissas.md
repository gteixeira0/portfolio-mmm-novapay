# Premissas e fontes

Todos os dados de contas, mídia e último clique são **simulados**. A NovaPay Brasil é fictícia.

| O que | Origem |
|---|---|
| Custo por conta, duração do efeito e saturação de cada canal; efeitos de eventos; CPM e taxa de clique | Premissas da simulação, em `simulacao/parametros.py`. Não vêm de nenhuma empresa |
| Meta Selic | Banco Central, série SGS 432 |
| Dólar (venda) | Banco Central, série SGS 1 |
| População por região | IBGE, Censo 2022 (SIDRA, tabela 4714) |
| Presença da marca por região | Mesma distribuição de clientes do case de CX da NovaPay (também fictícia) |

## Mercado potencial
A escala regional do modelo é a população do país distribuída pela presença da marca, e não a população do Censo pura.
Com a população pura, as oscilações da base teriam tamanhos diferentes por pessoa em cada região, e um modelo com efeito de semana
comum a todas atribuiria parte delas à mídia (num teste sem ruído: TikTok +71%, Influenciadores +98%).

## Valor por conta: R$ 85 em 12 meses
58% de ativação × (R$ 35,60 de receita líquida de captação − R$ 13,30 de custo de servir − R$ 9,90 de perda de crédito) × 12 ≈ R$ 86.
- Referência: indicadores públicos de um banco digital brasileiro listado, 3T26 ([formulário 6-K](https://s3.amazonaws.com/sec.irpass.cc/2728/0001864163-26-000089.htm)).
- A perda de crédito é cálculo próprio: carteira por cliente ativo × custo de risco de 5,9% ao ano.
- São médias da base inteira; clientes novos tendem a render menos. Com receita e perda de crédito a 70% da média: R$ 33. Com 80% de ativação: R$ 119.

## Escala em relação ao case de CX
Este case usa a escala da operação inteira (cerca de 3,2 milhões de contas novas por ano e R$ 104 milhões em mídia). O case de CX Analytics
trabalha com uma amostra de tickets da mesma operação; por isso os volumes dos dois projetos não são comparáveis diretamente.

## Limites conhecidos
- A margem de erro esperada é pequena na TV e maior em CRM, Meta e YouTube (ver `qualidade/validar.py`, item 4).
- O dia de Google Search que faltava foi estimado; o erro no dia foi de +32%, ou 0,004% do investimento total.
