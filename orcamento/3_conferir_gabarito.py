"""Único script do orçamento que abre o gabarito: se a NovaPay seguisse cada plano, quantas contas ganharia de verdade na simulação?"""
import sys, json
from resposta import *
sys.path.insert(0, str(RAIZ / "simulacao")); from parametros import VERDADE
g = pd.read_csv(RAIZ / "dados/gabarito/parametros_verdadeiros.csv").set_index("canal").loc[CANAIS]
def verdade(circular=True, fat=FATORES):
    x = X[:, -ANO:] if circular else X; out = np.zeros((7, len(fat)))
    for k, c in enumerate(CANAIS):
        a, L, ec, s = VERDADE[c][:4]; z = adstock(x[..., k] / POP[:, None] / g.mediana_investimento_por_mercado.iloc[k], np.array([a]), L, circular)[0]
        for j, f in enumerate(fat):
            if f: zz = (z * f) ** s; out[k, j] = (zz / (zz + ec ** s) * POP[:, None]).sum() * g.beta.iloc[k]
    return out
conf = verdade(False, np.array([1.]))[:, 0] / g.contas_incrementais.to_numpy(); assert np.allclose(conf, 1, atol=1e-3), conf
V = verdade(); P = {n: np.array(u) for n, u in json.load(open(SAI / "planos.json")).items()}; P["Melhor possível (gabarito)"] = otimizar(V)
t0 = em_unidades(V, ATUAL); est = pd.read_csv(SAI / "planos.csv").set_index("plano"); lin, det = [], []
for n, u in P.items():
    d = em_unidades(V, u) - t0; e = est.loc[n] if n in est.index else None
    lin.append(dict(plano=n, ganho_previsto=e.ganho if e is not None else None, previsto_min=e.ganho_min if e is not None else None, previsto_max=e.ganho_max if e is not None else None, ganho_verdadeiro=round(d.sum()), ganho_verdadeiro_pct_total=round(d.sum() / CONTAS_12M, 5)))
    det += [dict(plano=n, canal=c, verba=int(u[k] * UNID), ganho_verdadeiro=round(d[k])) for k, c in enumerate(CANAIS)]
R, D = pd.DataFrame(lin), pd.DataFrame(det); R.to_csv(SAI / "conferencia_planos.csv", index=False); D.to_csv(SAI / "conferencia_por_canal.csv", index=False)
print(R.to_string(index=False)); print(D.pivot(index="canal", columns="plano", values="ganho_verdadeiro").loc[CANAIS, list(P)].to_string()); print(D.pivot(index="canal", columns="plano", values="verba").loc[CANAIS, list(P)].div(1e6).to_string())
r = R.set_index("plano").ganho_verdadeiro; print("Parte do ganho possível capturada: %.0f%%" % (100 * r["Recomendado"] / r["Melhor possível (gabarito)"]))
