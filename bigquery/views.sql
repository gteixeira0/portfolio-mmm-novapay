-- Entrada do modelo: uma linha por semana e região, já limpa. Não usa nenhuma tabela gabarito_*.
CREATE OR REPLACE VIEW novapay_mkt.vw_entrada_modelo
OPTIONS (description = 'Entrada do MMM: contas, investimento por canal e controles, por semana e região (dados simulados)') AS
SELECT
  c.semana, c.regiao, c.novas_contas, r.mercado_potencial,
  m.* EXCEPT (semana, regiao),
  k.* EXCEPT (semana)
FROM novapay_mkt.fato_contas_semanal AS c
JOIN novapay_mkt.dim_regiao AS r USING (regiao)
JOIN novapay_mkt.controles_semanais AS k USING (semana)
JOIN (
  SELECT * FROM (SELECT semana, regiao, canal, investimento FROM novapay_mkt.fato_midia_semanal)
  PIVOT (SUM(investimento) AS inv FOR canal IN (
    'TV' AS tv, 'YouTube' AS youtube, 'Meta' AS meta, 'TikTok' AS tiktok,
    'Google Search' AS search, 'Influenciadores' AS influenciadores, 'CRM' AS crm))
) AS m ON m.semana = c.semana AND m.regiao = c.regiao;
