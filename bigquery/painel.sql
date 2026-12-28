-- Uma view por bloco do painel. Colunas sem espaço nem acento, porque o Looker não aceita; os nomes de exibição ficam na fonte de dados do relatório. Dados simulados.
CREATE OR REPLACE VIEW novapay_mkt.painel_semanal OPTIONS (description = 'Aba 1: contas e investimento por semana, região e origem') AS
SELECT c.semana AS Semana, c.regiao AS Regiao, IF(c.origem = 'Base', 'Sem mídia', c.origem) AS Origem, c.contas AS Contas_por_origem,
  IF(c.origem = 'Base', 0, c.contas) AS Contas_da_midia, IFNULL(i.investimento, 0) AS Investimento, IF(c.origem = 'Base', r.novas_contas, 0) AS Contas_novas
FROM novapay_mkt.modelo_contribuicao_semanal c
LEFT JOIN novapay_mkt.fato_midia_semanal i ON i.semana = c.semana AND i.regiao = c.regiao AND i.canal = c.origem
LEFT JOIN novapay_mkt.fato_contas_semanal r ON r.semana = c.semana AND r.regiao = c.regiao;

CREATE OR REPLACE VIEW novapay_mkt.painel_canais OPTIONS (description = 'Abas 1, 2 e 4: um resumo por canal, três anos') AS
SELECT r.canal AS Canal, ROUND(r.investimento) AS Investimento, ROUND(r.contas) AS Contas_trazidas, ROUND(r.custo_por_conta) AS Custo_pelo_modelo, ROUND(u.ultimo_clique) AS Custo_no_ultimo_clique,
  FORMAT('R$ %.0f a R$ %.0f', r.custo_por_conta_min, r.custo_por_conta_max) AS Faixa_de_90pct, ROUND(r.custo_proxima_conta) AS Custo_da_proxima_conta, ROUND(r.meses_para_se_pagar, 1) AS Meses_para_se_pagar,
  ROUND(r.custo_proxima_conta / r.custo_por_conta, 1) AS Proxima_vs_media, (SELECT MIN(semanas_depois) FROM novapay_mkt.modelo_duracao_efeito d WHERE d.canal = r.canal AND d.efeito_restante < .1) AS Semanas_ate_sobrar_menos_de_10pct,
  ROUND(u.verdadeiro) AS Custo_verdadeiro, r.custo_por_conta / u.verdadeiro - 1 AS Erro_do_modelo,
  CASE WHEN r.custo_proxima_conta <= 100 THEN 'Barata' WHEN r.custo_proxima_conta <= 150 THEN 'Média' ELSE 'Cara' END AS Proxima_conta
FROM novapay_mkt.modelo_resultado_canais r JOIN novapay_mkt.modelo_custo_tres_visoes u USING (canal);

CREATE OR REPLACE VIEW novapay_mkt.painel_duracao AS
SELECT canal AS Canal, semanas_depois AS Semanas_depois, efeito_restante AS Efeito_restante FROM novapay_mkt.modelo_duracao_efeito;

CREATE OR REPLACE VIEW novapay_mkt.painel_curva AS
SELECT canal AS Canal, CAST(ROUND(fator * 100) AS INT64) AS Verba_em_pct_da_atual, investimento_ano AS Investimento_por_ano, contas_ano AS Contas_por_ano FROM novapay_mkt.modelo_curva_resposta;

CREATE OR REPLACE VIEW novapay_mkt.painel_orcamento OPTIONS (description = 'Aba 3: verba e ganho por plano e canal') AS
SELECT c.plano AS Plano, c.canal AS Canal, c.verba_atual AS Verba_atual, c.verba AS Verba_2027, c.verba - c.verba_atual AS Diferenca, c.mudanca_pct AS Mudanca, c.ganho AS Ganho_em_contas,
  FORMAT('%+.0f a %+.0f mil', c.ganho_min / 1000, c.ganho_max / 1000) AS Faixa_do_ganho, GREATEST(d.sobe, d.cai) AS Certeza_da_direcao
FROM novapay_mkt.orcamento_planos_por_canal c JOIN novapay_mkt.orcamento_direcao_por_canal d USING (canal) WHERE c.plano != 'Atual';

CREATE OR REPLACE VIEW novapay_mkt.painel_planos AS
SELECT CASE p.plano WHEN 'Conservador' THEN 'Conservador (até 15%)' WHEN 'Recomendado' THEN 'Recomendado (até 30%)' WHEN 'Arrojado' THEN 'Arrojado (até 50%)' ELSE 'Seguir o último clique' END AS Plano,
  CASE p.plano WHEN 'Conservador' THEN 1 WHEN 'Recomendado' THEN 2 WHEN 'Arrojado' THEN 3 ELSE 4 END AS Ordem,
  p.verba AS Verba, p.ganho AS Ganho_previsto, FORMAT('%+.0f a %+.0f mil', p.ganho_min / 1000, p.ganho_max / 1000) AS Faixa_de_90pct, p.ganho_pct_total AS Ganho_sobre_o_total, c.ganho_verdadeiro AS Ganho_verdadeiro, p.custo_por_conta AS Custo_por_conta
FROM novapay_mkt.orcamento_planos p JOIN novapay_mkt.orcamento_conferencia_planos c USING (plano) WHERE p.plano != 'Atual';

CREATE OR REPLACE VIEW novapay_mkt.painel_niveis AS
SELECT FORMAT('R$ %s mi (%s)', REPLACE(FORMAT('%.1f', verba / 1e6), '.', ','), IF(verba_vs_atual = 0, 'igual', FORMAT('%+.0f%%', verba_vs_atual * 100))) AS Verba_total, verba AS Verba, ganho AS Contas_a_mais_ou_a_menos,
  FORMAT('%+.0f a %+.0f mil', ganho_min / 1000, ganho_max / 1000) AS Faixa_de_90pct FROM novapay_mkt.orcamento_niveis_de_verba;

CREATE OR REPLACE VIEW novapay_mkt.painel_ajuste AS
SELECT semana AS Semana, contas_reais AS Contas_reais, contas_modelo AS Modelo, minimo AS Minimo_esperado, maximo AS Maximo_esperado FROM novapay_mkt.modelo_ajuste_semanal;

CREATE OR REPLACE VIEW novapay_mkt.painel_testes AS
SELECT ROW_NUMBER() OVER () AS Ordem, t.* FROM UNNEST([
  STRUCT('Convergência (R-hat máximo)' AS Teste, '1,02' AS Resultado, 'Ideal abaixo de 1,1' AS Como_ler),
  ('Semanas reais dentro da faixa de 90%', '93%', 'Ideal perto de 90%'),
  ('Erro em 117 combinações de região e semana que o modelo não viu', '3,0%', 'Próximo do erro no treino (2,8%): não decorou os dados'),
  ('Erro nas últimas 13 semanas, que o modelo não viu', '4,9%', 'Repetir o ano anterior erra 5,2%: o modelo explica a mídia, não é feito para prever o total'),
  ('Custo verdadeiro dentro da faixa do modelo', '7 de 7 canais', 'Só é possível conferir porque os dados são simulados'),
  ('Erro médio no custo por conta (sem TV)', '19%', 'O último clique erra 102%')]) AS t;

CREATE OR REPLACE VIEW novapay_mkt.painel_sensibilidade AS
SELECT * FROM (SELECT canal AS Canal, cenario, ROUND(custo_por_conta) AS custo_por_conta FROM novapay_mkt.modelo_sensibilidade)
PIVOT (SUM(custo_por_conta) FOR cenario IN ('Modelo final' AS Modelo_final, 'Versão D (mais nós)' AS Base_mais_flexivel, 'Expectativa de retorno menor' AS Expectativa_menor, 'Expectativa de retorno maior' AS Expectativa_maior, 'Sem avisar a Crise PIX' AS Sem_a_Crise_PIX));

CREATE OR REPLACE VIEW novapay_mkt.painel_qualidade AS
SELECT id AS Ordem, dimensao AS Dimensao, REPLACE(checagem, ' (pega custo em moeda errada)', '') AS Checagem, itens_avaliados AS Avaliados, itens_afetados AS Com_problema, ROUND(impacto_brl) AS Investimento_afetado, situacao AS Situacao,
  -- textos curtos para caber em uma linha no painel; a versão completa fica em log_qualidade.acao
  CASE id WHEN 1 THEN 'Nome padronizado por regra e conferido no cadastro' WHEN 3 THEN 'Dólar convertido pela cotação do dia (Banco Central)'
    WHEN 4 THEN 'Estimado pela média das semanas vizinhas e marcado' ELSE acao END AS O_que_foi_feito
FROM novapay_mkt.log_qualidade;

CREATE OR REPLACE VIEW novapay_mkt.painel_taxonomia AS
SELECT d.canal AS Canal, d.codigo_taxonomia AS Codigo, d.objetivo AS Objetivo, d.tipo AS Tipo, d.aparece_no_ultimo_clique AS Aparece_no_ultimo_clique, COUNT(c.campanha) AS Campanhas, MAX(c.campanha) AS Exemplo_de_nome
FROM novapay_mkt.dim_canal d LEFT JOIN novapay_mkt.dim_campanha c USING (canal) GROUP BY 1, 2, 3, 4, 5;

CREATE OR REPLACE VIEW novapay_mkt.painel_resumo OPTIONS (description = 'Uma linha com os indicadores fixos dos cartões') AS
WITH p AS (SELECT * FROM novapay_mkt.orcamento_planos), c AS (SELECT * FROM novapay_mkt.modelo_custo_tres_visoes WHERE canal != 'TV'), q AS (SELECT * FROM novapay_mkt.log_qualidade), d AS (SELECT * FROM novapay_mkt.modelo_diagnostico)
SELECT (SELECT ganho FROM p WHERE plano = 'Recomendado') AS Ganho_possivel_em_2027, (SELECT ganho FROM p WHERE plano = 'Pelo último clique') AS Se_seguir_o_ultimo_clique,
  (SELECT verba FROM p WHERE plano = 'Recomendado') AS Verba_de_2027, (SELECT ganho_pct_total FROM p WHERE plano = 'Recomendado') AS Ganho_sobre_o_total,
  (SELECT ganho_verdadeiro FROM novapay_mkt.orcamento_conferencia_planos WHERE plano = 'Recomendado') AS Ganho_verdadeiro_na_simulacao,
  (SELECT custo_por_conta FROM p WHERE plano = 'Atual') AS Custo_por_conta_hoje, (SELECT custo_por_conta FROM p WHERE plano = 'Recomendado') AS Custo_por_conta_em_2027,
  (SELECT MAX(IF(STARTS_WITH(medida, 'Erro nacional por semana'), valor, NULL)) FROM d) AS Erro_por_semana, (SELECT MAX(IF(medida = 'R² nacional', valor, NULL)) FROM d) AS Variacao_explicada,
  (SELECT MAX(IF(STARTS_WITH(medida, 'Semanas dentro'), valor, NULL)) FROM d) AS Semanas_dentro_da_faixa, (SELECT ROUND(MAX(IF(STARTS_WITH(medida, 'Erro em células'), valor, NULL)) + 1e-9, 3) FROM d) AS Erro_em_dados_nao_vistos,
  (SELECT AVG(ABS(modelo / verdadeiro - 1)) FROM c) AS Erro_do_modelo_no_custo, (SELECT AVG(ABS(ultimo_clique / verdadeiro - 1)) FROM c) AS Erro_do_ultimo_clique_no_custo,
  (SELECT COUNT(*) FROM q) AS Checagens_automaticas, (SELECT SUM(itens_afetados) FROM q) AS Problemas_encontrados, (SELECT SUM(IF(situacao = 'Corrigido', itens_afetados, 0)) / SUM(itens_afetados) FROM q) AS Problemas_corrigidos,
  (SELECT SUM(impacto_brl) FROM q) AS Investimento_afetado, (SELECT COUNT(*) FROM novapay_mkt.bruto_midia_diaria) AS Linhas_de_midia_avaliadas, (SELECT COUNT(*) FROM novapay_mkt.dim_campanha) AS Campanhas_no_cadastro,
  (SELECT COUNT(DISTINCT Semana) FROM novapay_mkt.painel_ajuste) AS Semanas_analisadas,
  (SELECT COUNTIF(u.verdadeiro BETWEEN r.custo_por_conta_min AND r.custo_por_conta_max) FROM novapay_mkt.modelo_resultado_canais r JOIN novapay_mkt.modelo_custo_tres_visoes u USING (canal)) AS Canais_dentro_da_faixa,
  -- custo da próxima conta, um cartão por canal na aba 2
  (SELECT MAX(IF(Canal = 'TV', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS TV,
  (SELECT MAX(IF(Canal = 'YouTube', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS YouTube,
  (SELECT MAX(IF(Canal = 'Meta', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS Meta,
  (SELECT MAX(IF(Canal = 'TikTok', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS TikTok,
  (SELECT MAX(IF(Canal = 'Google Search', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS Google_Search,
  (SELECT MAX(IF(Canal = 'Influenciadores', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS Influenciadores,
  (SELECT MAX(IF(Canal = 'CRM', Custo_da_proxima_conta, NULL)) FROM novapay_mkt.painel_canais) AS CRM;
