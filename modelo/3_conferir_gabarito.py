"""Único script da modelagem que abre o gabarito. Roda depois que o modelo final está gravado."""
from comum import SAIDA, RAIZ, CANAIS
import numpy as np, pandas as pd
g = pd.read_csv(RAIZ / "dados/gabarito/parametros_verdadeiros.csv").set_index("canal"); r = pd.read_csv(SAIDA / "resultado_canais.csv").set_index("canal")
v = pd.read_csv(RAIZ / "dados/gabarito/contribuicao_verdadeira_semanal.csv"); uc = pd.read_csv(RAIZ / "dados/bruto/ultimo_clique_semanal.csv").groupby("canal_ultimo_clique").contas.sum()
met = [("custo_por_conta", "custo_por_conta_incremental"), ("custo_proxima_conta", "custo_da_proxima_conta"), ("decaimento", "decaimento"), ("meia_saturacao", "ec"), ("contas", "contas_incrementais")]
lin = []
for c in CANAIS.values():
    for m, n in met:
        e, lo, hi, t = r.loc[c, m], r.loc[c, m + "_min"], r.loc[c, m + "_max"], g.loc[c, n]
        lin.append((c, m, t, e, lo, hi, e / t - 1, "Sim" if lo <= t <= hi else "Não"))
d = pd.DataFrame(lin, columns=["canal", "medida", "verdadeiro", "modelo", "minimo", "maximo", "erro", "verdade_dentro_da_faixa"]); d.round(4).to_csv(SAIDA / "conferencia_gabarito.csv", index=False)
for m, _ in met:
    x = d[d.medida == m]; print(f"\n{m}: {sum(x.verdade_dentro_da_faixa == 'Sim')}/7 dentro da faixa | erro típico {x.erro.abs().median():.0%}")
    print(x[["canal", "verdadeiro", "modelo", "minimo", "maximo", "erro", "verdade_dentro_da_faixa"]].round(2).to_string(index=False))
b = pd.DataFrame({"verdadeiro": g.custo_por_conta_incremental, "modelo": r.custo_por_conta, "ultimo_clique": r.investimento / uc.reindex(r.index)}); b.round(2).to_csv(SAIDA / "ultimo_clique_vs_modelo.csv")
print("\nCusto por conta, três visões\n", b.round(0).to_string())
pr = lambda s: s.rank().corr(b.verdadeiro.rank())
print("Ordem dos canais (1 = idêntica à verdadeira): modelo %.2f | último clique (sem TV) %.2f" % (pr(b.modelo), b.ultimo_clique.drop("TV").rank().corr(b.verdadeiro.drop("TV").rank())))
print("Erro absoluto médio no custo (sem TV): modelo %.0f%% | último clique %.0f%%" % tuple(100 * (b[k].drop("TV") / b.verdadeiro.drop("TV") - 1).abs().mean() for k in ("modelo", "ultimo_clique")))
print("Parte da mídia: verdadeira %.1f%% | modelo %.1f%%" % (100 * g.contas_incrementais.sum() / v.contas_esperadas.sum(), 100 * r.participacao_contas.sum()))

# Curvas: quantas contas o canal traria com 0,5x a 2x a verba, no modelo e na verdade?
import sys
sys.path.insert(0, str(RAIZ / "simulacao")); from parametros import VERDADE
mid = pd.read_csv(SAIDA / "entrada_modelo.csv"); nomes = dict(zip(CANAIS.values(), CANAIS)); ch = list(CANAIS.values())
merc = mid.groupby("regiao").mercado_potencial.first()
def contas_verdade(c, f):
    a, L, ec, k = VERDADE[c][:4]; x = mid.pivot(index="regiao", columns="semana", values=nomes[c]).div(merc, axis=0).to_numpy() * f / g.loc[c, "mediana_investimento_por_mercado"]
    w = a ** np.arange(L + 1); w /= w.sum(); z = sum(w[i] * np.pad(x, ((0, 0), (i, 0)))[:, :x.shape[1]] for i in range(L + 1))
    return float((g.loc[c, "beta"] * z ** k / (z ** k + ec ** k) * merc.to_numpy()[:, None]).sum()) * 52 / 153
cv = pd.read_csv(SAIDA / "curva_resposta.csv"); cv["contas_ano_verdade"] = [round(contas_verdade(c, f), 1) for c, f in zip(cv.canal, cv.fator)]
cv.to_csv(SAIDA / "curva_resposta_conferida.csv", index=False)
um = cv[cv.fator == 1].set_index("canal").contas_ano_verdade * 153 / 52
print("\nConferência da fórmula (deve ser 1):", (um / g.contas_incrementais).round(3).to_dict())
z = cv[cv.fator.isin([.5, .7, 1.3, 1.5, 2.])].copy(); b1 = cv[cv.fator == 1].set_index("canal")
z["modelo"] = z.contas_ano / z.canal.map(b1.contas_ano) - 1; z["verdade"] = z.contas_ano_verdade / z.canal.map(b1.contas_ano_verdade) - 1
print("Variação das contas do canal ao mudar a verba (modelo | verdade)\n", z.pivot(index="canal", columns="fator", values=["modelo", "verdade"]).reindex(ch).mul(100).round(0).astype(int).to_string())
d2 = cv[(cv.fator > 0)]; print("Curva verdadeira dentro da faixa, por canal:", (((d2.contas_ano_verdade >= d2.contas_ano_min) & (d2.contas_ano_verdade <= d2.contas_ano_max)).groupby(d2.canal).mean()).reindex(ch).round(2).to_dict())
