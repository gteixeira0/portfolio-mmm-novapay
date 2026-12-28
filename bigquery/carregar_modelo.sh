#!/bin/bash
# Carrega os resultados do modelo no BigQuery. Uso: ./bigquery/carregar_modelo.sh <ID_DO_PROJETO_GCP>
set -euo pipefail
PROJ="${1:?Informe o ID do projeto GCP}"; DS="novapay_mkt"; DIR="$(cd "$(dirname "$0")/.." && pwd)/dados/modelo"
carregar () { echo "→ modelo_$1"; bq --quiet --project_id="$PROJ" load --replace --source_format=CSV --skip_leading_rows=1 --encoding=UTF-8 "$DS.modelo_$1" "$DIR/$2" "$3"; }
carregar resultado_canais "resultado_canais.csv" "canal:STRING,$(head -1 "$DIR/resultado_canais.csv" | tr ',' '\n' | tail -n +2 | sed 's/$/:FLOAT/' | paste -sd, -)"
carregar contribuicao_semanal contribuicao_semanal.csv semana:DATE,regiao:STRING,origem:STRING,contas:FLOAT
carregar ajuste_semanal ajuste_semanal.csv semana:DATE,contas_reais:INTEGER,contas_modelo:FLOAT,minimo:FLOAT,maximo:FLOAT
carregar curva_resposta curva_resposta.csv canal:STRING,fator:FLOAT,investimento_ano:FLOAT,contas_ano:FLOAT,contas_ano_min:FLOAT,contas_ano_max:FLOAT
carregar duracao_efeito duracao_efeito.csv canal:STRING,semanas_depois:INTEGER,efeito_restante:FLOAT,minimo:FLOAT,maximo:FLOAT
carregar conferencia_gabarito conferencia_gabarito.csv canal:STRING,medida:STRING,verdadeiro:FLOAT,modelo:FLOAT,minimo:FLOAT,maximo:FLOAT,erro:FLOAT,verdade_dentro_da_faixa:STRING
carregar custo_tres_visoes ultimo_clique_vs_modelo.csv canal:STRING,verdadeiro:FLOAT,modelo:FLOAT,ultimo_clique:FLOAT
carregar sensibilidade sensibilidade_longa.csv canal:STRING,cenario:STRING,custo_por_conta:FLOAT
carregar diagnostico diagnostico.csv medida:STRING,valor:FLOAT,nota:STRING
carregar curva_conferida curva_resposta_conferida.csv canal:STRING,fator:FLOAT,investimento_ano:FLOAT,contas_ano:FLOAT,contas_ano_min:FLOAT,contas_ano_max:FLOAT,contas_ano_verdade:FLOAT
