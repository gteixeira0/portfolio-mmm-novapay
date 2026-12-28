#!/bin/bash
# Exporta a entrada do modelo do BigQuery. Uso: ./modelo/0_exportar_entrada.sh <ID_DO_PROJETO_GCP>
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p dados/modelo
bq query --quiet --use_legacy_sql=false --format=csv --max_rows=2000 --project_id="${1:?Informe o ID do projeto GCP}" "SELECT * FROM novapay_mkt.vw_entrada_modelo ORDER BY semana, regiao" > dados/modelo/entrada_modelo.csv
