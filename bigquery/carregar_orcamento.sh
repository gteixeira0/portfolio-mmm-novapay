#!/bin/bash
# Carrega o orçamento de 2027 no BigQuery. Uso: ./bigquery/carregar_orcamento.sh <ID_DO_PROJETO_GCP>
set -euo pipefail
PROJ="${1:?Informe o ID do projeto GCP}"; DS="novapay_mkt"; DIR="$(cd "$(dirname "$0")/.." && pwd)/dados/orcamento"
# primeira coluna texto (ou as N primeiras), demais numéricas
carregar () { local n="$3" e; e=$(head -1 "$DIR/$2" | tr ',' '\n' | sed 's/Google Search/google_search/' | iconv -f UTF-8 -t ASCII//TRANSLIT | tr 'A-Z' 'a-z' | awk -v n="$n" '{print $0 (NR<=n ? ":STRING" : ":FLOAT")}' | paste -sd, -)
  echo "→ orcamento_$1"; bq --quiet --project_id="$PROJ" load --replace --source_format=CSV --skip_leading_rows=1 --encoding=UTF-8 "$DS.orcamento_$1" "$DIR/$2" "$e"; }
carregar planos planos.csv 1
carregar planos_por_canal planos_por_canal.csv 2
carregar niveis_de_verba niveis_de_verba.csv 0
carregar robustez robustez.csv 1
carregar direcao_por_canal direcao_por_canal.csv 1
carregar conferencia_planos conferencia_planos.csv 1
carregar conferencia_por_canal conferencia_por_canal.csv 2
