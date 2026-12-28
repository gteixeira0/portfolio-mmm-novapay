"""O resultado muda se mudarmos as suposições? Não lê o gabarito.
  roi_baixo / roi_alto: expectativa inicial de retorno 50% menor / 100% maior, igual para todos os canais
  versao_D: a candidata que melhor previu as últimas 13 semanas, mas perdeu no critério de escolha
  sem_crise: esquece de avisar o modelo sobre a Crise PIX"""
import json, comum
from comum import *
v = json.load(open(SAIDA / "escolha.json"))["versao"]; ref = pd.read_csv(SAIDA / "resultado_canais.csv").set_index("canal").custo_por_conta
todos = list(comum.CONTROLES); tab = {"referencia": ref}; info = {}
for nome, roi, ctr, ver in (("versao_D", (0.2, .9), todos, "D"), ("roi_baixo", (0.2 + np.log(.5), .9), todos, v), ("roi_alto", (0.2 + np.log(2), .9), todos, v), ("sem_crise", (0.2, .9), [c for c in todos if "crise" not in c], v)):
    comum.CONTROLES[:] = ctr; dados, df = entrada(); T = np.array(dados.kpi).shape[1]
    m, a = treinar(dados, especificacao(ver, T, priori_roi=roi)); inc = np.array(a.incremental_outcome(use_kpi=True)).reshape(-1, 7)
    tab[nome] = pd.Series(np.median(df[list(CANAIS)].sum().to_numpy() / inc, 0), index=list(CANAIS.values())); e = esperado(a).mean(0).sum(0); y = np.array(m.kpi).sum(0); s = df.time.unique().tolist().index("2026-03-16")
    info[nome] = dict(rhat=round(rhat(a), 3), erro_semana_crise=round(float(e[s] / y[s] - 1), 4)); print(nome, info[nome], flush=True)
t = pd.DataFrame(tab); t.round(2).to_csv(SAIDA / "sensibilidade.csv"); json.dump(info, open(SAIDA / "sensibilidade_info.json", "w")); print(t.round(1).to_string())
