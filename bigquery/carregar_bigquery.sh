#!/bin/bash
# Carrega a base simulada do MMM da NovaPay no BigQuery. Pode rodar de novo: as tabelas são substituídas.
# Uso: ./bigquery/carregar_bigquery.sh <ID_DO_PROJETO_GCP>     (requer bq autenticado)
set -euo pipefail
PROJ="${1:?Informe o ID do projeto GCP}"; DS="novapay_mkt"
DIR="$(cd "$(dirname "$0")/.." && pwd)"
bq --project_id="$PROJ" show "$PROJ:$DS" >/dev/null 2>&1 || \
  bq --project_id="$PROJ" --location=US mk --dataset --description "NovaPay Brasil (dados simulados) — Marketing Mix Model" "$PROJ:$DS"
carregar () { echo "→ $1"; bq --quiet --project_id="$PROJ" load --replace --source_format=CSV --skip_leading_rows=1 --encoding=UTF-8 "$DS.$1" "$DIR/dados/$2" "$DIR/bigquery/schemas/$1.json"; }
carregar dim_canal                     bruto/dim_canal.csv
carregar dim_regiao                    bruto/dim_regiao.csv
carregar dim_campanha                  bruto/dim_campanha.csv
carregar pausas_planejadas             bruto/pausas_planejadas.csv
carregar bruto_midia_diaria            bruto/midia_diaria.csv
carregar fato_midia_diaria             tratado/fato_midia_diaria.csv
carregar fato_midia_semanal            tratado/fato_midia_semanal.csv
carregar fato_contas_semanal           bruto/contas_semanais.csv
carregar fato_ultimo_clique_semanal    bruto/ultimo_clique_semanal.csv
carregar controles_semanais            bruto/controles_semanais.csv
carregar log_qualidade                 tratado/log_qualidade.csv
carregar gabarito_parametros           gabarito/parametros_verdadeiros.csv
carregar gabarito_contribuicao_semanal gabarito/contribuicao_verdadeira_semanal.csv
echo "→ views"
bq --quiet --project_id="$PROJ" query --use_legacy_sql=false --dataset_id="$PROJ:$DS" < "$DIR/bigquery/views.sql"
echo "Concluído: $PROJ:$DS"
