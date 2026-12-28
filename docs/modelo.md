# Modelo: como foi feito, o que acertou e onde falha

Dados simulados. Google Meridian 2.2.2, 153 semanas, 5 regiões, 7 canais. Faixas de 90% de probabilidade.

## Como a versão foi escolhida
Quatro versões foram declaradas antes do treino, com a regra de escolha escrita em `modelo/1_escolher_versao.py`: vence a que melhor prevê 117 combinações de região e semana que o modelo não viu. As quatro ficaram quase empatadas, e o desempate previsto levou à **versão B**: base que muda de rumo por trimestre e saturação livre para ir além do padrão do Meridian.

Só depois do modelo final gravado o gabarito foi aberto, e nada foi reajustado desde então. Ressalva: quem desenhou a simulação também desenhou o modelo, então a separação é de procedimento, não um teste cego completo.

Uma mudança antes da escolha: duas das versões teriam a inclinação da curva livre, mas isso travou o cálculo. A inclinação ficou fixa em 1, o padrão do Meridian, nas quatro.

## Ajuste
| Teste | Resultado |
|---|---|
| Convergência (R-hat máximo) | 1,02 (ideal < 1,1) |
| Divergências | 11 em 4.000 amostras |
| Erro nacional por semana | 1,6% (R² 0,96) |
| Semanas reais dentro da faixa de 90% | 93% |
| Erro nas combinações sorteadas que não viu | 3,0% |
| Erro nacional nas últimas 13 semanas que não viu | 4,9%, contra 5,2% de repetir o ano anterior com o crescimento |

## Custo por conta incremental (R$)
| Canal | Verdadeiro | Modelo | Faixa | Último clique |
|---|---|---|---|---|
| TV | 130 | 125 | 113 a 138 | não aparece |
| YouTube | 70 | 68 | 52 a 86 | 350 |
| Meta | 90 | 154 | 88 a 275 | 95 |
| TikTok | 55 | 54 | 41 a 77 | 81 |
| Google Search | 85 | 93 | 51 a 162 | 29 |
| Influenciadores | 105 | 124 | 79 a 209 | 40 |
| CRM | 20 | 17 | 10 a 36 | 13 |

O valor verdadeiro está dentro da faixa nos 7 canais. Sem a TV, o erro médio é de 19% no modelo e de 102% no último clique.

## Custo da próxima conta (R$), que orienta o orçamento
| Canal | Verdadeiro | Modelo | Faixa |
|---|---|---|---|
| TV | 124 | 138 | 125 a 153 |
| YouTube | 97 | 90 | 77 a 110 |
| Meta | 342 | 295 | 190 a 514 |
| TikTok | 73 | 86 | 65 a 123 |
| Google Search | 157 | 182 | 130 a 280 |
| Influenciadores | 246 | 325 | 226 a 515 |
| CRM | 71 | 65 | 35 a 152 |

Dentro da faixa em 6 de 7; a TV fica fora por menos de R$ 1.

## Onde o modelo falha
1. **Meta.** O valor central erra 71% para cima (R$ 154, verdade R$ 90), e o modelo credita 42% menos contas ao canal. Acerta que o Meta está saturado, mas menos do que ele está: com o dobro da verba, prevê +39% de contas; a verdade é +15%.
2. **TV.** A curva verdadeira é em S e o modelo não consegue representar essa forma. Ele prevê -48% de contas com metade da verba; a verdade é -56%.
3. **Duração do efeito.** Dentro da faixa em 5 de 7 canais. Na TV e no YouTube erra por pouco.
4. **Previsão.** Nas últimas 13 semanas quase empata com uma regra simples. O modelo serve para explicar a mídia, não para prever o total. As versões com mais nós previram melhor (2,2% a 2,3%), mas perderam no critério definido antes.

## O resultado depende das suposições?
- Expectativa de retorno 50% menor ou 100% maior: nenhum custo por conta muda mais de 11%.
- Versão D: muda até 23% (Google Search) e 13% ou menos nos demais.
- Sem avisar o modelo sobre a Crise PIX, o custo do Meta cai de R$ 154 para R$ 49 e a semana da crise fica 6,9% acima do real. Registrar eventos externos é parte da governança.

## Para o orçamento (etapa 4)
Usar o custo da próxima conta, limitar a mudança por canal e mostrar o ganho com faixa. Depois, conferir no gabarito se a recomendação ganha contas de verdade. Numa empresa real, o próximo passo seria um teste por região no Meta.
