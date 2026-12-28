"""Gera a base simulada do MMM da NovaPay (fictícia).

Saídas
  dados/bruto/     o que o time de dados receberia, com problemas de qualidade injetados
  dados/gabarito/  a verdade da simulação. Só a validação pode ler; limpeza e modelo não.
Uso: python3 simulacao/gerar_base.py      (requer numpy)
"""
import csv, datetime as dt, json
from pathlib import Path
import numpy as np
from parametros import *

RAIZ = Path(__file__).resolve().parent.parent
REF, BRUTO, GAB = RAIZ / "dados/referencia", RAIZ / "dados/bruto", RAIZ / "dados/gabarito"
rng = np.random.default_rng(SEMENTE)
T, G, C = SEMANAS, len(REGIOES), CANAIS
SEMANA = [INICIO + dt.timedelta(weeks=i) for i in range(T)]
FIM = INICIO + dt.timedelta(weeks=T, days=-1)
def s(a, m, d): return (dt.date(a, m, d) - INICIO).days // 7
def grava(caminho, cab, linhas):
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(cab); w.writerows(linhas)
def serie_bcb(arq):
    return {dt.datetime.strptime(x["data"], "%d/%m/%Y").date(): float(x["valor"]) for x in json.load(open(REF / arq))}

pop = {r["D1N"]: float(r["V"]) for r in json.load(open(REF / "ibge_censo2022_populacao_regiao.json"))[1:]}
POP = np.array([pop[r] for r in REGIOES])
PRES = np.array(PRESENCA) / sum(PRESENCA)
# Mercado potencial: população do país distribuída pela presença da marca. É a escala regional do modelo.
MERCADO = np.round(PRES * POP.sum())

# ------------------------------------------------ 1. investimento semanal planejado
u = lambda n, a, b: rng.uniform(a, b, n)
bf = [s(2024, 11, 29), s(2025, 11, 28), s(2026, 11, 27)]
crise = s(2026, 3, 16)
flights = [s(a, m, d) for a in (2024, 2025, 2026) for m, d in ((1, 15), (5, 6), (8, 5), (11, 2))]
nac = {}
tv = np.zeros(T)
for i in flights: tv[i:i + 6] = u(len(tv[i:i + 6]), 700e3, 1400e3)
yt = u(T, 120e3, 220e3)
for i in flights[::2]: yt[i:i + 6] += .3 * tv[i:i + 6]
for i in rng.choice(np.arange(2, T - 4), 10, replace=False): yt[i:i + 3] += u(1, 150e3, 300e3)
meta = u(T, 380e3, 650e3)
corte, cartao, so_marca = s(2025, 4, 7), s(2024, 9, 2), s(2026, 5, 4)
meta[corte:corte + 8] *= .45; meta[cartao:cartao + 6] *= 1.4
for b in bf: meta[b - 1:b + 1] *= 1.35
ix = np.arange(T)
tk = np.select([ix < s(2024, 7, 1), ix < s(2025, 3, 3), ix < s(2026, 1, 5)], [40e3, 110e3, 180e3], 250e3) * u(T, .8, 1.2)
sea = u(T, 240e3, 440e3); sea[so_marca:so_marca + 6] *= .55
for b in bf: sea[b - 1:b + 1] *= 1.3
inf = u(T, 60e3, 110e3)
for i in rng.choice(np.arange(2, T - 3), 18, replace=False): inf[i:i + rng.integers(2, 4)] += u(1, 150e3, 400e3)
crm = u(T, 25e3, 55e3); regua = s(2025, 10, 6); crm[regua:] *= 1.4
nac = dict(zip(C, (tv, yt, meta, tk, sea, inf, crm)))
for c in ("Meta", "TikTok", "Influenciadores"): nac[c][crise] = 0; nac[c][crise + 1] *= .5

# divisão regional: muda no tempo, para o modelo comparar regiões na mesma semana
rollout, ho_tk, ho_meta, ho_sea = s(2025, 3, 3), s(2026, 6, 1), s(2025, 10, 6), s(2025, 8, 4)
pausas = []   # registro oficial de pausas planejadas (a checagem de completude consulta)
def pausa(c, r, i, n, motivo): pausas.append([c, r, SEMANA[i], SEMANA[i] + dt.timedelta(weeks=n, days=-1), motivo])
plano = {}
for c in C:
    cota = PRES * .75 + POP / POP.sum() * .25 if c == "TV" else PRES
    sh = cota * rng.lognormal(0, .30, (T, G))
    if c == "TikTok": sh[:rollout, 2:] *= .1; sh[ho_tk:ho_tk + 4, 2] = 0
    if c == "Meta": sh[ho_meta:ho_meta + 4, 1] = 0
    if c == "Google Search": sh[ho_sea:ho_sea + 6, 3] *= .3
    if c == "TV":
        for i in flights[1::4]: sh[i:i + 6, 2] = 0
        for i in flights[2::4]: sh[i:i + 6, 1:] *= .3
    if c == "Influenciadores":
        p = np.where(nac[c] > 160e3)[0]; foco = rng.integers(0, G, len(p)); sh[p] *= .4; sh[p, foco] *= 6
        for n, i in enumerate(range(6, T - 6, 13)):      # rodízio: 1 região de controle por trimestre, 6 semanas
            sh[i:i + 6, n % G] = 0; pausa(c, REGIOES[n % G], i, 6, "Rodízio trimestral: região de controle")
    plano[c] = nac[c][:, None] * sh / sh.sum(1, keepdims=True)
# troca da ferramenta de CRM, migrada por região (nacional seria invisível para o modelo)
for (a, m, d), regs in (((2024, 9, 2), (0, 2)), ((2024, 11, 4), (1, 3, 4)), ((2025, 6, 2), (0, 3)), ((2026, 2, 2), (1, 2, 4))):
    for g in regs: plano["CRM"][s(a, m, d):s(a, m, d) + 4, g] = 0; pausa("CRM", REGIOES[g], s(a, m, d), 4, "Troca de ferramenta de CRM")
pausa("Meta", "Sul", ho_meta, 4, "Teste regional: Meta desligado")
pausa("TikTok", "Nordeste", ho_tk, 4, "Teste regional: TikTok desligado")
for c in ("Meta", "TikTok", "Influenciadores"):
    for r in REGIOES: pausa(c, r, crise, 1, "Crise PIX: mídia pausada")

# ------------------------------------------------ 2. mídia diária correta (verdade)
NOME_CAMP = {}
def tema(c, i):
    if any(i in (b - 1, b) for b in bf) and c != "CRM": return "BLACKFRIDAY"
    if c == "TV": return {0: "VOLTA", 1: "CONTADIGITAL", 2: "CARTAO", 3: "FIMDEANO"}[next(k for k, f in enumerate(flights) if f <= i < f + 6) % 4]
    if c == "Meta" and cartao <= i < cartao + 6: return "CARTAO"
    if c == "Influenciadores": return "CUPOM" if nac[c][i] > 160e3 else "ALWAYSON"
    return "CADASTROINCOMPLETO" if c == "CRM" else "ALWAYSON"
def campanhas(c, i, g):
    if c != "Google Search" : return [(tema(c, i), 1.)]
    marca = so_marca <= i < so_marca + 6 or (g == 3 and ho_sea <= i < ho_sea + 6)
    return [("MARCA", 1.)] if marca else [("MARCA", .35), ("GENERICAS", .65)]
dia = []      # data, regiao, canal, campanha, investimento, impressoes, cliques
for c in C:
    cod, obj, _, cpm, ctr, pesos = CADASTRO[c]
    for i in range(T):
        infl = 1.25 if c not in ("CRM", "TV") and any(i in (b - 1, b) for b in bf) else 1.
        for g, r in enumerate(REGIOES):
            if plano[c][i, g] <= 0: continue
            w = np.array(pesos) * rng.lognormal(0, .06, 7); w /= w.sum()
            for tm, parte in campanhas(c, i, g):
                for k in range(7):
                    d = SEMANA[i] + dt.timedelta(days=k)
                    v = round(float(plano[c][i, g] * parte * w[k]), 2)
                    imp = int(round(v / (cpm * infl * rng.lognormal(0, .07)) * 1000))
                    clk = "" if ctr is None else int(rng.binomial(imp, min(ctr * rng.lognormal(0, .08), 1)))
                    nome = f"NP_{SIGLA[r]}_{cod}_{obj}_{d:%Y%m}_{tm}"
                    NOME_CAMP.setdefault(nome, (c, r, obj, d.strftime("%Y%m"), tm))
                    dia.append([d, r, c, nome, v, imp, clk])
dia.sort(key=lambda x: (x[0], C.index(x[2]), REGIOES.index(x[1]), x[3]))
inv = {c: np.zeros((T, G)) for c in C}   # semanal, somado do diário já arredondado
for d, r, c, _, v, *_ in dia: inv[c][(d - INICIO).days // 7, REGIOES.index(r)] += v

# ------------------------------------------------ 3. resposta da mídia (mesma forma do Meridian)
def adstock(x, a, L):
    w = a ** np.arange(L + 1); w /= w.sum(); y = np.zeros_like(x)
    for l in range(L + 1): y[l:] += w[l] * x[:len(x) - l]
    return y
MEDIANA = {c: float(np.median((inv[c] / MERCADO)[inv[c] > 0])) for c in C}
def resposta(c, x, beta):
    a, L, ec, k, _ = VERDADE[c]; z = adstock(x / MERCADO / MEDIANA[c], a, L)
    return beta * z ** k / (z ** k + ec ** k) * MERCADO
BETA = {c: inv[c].sum() / VERDADE[c][4] / resposta(c, inv[c], 1.).sum() for c in C}
contrib = {c: resposta(c, inv[c], BETA[c]) for c in C}
midia = sum(contrib.values())

# ------------------------------------------------ 4. base, sazonalidade e eventos
selic = serie_bcb("bcb_sgs432_selic_meta.json")
SELIC = np.array([np.mean([selic[w + dt.timedelta(days=k)] for k in range(7)]) for w in SEMANA])
F = {k: np.zeros(T, int) for k in ("black_friday", "pre_black_friday", "decimo_terceiro", "natal", "ano_novo", "carnaval", "acao_concorrente", "crise_pix", "pos_crise_pix")}
ev = np.zeros(T)
for b in bf: ev[b] += .18; ev[b - 1] += .06; F["black_friday"][b] = 1; F["pre_black_friday"][b - 1] = 1
for a in (2024, 2025, 2026):     # 1ª parcela na última semana de novembro, 2ª até 20/12
    for n, e in enumerate((.03, .06, .06, .06)):
        i = s(a, 11, 28) + n
        if i < T: ev[i] += e; F["decimo_terceiro"][i] = 1
for a in (2024, 2025):
    ev[s(a, 12, 25)] -= .18; ev[s(a, 12, 25) + 1] -= .10; F["natal"][s(a, 12, 25)] = 1; F["ano_novo"][s(a, 12, 25) + 1] = 1
for i in (s(2024, 2, 13), s(2025, 3, 4), s(2026, 2, 17)): ev[i] -= .12; F["carnaval"][i] = 1
for i in (s(2024, 7, 15), s(2025, 9, 8)): F["acao_concorrente"][i:i + 6] = 1
F["crise_pix"][crise] = 1; F["pos_crise_pix"][crise + 1:crise + 3] = 1
pix = np.zeros(T); pix[crise:crise + 3] = (-.30, -.12, -.05)
mult = (1 + .08 * ix / 52) * (1 + .05 * np.cos(2 * np.pi * (ix - 3) / 52.18)) * (1 + ev) * (1 - .07 * F["acao_concorrente"]) * (1 + pix) * (1 + .015 * (SELIC - SELIC.mean()))
base = BASE_SEMANAL * (mult / mult.mean())[:, None] * PRES
esperado = base + midia
contas = np.maximum(np.round(esperado + rng.normal(0, 1, (T, G)) * (1.5 * np.sqrt(esperado) + .025 * esperado)), 0).astype(int)

# ------------------------------------------------ 5. último clique (soma exatamente o total de contas)
uc = np.zeros((T, G, len(CANAIS_UC)))
for origem, destinos in ULTIMO_CLIQUE.items():
    assert abs(sum(destinos.values()) - 1) < 1e-9
    for destino, p in destinos.items():
        uc[:, :, CANAIS_UC.index(destino)] += p * (base if origem == "Base" else contrib[origem])
for c in C:                      # sem mídia na semana não há clique: o crédito vai para o orgânico
    if c in CANAIS_UC:
        z = inv[c] == 0; k = CANAIS_UC.index(c); uc[:, :, -1][z] += uc[:, :, k][z]; uc[:, :, k][z] = 0
UC = np.array([[rng.multinomial(contas[i, g], uc[i, g] / uc[i, g].sum()) for g in range(G)] for i in range(T)])

# ------------------------------------------------ 6. problemas injetados na camada bruta
dolar = serie_bcb("bcb_sgs1_dolar_venda.json")
def cotacao(d):
    while d not in dolar: d -= dt.timedelta(days=1)
    return dolar[d]
inj = []
bruto = [x[:] + ["BRL", (x[0] + dt.timedelta(days=1)).isoformat()] for x in dia]
DIA_FALTA = dt.date(2025, 7, 17)
fora = [x for x in bruto if x[0] == DIA_FALTA and x[2] == "Google Search"]
bruto = [x for x in bruto if not (x[0] == DIA_FALTA and x[2] == "Google Search")]
inj += [["dia_faltante", x[0], x[1], x[2], x[3], x[4]] for x in fora]
USD0, USD1 = dt.date(2026, 2, 2), dt.date(2026, 2, 8)
for x in bruto:                  # exportado em dólar, mas rotulado como BRL
    if x[2] == "YouTube" and USD0 <= x[0] <= USD1:
        inj.append(["custo_em_dolar", x[0], x[1], x[2], x[3], x[4]]); x[4] = round(x[4] / cotacao(x[0]), 2)
ERRADOS = {
    "NP_SE_META_AQUISICAO_202405_ALWAYSON": "np_se_meta_aquisicao_202405_alwayson",
    "NP_S_META_AQUISICAO_202410_ALWAYSON": "NP_S_FB_AQUISICAO_202410_ALWAYSON",
    "NP_NE_TIKTOK_AQUISICAO_202509_ALWAYSON": "NP-NE-TIKTOK-AQUISICAO-202509-ALWAYSON",
    "NP_SE_SEARCH_AQUISICAO_202503_GENERICAS": "NP_SE_GOOGLE_AQUISICAO_202503_GENERICA",
    "NP_CO_YOUTUBE_ALCANCE_202411_BLACKFRIDAY": "NP_CO_YT_ALCANCE_202411_BLACK FRIDAY",
    "NP_N_CRM_REATIVACAO_202601_CADASTROINCOMPLETO": "N_CRM_REATIVACAO_202601_CADASTROINCOMPLETO",
    "NP_SE_INFLU_AQUISICAO_202606_ALWAYSON": "NP_SE_INFLUENCIADORES_AQUISICAO_2026-06_ALWAYSON",
}
for certo in ERRADOS: assert certo in NOME_CAMP, certo
for x in bruto:
    if x[3] in ERRADOS: inj.append(["nome_fora_da_taxonomia", x[0], x[1], x[2], x[3], x[4]]); x[3] = ERRADOS[x[3]]
dia_dup = [i for i, x in enumerate(bruto) if x[2] == "Meta" and x[0] == dt.date(2025, 3, 12)]
resto = [i for i in range(len(bruto)) if i not in set(dia_dup)]
for i in dia_dup + sorted(rng.choice(resto, 60, replace=False).tolist()):
    x = bruto[i][:]; x[-1] = (x[0] + dt.timedelta(days=3)).isoformat(); bruto.append(x)
    inj.append(["linha_duplicada", x[0], x[1], x[2], x[3], x[4]])
bruto.sort(key=lambda x: (x[-1], x[0], C.index(x[2]), REGIOES.index(x[1]), x[3]))

# ------------------------------------------------ 7. gravação
for p in (BRUTO, GAB): p.mkdir(parents=True, exist_ok=True)
grava(BRUTO / "midia_diaria.csv", ["data", "regiao", "canal", "campanha", "investimento", "impressoes", "cliques", "moeda", "data_carga"], bruto)
grava(BRUTO / "contas_semanais.csv", ["semana", "regiao", "novas_contas"], [[SEMANA[i], r, contas[i, g]] for i in range(T) for g, r in enumerate(REGIOES)])
grava(BRUTO / "ultimo_clique_semanal.csv", ["semana", "regiao", "canal_ultimo_clique", "contas"], [[SEMANA[i], r, k, UC[i, g, j]] for i in range(T) for g, r in enumerate(REGIOES) for j, k in enumerate(CANAIS_UC)])
grava(BRUTO / "controles_semanais.csv", ["semana", "conjunto", "selic_media"] + list(F), [[SEMANA[i], "teste" if i >= T - SEMANAS_TESTE else "treino", round(float(SELIC[i]), 4)] + [int(F[k][i]) for k in F] for i in range(T)])
grava(BRUTO / "dim_canal.csv", ["canal", "codigo_taxonomia", "objetivo", "tipo", "aparece_no_ultimo_clique"], [[c, CADASTRO[c][0], CADASTRO[c][1], CADASTRO[c][2], "Sim" if c in CANAIS_UC else "Não"] for c in C])
grava(BRUTO / "dim_regiao.csv", ["regiao", "sigla", "populacao_censo_2022", "presenca_novapay", "mercado_potencial"], [[r, SIGLA[r], int(POP[g]), round(float(PRES[g]), 6), int(MERCADO[g])] for g, r in enumerate(REGIOES)])
grava(BRUTO / "dim_campanha.csv", ["campanha", "canal", "regiao", "objetivo", "ano_mes", "tema"], [[n, *v] for n, v in sorted(NOME_CAMP.items())])
grava(BRUTO / "pausas_planejadas.csv", ["canal", "regiao", "inicio", "fim", "motivo"], pausas)
grava(GAB / "midia_diaria_correta.csv", ["data", "regiao", "canal", "campanha", "investimento", "impressoes", "cliques"], dia)
grava(GAB / "problemas_injetados.csv", ["problema", "data", "regiao", "canal", "campanha_correta", "investimento_correto"], inj)
pv = []
for c in C:
    a, L, ec, k, _ = VERDADE[c]; n = contrib[c].sum(); marg = .01 * inv[c].sum() / (resposta(c, inv[c] * 1.01, BETA[c]).sum() - n)
    pv.append([c, a, L, ec, k, f"{BETA[c]:.8g}", f"{MEDIANA[c]:.8g}", round(inv[c].sum(), 2), round(n, 1), round(inv[c].sum() / n, 2), round(marg, 2)])
grava(GAB / "parametros_verdadeiros.csv", ["canal", "decaimento", "defasagem_max_semanas", "ec", "inclinacao", "beta", "mediana_investimento_por_mercado", "investimento_total", "contas_incrementais", "custo_por_conta_incremental", "custo_da_proxima_conta"], pv)
grava(GAB / "contribuicao_verdadeira_semanal.csv", ["semana", "regiao", "origem", "contas_esperadas"], [[SEMANA[i], r, o, round(float(m[i, g]), 3)] for i in range(T) for g, r in enumerate(REGIOES) for o, m in [("Base", base), *contrib.items()]])
print(f"{len(bruto):,} linhas brutas | {len(inj)} problemas injetados | {contas.sum()*52/T/1e6:.2f} mi contas/ano | mídia {midia.sum()/contas.sum():.1%} | R$ {sum(v.sum() for v in inv.values())*52/T/1e6:.1f} mi/ano")
for x in pv: print(f"  {x[0]:16s} CPIK {x[9]:6.0f}  próxima conta {x[10]:6.0f}")
