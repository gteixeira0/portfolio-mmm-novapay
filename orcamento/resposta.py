"""Regras do orçamento de 2027, resposta de cada canal à verba e otimizador. Não lê o gabarito.

REGRAS, escritas antes de qualquer resultado:
  - Ponto de partida: os últimos 12 meses (52 semanas até 06/12/2026), arredondados para R$ 100 mil por canal.
  - Verba total igual à de hoje. O calendário e a divisão por região de cada canal se repetem; só o volume muda.
  - Cada canal pode mudar até 30% (o padrão do Meridian). Também mostramos 15% e 50%. O limite é o mesmo para todos:
    não usamos o que a etapa 3 revelou no gabarito sobre quais canais o modelo erra mais.
  - Objetivo: maior número esperado de contas, pela média das 4.000 amostras do modelo.
  - Comparação: a mesma verba e o mesmo limite de 30%, mas seguindo o relatório de último clique.
"""
from pathlib import Path
import numpy as np, pandas as pd
RAIZ = Path(__file__).resolve().parent.parent
MOD, SAI = RAIZ / "dados/modelo", RAIZ / "dados/orcamento"
COLS = {"inv_tv": "TV", "inv_youtube": "YouTube", "inv_meta": "Meta", "inv_tiktok": "TikTok", "inv_search": "Google Search", "inv_influenciadores": "Influenciadores", "inv_crm": "CRM"}
CANAIS = list(COLS.values()); ANO = 52; UNID = 100_000.
LIMITE = .30; LIMITES = {"Conservador": .15, "Recomendado": .30, "Arrojado": .50}
FATORES = np.round(np.arange(0, 1.8001, .02), 2)

df = pd.read_csv(MOD / "entrada_modelo.csv"); REG = sorted(df.regiao.unique()); SEM = sorted(df.semana.unique())
X = np.stack([df.pivot(index="regiao", columns="semana", values=c).loc[REG, SEM].to_numpy() for c in COLS], -1)     # região x semana x canal
POP = df.groupby("regiao").mercado_potencial.first().loc[REG].to_numpy()
GASTO = X[:, -ANO:].sum((0, 1)); ATUAL = np.round(GASTO / UNID).astype(int)                                          # em unidades de R$ 100 mil
CONTAS_12M = int(df[df.semana >= SEM[-ANO]].novas_contas.sum())

def adstock(x, a, L, circular):
    """x: região x semana; a: (n,). Circular = o ano se repete, então o efeito que sobra de dezembro entra em janeiro."""
    w = a[:, None] ** np.arange(L + 1); w /= w.sum(1, keepdims=True); z = np.zeros((len(a), *x.shape))
    for i in range(L + 1):
        d = np.roll(x, i, 1) if circular else np.pad(x, ((0, 0), (i, 0)))[:, :x.shape[1]]
        z += w[:, i, None, None] * d
    return z

def contas_modelo(am, fatores=FATORES, hist=False):
    """Contas por ano de cada canal: amostras x canal x fator. hist=True usa as 153 semanas, para conferir com o Meridian."""
    x = X if hist else X[:, -ANO:]; n = am["alpha_m"].reshape(-1, 7).shape[0]; out = np.zeros((n, 7, len(fatores)), np.float64)
    al, ec, sl = (am[k].reshape(-1, 7) for k in ("alpha_m", "ec_m", "slope_m")); be = am["beta_gm"].reshape(n, len(REG), 7); ordem = [list(am["regioes"]).index(r) for r in REG]
    for k in range(7):
        z = adstock(x[..., k] / POP[:, None] / am["escala_midia"][k], al[:, k], 8, not hist)
        esc = be[:, ordem, k] * POP * am["desvio_kpi"]; e, s = ec[:, k, None, None], sl[:, k, None, None]
        for j, f in enumerate(fatores):
            if f: zz = (z * f) ** s; out[:, k, j] = ((zz / (zz + e ** s)).sum(2) * esc).sum(1)
    return out

def em_unidades(curvas, u):
    """Contas com u unidades de R$ 100 mil no canal, interpolando a curva. curvas: ... x canal x fator; u: canal."""
    out = []
    for k in range(7):
        f = np.clip(u[k] * UNID / GASTO[k], 0, FATORES[-1]); j = min(int(f / .02), len(FATORES) - 2); p = (f - FATORES[j]) / .02
        out.append(curvas[..., k, j] * (1 - p) + curvas[..., k, j + 1] * p)
    return np.stack(out, -1)

def faixa(lim): return np.ceil(ATUAL * (1 - lim) - 1e-9).astype(int), np.floor(ATUAL * (1 + lim) + 1e-9).astype(int)

def otimizar(curva, lim=LIMITE, total=None):
    """Busca exata (programação dinâmica) da melhor divisão em blocos de R$ 100 mil. Vale também para curvas em S."""
    total = int(ATUAL.sum()) if total is None else int(total); lo, hi = faixa(lim); melhor = np.full(total + 1, -np.inf); melhor[0] = 0; esc = []
    for k in range(7):
        novo = np.full(total + 1, -np.inf); e = np.zeros(total + 1, int)
        for u in range(lo[k], hi[k] + 1):
            v = np.zeros(7); v[k] = u; ganho = em_unidades(curva, v)[k]; c = np.full(total + 1, -np.inf); c[u:] = melhor[:total + 1 - u] + ganho
            m = c > novo; novo[m] = c[m]; e[m] = u
        melhor = novo; esc.append(e)
    u = np.zeros(7, int); r = total
    for k in range(6, -1, -1): u[k] = esc[k][r]; r -= u[k]
    assert r == 0 and np.isfinite(melhor[total]); return u

def pelo_ultimo_clique(lim=LIMITE):
    """Quem decide só pelo último clique sobe os canais de menor custo no relatório e corta os de maior; a TV não aparece, então é cortada primeiro."""
    c = pd.read_csv(MOD / "ultimo_clique_vs_modelo.csv").set_index("canal").ultimo_clique.loc[CANAIS].fillna(np.inf).to_numpy()
    u, hi = faixa(lim); u = u.copy(); sobra = int(ATUAL.sum() - u.sum())
    for k in np.argsort(c): a = min(sobra, hi[k] - u[k]); u[k] += a; sobra -= a
    return u
