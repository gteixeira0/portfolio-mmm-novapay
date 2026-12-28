"""A recomendação resiste a outras versões do modelo e à incerteza? Não lê o gabarito.
Retreina três variações da etapa 3 e pergunta: com elas, a recomendação ainda ganha contas? E a divisão ótima seria outra?"""
import sys, json; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "modelo"))
from comum import entrada, especificacao, treinar, rhat
from resposta import *
v = json.load(open(MOD / "escolha.json"))["versao"]; dados, d = entrada(); T = len(SEM); U = None; lin = []
for nome, ver, roi in (("Versão D (mais nós)", "D", (0.2, .9)), ("Expectativa de retorno menor", v, (0.2 + np.log(.5), .9)), ("Expectativa de retorno maior", v, (0.2 + np.log(2), .9))):
    m, a = treinar(dados, especificacao(ver, T, priori_roi=roi)); p = m.inference_data.posterior
    am = {k: np.array(p[k]) for k in ("alpha_m", "ec_m", "slope_m", "beta_gm")} | {"escala_midia": np.array(m.media_tensors.media_transformer._population_scaled_median_m), "desvio_kpi": np.array(m.kpi_transformer._population_scaled_stdev), "regioes": np.array([str(x) for x in dados.geo.values])}
    C = contas_modelo(am); U = json.load(open(SAI / "planos.json")); rec = np.array(U["Recomendado"]); g = (em_unidades(C, rec) - em_unidades(C, ATUAL)).sum(1); o = otimizar(C.mean(0))
    go = (em_unidades(C, o) - em_unidades(C, ATUAL)).sum(1).mean()
    lin.append(dict(variacao=nome, rhat=round(rhat(a), 3), ganho_da_recomendacao=round(g.mean()), ganho_min=round(np.percentile(g, 5)), ganho_max=round(np.percentile(g, 95)), chance_de_ganhar=round(float((g > 0).mean()), 4), melhor_ganho_nesta_versao=round(go), **{c: int(x * UNID) for c, x in zip(CANAIS, o)}))
    print(lin[-1], flush=True)
pd.DataFrame(lin).to_csv(SAI / "robustez.csv", index=False)
# em quantas das amostras do modelo final cada canal deveria subir ou cair?
C = np.load(SAI / "curvas_amostras.npy")[::10].astype(float); S = np.array([otimizar(c) for c in C])
pd.DataFrame(dict(canal=CANAIS, sobe=(S > ATUAL).mean(0).round(3), cai=(S < ATUAL).mean(0).round(3), no_teto=(S == faixa(LIMITE)[1]).mean(0).round(3), no_piso=(S == faixa(LIMITE)[0]).mean(0).round(3))).to_csv(SAI / "direcao_por_canal.csv", index=False)
print(open(SAI / "direcao_por_canal.csv").read())
