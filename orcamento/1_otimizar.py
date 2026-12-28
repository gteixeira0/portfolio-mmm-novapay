"""Divide a verba de 2027 pelo modelo. Não lê o gabarito."""
import json
from resposta import *
am = np.load(MOD / "amostras_modelo.npz"); C = contas_modelo(am); np.save(SAI / "curvas_amostras.npy", C.astype(np.float32)); media = C.mean(0)
planos = {"Atual": ATUAL} | {n: otimizar(media, l) for n, l in LIMITES.items()} | {"Pelo último clique": pelo_ultimo_clique()}
base = em_unidades(C, ATUAL); q = lambda x: np.percentile(x, [50, 5, 95]); res, det = [], []
for n, u in planos.items():
    v = em_unidades(C, u); g = v.sum(1) - base.sum(1); m, lo, hi = q(g); tot = v.sum(1)
    res.append(dict(plano=n, verba=int(u.sum() * UNID), contas_midia=round(np.median(tot)), ganho=round(g.mean()), ganho_min=round(lo), ganho_max=round(hi), ganho_pct_total=round(g.mean() / CONTAS_12M, 5),
        ganho_pct_midia=round(g.mean() / base.sum(1).mean(), 5), chance_de_ganhar=round(float((g > 0).mean()), 4), custo_por_conta=round(u.sum() * UNID / tot.mean(), 2)))
    for k, c in enumerate(CANAIS):
        d = v[:, k] - base[:, k]; _, a, b = q(d)
        det.append(dict(plano=n, canal=c, verba_atual=int(ATUAL[k] * UNID), verba=int(u[k] * UNID), mudanca_pct=round(u[k] / ATUAL[k] - 1, 4), participacao=round(u[k] / u.sum(), 4), contas=round(v[:, k].mean()), ganho=round(d.mean()), ganho_min=round(a), ganho_max=round(b)))
R, D = pd.DataFrame(res), pd.DataFrame(det); R.to_csv(SAI / "planos.csv", index=False); D.to_csv(SAI / "planos_por_canal.csv", index=False)
# e se a verba total mudar? divisão ótima em cada nível, mesmo limite de 30% por canal
niv = []
for p in (-.2, -.1, 0, .1, .2):
    t = int(round(ATUAL.sum() * (1 + p))); u = otimizar(media, LIMITE, t); g = em_unidades(C, u).sum(1) - base.sum(1); niv.append(dict(verba_vs_atual=p, verba=int(t * UNID), ganho=round(g.mean()), ganho_min=round(q(g)[1]), ganho_max=round(q(g)[2]), **{c: int(x * UNID) for c, x in zip(CANAIS, u)}))
pd.DataFrame(niv).to_csv(SAI / "niveis_de_verba.csv", index=False)
json.dump({n: [int(x) for x in u] for n, u in planos.items()}, open(SAI / "planos.json", "w"), ensure_ascii=False)
pd.set_option("display.width", 250); print(R.to_string(index=False)); print(D.pivot(index="canal", columns="plano", values="mudanca_pct").loc[CANAIS, list(planos)].mul(100).round(0).to_string())
print(D[D.plano == "Recomendado"].to_string(index=False)); print(pd.DataFrame(niv).to_string(index=False))
