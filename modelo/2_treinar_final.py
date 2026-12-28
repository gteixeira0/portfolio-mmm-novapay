"""Treina a versão escolhida com as 153 semanas e grava os resultados. Não lê o gabarito.
Intervalos: 90% de probabilidade (percentis 5 e 95). Valor central: mediana."""
import json
from comum import *
versao = json.load(open(SAIDA / "escolha.json"))["versao"]
dados, df = entrada(); T = np.array(dados.kpi).shape[1]
m, a = treinar(dados, especificacao(versao, T), cadeias=4, adapta=1000, aquece=500, guarda=1000, semente=2027)
sem, reg, can = [str(x)[:10] for x in dados.time.values], [str(x) for x in dados.geo.values], [str(x) for x in dados.media_channel.values]
p = lambda x, ax=0: np.percentile(x, [50, 5, 95], axis=ax)
amostras = lambda nome: np.array(m.inference_data.posterior[nome]).reshape(-1, len(can))
junta = lambda x: np.array(x).reshape(-1, *np.array(x).shape[2:])

gasto = df[list(CANAIS)].sum().to_numpy()
inc = junta(a.incremental_outcome(use_kpi=True)); mroi = junta(a.marginal_roi(.01, use_kpi=True))
alfa, ec = amostras("alpha_m"), amostras("ec_m"); total = np.array(m.kpi).sum(); mes = VALOR_CONTA / 12
linhas = []
for k, c in enumerate(can):
    n, cp, mg, al, e = p(inc[:, k]), p(gasto[k] / inc[:, k]), p(1 / mroi[:, k]), p(alfa[:, k]), p(ec[:, k])
    linhas.append(dict(canal=c, investimento=round(gasto[k], 2), contas=n[0], contas_min=n[1], contas_max=n[2], participacao_contas=n[0] / total,
        custo_por_conta=cp[0], custo_por_conta_min=cp[1], custo_por_conta_max=cp[2], custo_proxima_conta=mg[0], custo_proxima_conta_min=mg[1], custo_proxima_conta_max=mg[2],
        roi_12m=VALOR_CONTA / cp[0], meses_para_se_pagar=cp[0] / mes, decaimento=al[0], decaimento_min=al[1], decaimento_max=al[2], meia_saturacao=e[0], meia_saturacao_min=e[1], meia_saturacao_max=e[2]))
res = pd.DataFrame(linhas); res.round(4).to_csv(SAIDA / "resultado_canais.csv", index=False)

# contribuição por semana, região e origem; base = esperado menos mídia
isr = junta(a.incremental_outcome(aggregate_geos=False, aggregate_times=False, use_kpi=True)).astype(np.float32); e = esperado(a)
base = e - isr.sum(-1); out = []
for g, r in enumerate(reg):
    for o, x in [("Base", base[:, g])] + [(c, isr[:, g, :, k]) for k, c in enumerate(can)]:
        for t, v in enumerate(x.mean(0)): out.append((sem[t], r, o, round(float(v), 2)))
pd.DataFrame(out, columns=["semana", "regiao", "origem", "contas"]).sort_values(["semana", "regiao"], kind="stable").to_csv(SAIDA / "contribuicao_semanal.csv", index=False)

# ajuste nacional, com faixa que inclui o ruído das contas
y, pop = np.array(m.kpi), np.array(m.population); sig = np.array(m.inference_data.posterior.sigma).reshape(-1, len(reg)) * np.array(m.kpi_transformer._population_scaled_stdev) * pop
rng = np.random.default_rng(1); prev = e.sum(1) + rng.normal(size=(len(e), T)) * np.sqrt((sig ** 2).sum(1))[:, None]; q = p(prev)
pd.DataFrame(dict(semana=sem, contas_reais=y.sum(0).round().astype(int), contas_modelo=e.sum(1).mean(0).round(1), minimo=q[1].round(1), maximo=q[2].round(1))).to_csv(SAIDA / "ajuste_semanal.csv", index=False)

# curva de resposta: e se o canal tivesse recebido de 0 a 2x a verba, com o mesmo calendário?
cv = []
for f in np.arange(0, 2.01, .1):
    x = junta(a.incremental_outcome(use_kpi=True, scaling_factor1=float(max(f, 1e-6)))) if f else np.zeros_like(inc)
    for k, c in enumerate(can): q = p(x[:, k]); cv.append((c, round(f, 1), round(gasto[k] * f * 52 / T, 2), *(round(v * 52 / T, 1) for v in q)))
pd.DataFrame(cv, columns=["canal", "fator", "investimento_ano", "contas_ano", "contas_ano_min", "contas_ano_max"]).to_csv(SAIDA / "curva_resposta.csv", index=False)
w = alfa[:, None, :] ** np.arange(9)[None, :, None]
pd.DataFrame([(c, s, *np.round(p(w[:, s, k]), 4)) for k, c in enumerate(can) for s in range(9)], columns=["canal", "semanas_depois", "efeito_restante", "minimo", "maximo"]).to_csv(SAIDA / "duracao_efeito.csv", index=False)

cob = float(((y.sum(0) >= np.percentile(prev, 5, 0)) & (y.sum(0) <= np.percentile(prev, 95, 0))).mean()); yb, eb = y.sum(0), e.sum(1).mean(0)
diag = dict(versao=versao, rhat_max=round(rhat(a), 4), divergencias=int(np.array(m.inference_data.sample_stats.diverging).sum()), amostras=len(e), wmape_regiao_semana=round(wmape(y, e.mean(0)), 4),
            wmape_nacional=round(wmape(yb, eb), 4), r2_nacional=round(float(1 - ((yb - eb) ** 2).sum() / ((yb - yb.mean()) ** 2).sum()), 4), cobertura_faixa_90=round(cob, 4), participacao_midia=round(float(np.median(inc.sum(1)) / total), 4))
json.dump(diag, open(SAIDA / "diagnostico.json", "w"), ensure_ascii=False, indent=1)
post = {v: np.array(m.inference_data.posterior[v]) for v in ("alpha_m", "ec_m", "slope_m", "beta_gm", "roi_m")}
np.savez_compressed(SAIDA / "amostras_modelo.npz", **post, incremental=inc, escala_midia=np.array(m.media_tensors.media_transformer._population_scaled_median_m) if hasattr(m.media_tensors, "media_transformer") and hasattr(m.media_tensors.media_transformer, "_population_scaled_median_m") else np.array([]), desvio_kpi=np.array(m.kpi_transformer._population_scaled_stdev), regioes=np.array(reg), canais=np.array(can))
print(json.dumps(diag, ensure_ascii=False)); print(res[["canal", "custo_por_conta", "custo_por_conta_min", "custo_por_conta_max", "custo_proxima_conta", "custo_proxima_conta_min", "custo_proxima_conta_max", "decaimento", "meia_saturacao"]].round(2).to_string(index=False))
try: model.save_mmm(m, str(SAIDA / "modelo.pkl"))          # uso local na etapa de orçamento; não vai para o GitHub
except Exception as erro: print("modelo.pkl não foi salvo:", erro)
