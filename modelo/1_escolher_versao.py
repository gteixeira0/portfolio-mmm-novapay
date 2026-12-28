"""Compara as versões candidatas em dados que o modelo não viu. Não lê o gabarito.

REGRA DE ESCOLHA, escrita antes dos resultados:
  1) só concorre quem converge (R-hat < 1,1) nos dois testes;
  2) vence a maior log-densidade preditiva nos 15% de células (região x semana) sorteadas;
  3) empate (diferença < 0,01): vence a saturação aberta, porque a padrão já supõe que todo canal satura perto do
     gasto típico, e isso decidiria o orçamento no lugar dos dados; depois, a de menos nós.
O teste das últimas 13 semanas mede previsão e é só informativo: nele a base, e não a mídia, domina o erro.
"""
import json, time
from comum import *
dados, df = entrada(); G, T = np.array(dados.kpi).shape
fim = np.zeros((G, T), bool); fim[:, -TESTE:] = True
rng = np.random.default_rng(2026); sorteio = np.zeros((G, T), bool)
for t in range(T):                                   # nunca a semana inteira: sobram regiões para comparar
    sorteio[rng.choice(G, rng.choice([0, 1, 2], p=[.35, .55, .10]), replace=False), t] = True
linhas = []
for v, (nos, sat) in CANDIDATAS.items():
    r = {"versao": v, "nos": nos, "saturacao": sat}
    for nome, fora, ult in (("sorteio", sorteio, None), ("ultimas13", fim, T - TESTE - 1)):
        t0 = time.time(); m, a = treinar(dados, especificacao(v, T, fora, ult)); e, y = esperado(a), np.array(m.kpi); em = e.mean(0)
        r |= {f"rhat_{nome}": round(rhat(a), 3), f"wmape_{nome}": round(wmape(y[fora], em[fora]), 4), f"wmape_treino_{nome}": round(wmape(y[~fora], em[~fora]), 4),
              f"logpred_{nome}": round(log_pred(m, e, fora), 4)}
        if nome == "ultimas13": r["wmape_nacional_ultimas13"] = round(wmape(y[:, -TESTE:].sum(0), em[:, -TESTE:].sum(0)), 4)
        print(v, nome, f"{time.time()-t0:.0f}s", {k: x for k, x in r.items() if k.endswith(nome)}, flush=True)
    linhas.append(r)
y = np.array(dados.kpi); cres = y[:, -2*TESTE:-TESTE].sum() / y[:, -2*TESTE-52:-TESTE-52].sum()
ing = y[:, -TESTE-52:-52] * cres
tab = pd.DataFrame(linhas); ok = tab[(tab.rhat_sorteio < 1.1) & (tab.rhat_ultimas13 < 1.1)]
emp = ok[ok.logpred_sorteio > ok.logpred_sorteio.max() - .01].assign(o=lambda d: d.saturacao.map({"aberta": 0, "padrão": 1})).sort_values(["o", "nos"])
tab["escolhida"] = np.where(tab.versao == emp.iloc[0].versao, "Sim", "Não"); tab.to_csv(SAIDA / "comparacao_versoes.csv", index=False)
json.dump({"versao": emp.iloc[0].versao, "celulas_sorteadas": int(sorteio.sum()), "wmape_ingenuo_ultimas13": round(wmape(y[:, -TESTE:], ing), 4),
           "wmape_ingenuo_nacional_ultimas13": round(wmape(y[:, -TESTE:].sum(0), ing.sum(0)), 4)}, open(SAIDA / "escolha.json", "w"), ensure_ascii=False)
print(tab.T.to_string()); print(open(SAIDA / "escolha.json").read())
