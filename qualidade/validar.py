"""Prova final da etapa de dados: único script que abre o gabarito.

1) a limpeza achou tudo o que foi injetado?  2) a base tratada bate com a verdade?
3) os números são coerentes?  4) dá para recuperar o efeito de cada canal com esta base?
Uso: python3 qualidade/validar.py
"""
import csv, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parent.parent / "dados"
le = lambda p: list(csv.DictReader(open(R / p, encoding="utf-8")))
falhas = 0
def ok(nome, cond, det=""):
    global falhas; falhas += not cond; print(f"  [{'OK' if cond else 'FALHOU'}] {nome} {det}")

certo, trat, inj = le("gabarito/midia_diaria_correta.csv"), le("tratado/fato_midia_diaria.csv"), le("gabarito/problemas_injetados.csv")
K = lambda x: (x["data"], x["regiao"], x["canal"], x["campanha"])
C0, C1 = {K(x): x for x in certo}, {K(x): x for x in trat}
print("1. Problemas injetados x encontrados")
q = Counter(x["problema"] for x in inj)
aj = defaultdict(set)
for x in trat:
    for a in x["ajuste"].split("+"): aj[a].add(K(x))
KI = lambda p: {(x["data"], x["regiao"], x["canal"], x["campanha_correta"]) for x in inj if x["problema"] == p}
ok("Nomes fora da taxonomia", aj["nome"] == KI("nome_fora_da_taxonomia"), f"{len(aj['nome'])}/{q['nome_fora_da_taxonomia']}, sem alarme falso")
ok("Custo em dólar", aj["moeda"] == KI("custo_em_dolar"), f"{len(aj['moeda'])}/{q['custo_em_dolar']}, sem alarme falso")
ok("Dia faltante", aj["estimado"] == KI("dia_faltante"), f"{len(aj['estimado'])}/{q['dia_faltante']}, sem alarme falso")
log = {x["checagem"]: x for x in le("tratado/log_qualidade.csv")}
nd = int(next(v for k, v in log.items() if "duplicadas" in k)["itens_afetados"])
ok("Duplicatas", nd == q["linha_duplicada"], f"{nd}/{q['linha_duplicada']}")
ok("Nenhuma pendência no log", all(x["situacao"] != "Pendente" for x in log.values()))

print("2. Base tratada x verdade")
ok("Mesmas linhas", C0.keys() == C1.keys(), f"{len(C1):,}")
dif = {k: float(C1[k]["investimento"]) - float(C0[k]["investimento"]) for k in C0.keys() & C1.keys()}
ok("Valores iguais fora das linhas estimadas", max(abs(v) for k, v in dif.items() if k not in aj["estimado"]) < .05)
tot = sum(float(x["investimento"]) for x in certo); est = sum(v for k, v in dif.items() if k in aj["estimado"]); vest = sum(float(C0[k]["investimento"]) for k in aj["estimado"])
ok("Dia estimado", abs(est) / tot < .001, f"erro de {est / vest:+.0%} no dia, {est / tot:+.4%} do investimento total")

REG = [x["regiao"] for x in le("bruto/dim_regiao.csv")]; MERC = np.array([float(x["mercado_potencial"]) for x in le("bruto/dim_regiao.csv")])
par = {x["canal"]: x for x in le("gabarito/parametros_verdadeiros.csv")}; CAN = list(par)
ct = le("bruto/contas_semanais.csv"); SEM = sorted({x["semana"] for x in ct}); T, G = len(SEM), len(REG)
ti, gi = {x: i for i, x in enumerate(SEM)}, {x: i for i, x in enumerate(REG)}
Y = np.zeros((T, G)); X = {c: np.zeros((T, G)) for c in CAN}; V = defaultdict(lambda: np.zeros((T, G)))
for x in ct: Y[ti[x["semana"]], gi[x["regiao"]]] = int(x["novas_contas"])
for x in le("tratado/fato_midia_semanal.csv"): X[x["canal"]][ti[x["semana"]], gi[x["regiao"]]] = float(x["investimento"])
for x in le("gabarito/contribuicao_verdadeira_semanal.csv"): V[x["origem"]][ti[x["semana"]], gi[x["regiao"]]] = float(x["contas_esperadas"])
print("3. Coerência")
ok("Verdade + ruído = contas", abs(sum(v.sum() for v in V.values()) / Y.sum() - 1) < .005)
ano = 52 / T; mid = sum(V[c].sum() for c in CAN)
ok("Escala", 3e6 < Y.sum() * ano < 3.5e6, f"{Y.sum()*ano/1e6:.2f} mi contas/ano, {mid/Y.sum():.0%} da mídia, R$ {sum(v.sum() for v in X.values())*ano/1e6:.0f} mi/ano")
N = np.array([X[c].sum(1) for c in CAN]); cc = np.abs(np.corrcoef(N) - np.eye(len(CAN))); i, j = np.unravel_index(cc.argmax(), cc.shape)
ok("Canais não andam juntos", cc.max() < .7, f"maior correlação {cc.max():.2f} ({CAN[i]} e {CAN[j]})")
uc = defaultdict(int)
for x in le("bruto/ultimo_clique_semanal.csv"): uc[x["canal_ultimo_clique"]] += int(x["contas"])
print("     custo por conta: " + " | ".join(f"{c}: último clique {X[c].sum()/uc[c]:.0f} x real {float(par[c]['custo_por_conta_incremental']):.0f}" for c in CAN if uc[c]))
y = Y.sum(1); ctl = {x["semana"]: x for x in le("bruto/controles_semanais.csv")}
for ev in ("black_friday", "carnaval", "natal", "crise_pix"):
    e = [y[t] / y[[k for k in range(t - 5, t - 1) if k >= 0]].mean() - 1 for t, w in enumerate(SEM) if ctl[w][ev] == "1"]
    print(f"     {ev}: " + ", ".join(f"{v:+.0%}" for v in e))

print("4. Recuperação do efeito (regressão com região e semana; 1,00 = efeito verdadeiro)")
def resp(c):
    p = par[c]; a, L, ec, k = float(p["decaimento"]), int(p["defasagem_max_semanas"]), float(p["ec"]), float(p["inclinacao"])
    w = a ** np.arange(L + 1); w /= w.sum(); z0 = X[c] / MERC / float(p["mediana_investimento_por_mercado"]); z = np.zeros_like(z0)
    for l in range(L + 1): z[l:] += w[l] * z0[:T - l]
    return float(p["beta"]) * z ** k / (z ** k + ec ** k)
esp = sum(V.values()); peso = (MERC / (1.5 * np.sqrt(esp) + .025 * esp)).ravel()
cols = [resp(c).ravel() for c in CAN]
for g in range(1, G): d = np.zeros((T, G)); d[:, g] = 1; cols.append(d.ravel())
for t in range(T): d = np.zeros((T, G)); d[t] = 1; cols.append(d.ravel())
A = np.column_stack(cols); esc = np.abs(A).max(0); Aw = A / esc * peso[:, None]
for nome, alvo in (("sem ruído", esp), ("com ruído", Y)):
    b = np.linalg.lstsq(Aw, (alvo / MERC).ravel() * peso, rcond=None)[0] / esc
    ep = np.sqrt(np.diag(np.linalg.pinv(Aw.T @ Aw))) / esc
    print(f"     {nome}: " + " | ".join(f"{c} {v:.2f}±{s:.2f}" for c, v, s in zip(CAN, b, ep)))
    if nome == "sem ruído": ok("Estrutura sem viés", np.abs(b[:7] - 1).max() < .03)
    else: ok("Efeitos dentro da margem (±2,5 erros)", (np.abs(b[:7] - 1) < 2.5 * ep[:7]).all())
print("RESULTADO:", "tudo certo" if not falhas else f"{falhas} falha(s)"); sys.exit(bool(falhas))
