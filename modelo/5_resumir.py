"""Junta os diagnósticos em tabelas prontas para o BigQuery."""
import csv, json
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "dados/modelo"; j = lambda n: json.load(open(P / n)); d, e, s = j("diagnostico.json"), j("escolha.json"), j("sensibilidade_info.json")
t = {r["versao"]: r for r in csv.DictReader(open(P / "comparacao_versoes.csv"))}[d["versao"]]
def grava(n, linhas): csv.writer(open(P / n, "w"), lineterminator="\n").writerows(linhas)
grava("diagnostico.csv", [("medida", "valor", "nota"), ("Convergência (R-hat máximo)", d["rhat_max"], "Ideal abaixo de 1,1"), ("Divergências na amostragem", d["divergencias"], f"de {d['amostras']} amostras"),
    ("Erro nacional por semana, todas as semanas", d["wmape_nacional"], "wMAPE"), ("R² nacional", d["r2_nacional"], ""), ("Semanas dentro da faixa de 90%", d["cobertura_faixa_90"], "Ideal perto de 0,90"),
    ("Erro em células sorteadas não vistas", t["wmape_sorteio"], f"{e['celulas_sorteadas']} combinações de região e semana"), ("Erro nacional nas últimas 13 semanas não vistas", t["wmape_nacional_ultimas13"], "wMAPE"),
    ("Erro de uma previsão simples nas mesmas 13 semanas", e["wmape_ingenuo_nacional_ultimas13"], "Mesma semana do ano anterior ajustada pelo crescimento"), ("Parte das contas vinda da mídia", d["participacao_midia"], "Mediana"),
    ("Erro na semana da Crise PIX sem avisar o modelo", s["sem_crise"]["erro_semana_crise"], "Modelo acima do real")])
r = list(csv.reader(open(P / "sensibilidade.csv"))); N = {"referencia": "Modelo final", "versao_D": "Versão D (mais nós)", "roi_baixo": "Expectativa de retorno menor", "roi_alto": "Expectativa de retorno maior", "sem_crise": "Sem avisar a Crise PIX"}
grava("sensibilidade_longa.csv", [("canal", "cenario", "custo_por_conta")] + [(x[0], N[c], v) for x in r[1:] for c, v in zip(r[0][1:], x[1:])])
