"""Checagens de qualidade e limpeza da mídia. Lê só dados/bruto e dados/referencia, nunca o gabarito.

Ordem: 1) padronizar nomes  2) remover duplicatas  3) corrigir moeda  4) completar dias faltantes  5) validar o resto.
Os nomes vêm antes das duplicatas porque a mesma linha pode ter chegado com dois nomes.
Uso: python3 qualidade/checar_e_limpar.py
"""
import csv, datetime as dt, json, re, statistics as st
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
B, OUT = RAIZ / "dados/bruto", RAIZ / "dados/tratado"
OUT.mkdir(parents=True, exist_ok=True)
D = dt.date.fromisoformat
def le(n): return list(csv.DictReader(open(B / n, encoding="utf-8")))
def grava(n, cab, linhas):
    with open(OUT / n, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(cab); w.writerows(linhas)
log = []
def registra(dim, checagem, tabela, avaliadas, afetadas, impacto, situacao, acao):
    log.append([len(log) + 1, dim, checagem, tabela, avaliadas, afetadas, round(impacto, 2), situacao, acao])

linhas = le("midia_diaria.csv")
canais = {r["canal"]: r for r in le("dim_canal.csv")}; regioes = {r["regiao"]: r for r in le("dim_regiao.csv")}
oficiais = {r["campanha"]: r for r in le("dim_campanha.csv")}; pausas = le("pausas_planejadas.csv")
for x in linhas:
    x["data"] = D(x["data"]); x["investimento"] = float(x["investimento"]); x["impressoes"] = int(x["impressoes"])
    x["cliques"] = int(x["cliques"]) if x["cliques"] else None; x["ajuste"] = []
n0, total0 = len(linhas), sum(x["investimento"] for x in linhas)

# 1. Conformidade: nome NP_<região>_<canal>_<objetivo>_<aaaamm>_<tema>
APELIDO = {"FB": "META", "FACEBOOK": "META", "YT": "YOUTUBE", "GOOGLE": "SEARCH", "INFLUENCIADORES": "INFLU"}
TEMA = {"GENERICA": "GENERICAS"}
def padroniza(nome):
    t = re.sub(r"(\d{4})-(\d{2})", r"\1\2", nome.upper().strip()).replace("-", "_").replace(" ", "").split("_")
    if t[0] != "NP": t = ["NP"] + t
    if len(t) == 6: t[2] = APELIDO.get(t[2], t[2]); t[5] = TEMA.get(t[5], t[5])
    return "_".join(t)
fora, imp, sem_solucao = 0, 0., []
for x in linhas:
    if x["campanha"] in oficiais: continue
    fora += 1; imp += x["investimento"]; novo = padroniza(x["campanha"]); of = oficiais.get(novo)
    if of and of["canal"] == x["canal"] and of["regiao"] == x["regiao"] and of["ano_mes"] == f"{x['data']:%Y%m}":
        x["campanha"] = novo; x["ajuste"].append("nome")
    else: sem_solucao.append(x)
registra("Conformidade", "Nome da campanha segue a taxonomia", "midia_diaria", n0, fora, imp, "Corrigido" if not sem_solucao else "Pendente",
         "Nome padronizado por regra e conferido no cadastro de campanhas" + (f"; {len(sem_solucao)} sem solução" if sem_solucao else ""))

# 2. Unicidade: uma linha por data + região + canal + campanha (fica a primeira carga)
linhas.sort(key=lambda x: x["data_carga"])
unicas, dup, conflito = {}, [], 0
for x in linhas:
    k = (x["data"], x["regiao"], x["canal"], x["campanha"])
    if k in unicas:
        dup.append(x); conflito += (x["investimento"], x["impressoes"]) != (unicas[k]["investimento"], unicas[k]["impressoes"])
    else: unicas[k] = x
registra("Unicidade", "Sem linhas duplicadas (data, região, canal, campanha)", "midia_diaria", n0, len(dup), sum(x["investimento"] for x in dup),
         "Corrigido" if not conflito else "Pendente", "Carga repetida removida; mantida a primeira")
linhas = list(unicas.values())

# 3. Acurácia: CPM muito abaixo do normal, na proporção exata do dólar => custo em USD rotulado como BRL
dolar = {dt.datetime.strptime(r["data"], "%d/%m/%Y").date(): float(r["valor"]) for r in json.load(open(RAIZ / "dados/referencia/bcb_sgs1_dolar_venda.json"))}
def cotacao(d):
    while d not in dolar: d -= dt.timedelta(days=1)
    return dolar[d]
acc = defaultdict(lambda: [0., 0])
for x in linhas: a = acc[x["canal"], x["data"]]; a[0] += x["investimento"]; a[1] += x["impressoes"]
cpm = {k: v[0] / v[1] * 1000 for k, v in acc.items()}
suspeitos, sem_explicacao = {}, 0
for (c, d), v in cpm.items():
    viz = [cpm[c, d + dt.timedelta(days=j)] for j in range(-28, 29) if j and (c, d + dt.timedelta(days=j)) in cpm]
    r = v / st.median(viz)
    if r < .5 or r > 2:
        if .75 < r * cotacao(d) < 1.33: suspeitos[c, d] = cotacao(d)
        else: sem_explicacao += 1
af, imp = 0, 0.
for x in linhas:
    q = suspeitos.get((x["canal"], x["data"]))
    if q: novo = round(x["investimento"] * q, 2); imp += novo - x["investimento"]; x["investimento"] = novo; x["ajuste"].append("moeda"); af += 1
registra("Acurácia", "CPM dentro do padrão do canal (pega custo em moeda errada)", "midia_diaria", len(linhas), af, imp, "Corrigido" if not sem_explicacao else "Pendente",
         "Custo estava em dólar com rótulo BRL; convertido pela cotação do dia (Banco Central)")

# 4. Completude: lacuna curta entre dias com mídia, fora das pausas planejadas => estima pela semana anterior e seguinte
def em_pausa(c, r, d): return any(p["canal"] == c and p["regiao"] == r and D(p["inicio"]) <= d <= D(p["fim"]) for p in pausas)
dias = defaultdict(set); porchave = defaultdict(list)
for x in linhas: dias[x["canal"], x["regiao"]].add(x["data"]); porchave[x["canal"], x["regiao"], x["data"]].append(x)
novas, lacunas, previstos, longas = [], 0, 0, 0
for (c, r), ds in dias.items():
    o = sorted(ds)
    for a, b in zip(o, o[1:]):
        falta = [a + dt.timedelta(days=j) for j in range(1, (b - a).days)]
        falta = [d for d in falta if not em_pausa(c, r, d)]
        if c == "TV" and len(falta) > 7: continue        # TV roda por campanhas: intervalo longo é normal
        if len(falta) > 3: longas += 1; continue
        for d in falta:
            lacunas += 1; ref = porchave[c, r, d - dt.timedelta(days=7)] + porchave[c, r, d + dt.timedelta(days=7)]
            grupo = defaultdict(list)
            for x in ref: grupo[x["campanha"].rsplit("_", 1)[1]].append(x)
            for tema, xs in grupo.items():
                m = lambda k: sum(x[k] for x in xs) / len(xs)
                nome = "_".join(xs[0]["campanha"].split("_")[:4] + [f"{d:%Y%m}", tema])
                novas.append({"data": d, "regiao": r, "canal": c, "campanha": nome, "investimento": round(m("investimento"), 2), "impressoes": round(m("impressoes")),
                              "cliques": None if xs[0]["cliques"] is None else round(m("cliques")), "moeda": "BRL", "data_carga": "", "ajuste": ["estimado"]})
    previstos += len(o)
linhas += novas
registra("Completude", "Sem dias faltando fora das pausas planejadas", "midia_diaria", previstos + lacunas, lacunas, sum(x["investimento"] for x in novas),
         "Corrigido" if not longas else "Pendente", "Valor estimado pela média do mesmo dia da semana anterior e da seguinte; linha marcada como estimada")

# 5. Validações que precisam passar sem correção
def passa(dim, nome, tabela, n, ruins, acao="Nenhuma ação necessária"):
    registra(dim, nome, tabela, n, ruins, 0, "Passou" if ruins == 0 else "Pendente", acao if ruins == 0 else "Investigar")
passa("Validade", "Região e canal existem no cadastro", "midia_diaria", len(linhas), sum(x["regiao"] not in regioes or x["canal"] not in canais for x in linhas))
passa("Validade", "Sem investimento negativo ou zerado", "midia_diaria", len(linhas), sum(x["investimento"] <= 0 for x in linhas))
passa("Validade", "Cliques nunca maiores que impressões", "midia_diaria", len(linhas), sum((x["cliques"] or 0) > x["impressoes"] for x in linhas))
contas = {(r["semana"], r["regiao"]): int(r["novas_contas"]) for r in le("contas_semanais.csv")}
uc = le("ultimo_clique_semanal.csv"); soma = defaultdict(int)
for r in uc: soma[r["semana"], r["regiao"]] += int(r["contas"])
semanas = sorted({k[0] for k in contas}); ini = D(semanas[0])
seguidas = all((D(b) - D(a)).days == 7 for a, b in zip(semanas, semanas[1:]))
passa("Completude", "Todas as semanas e regiões têm contas", "contas_semanais", len(contas), abs(len(semanas) * len(regioes) - len(contas)) + (not seguidas))
passa("Consistência", "Último clique soma o total de contas", "ultimo_clique_semanal", len(contas), sum(soma[k] != v for k, v in contas.items()))
clk = defaultdict(int); gasto = defaultdict(lambda: [0., 0, 0, 0])
for x in linhas:
    w = (ini + dt.timedelta(days=(x["data"] - ini).days // 7 * 7)).isoformat()
    clk[w, x["regiao"], x["canal"]] += x["cliques"] or 0
    a = gasto[w, x["regiao"], x["canal"]]; a[0] += x["investimento"]; a[1] += x["impressoes"]; a[2] += x["cliques"] or 0; a[3] += "estimado" in x["ajuste"]
pagos = [r for r in uc if r["canal_ultimo_clique"] in canais]
passa("Consistência", "Contas por último clique nunca maiores que os cliques", "ultimo_clique_semanal", len(pagos), sum(int(r["contas"]) > clk[r["semana"], r["regiao"], r["canal_ultimo_clique"]] for r in pagos))
ctrl = le("controles_semanais.csv")
passa("Completude", "Controles preenchidos em todas as semanas", "controles_semanais", len(ctrl), sum(v == "" for r in ctrl for v in r.values()) + ([r["semana"] for r in ctrl] != semanas))

# saída
ordem = list(canais)
linhas.sort(key=lambda x: (x["data"], ordem.index(x["canal"]), x["regiao"], x["campanha"]))
grava("fato_midia_diaria.csv", ["data", "regiao", "canal", "campanha", "investimento", "impressoes", "cliques", "ajuste"],
      [[x["data"], x["regiao"], x["canal"], x["campanha"], f"{x['investimento']:.2f}", x["impressoes"], "" if x["cliques"] is None else x["cliques"], "+".join(x["ajuste"]) or "nenhum"] for x in linhas])
grava("fato_midia_semanal.csv", ["semana", "regiao", "canal", "investimento", "impressoes", "cliques", "tem_valor_estimado"],
      [[w, r, c, f"{(a := gasto.get((w, r, c), [0., 0, 0, 0]))[0]:.2f}", a[1], "" if c == "TV" else a[2], "Sim" if a[3] else "Não"] for w in semanas for r in regioes for c in ordem])
grava("log_qualidade.csv", ["id", "dimensao", "checagem", "tabela", "itens_avaliados", "itens_afetados", "impacto_brl", "situacao", "acao"], log)
print(f"{n0:,} linhas brutas -> {len(linhas):,} tratadas | R$ {total0/1e6:.2f} mi -> R$ {sum(x['investimento'] for x in linhas)/1e6:.2f} mi")
for l in log: print(f"  {l[7]:9s} {l[1]:13s} {l[2]:62s} {l[5]:>4}/{l[4]:<6} R$ {l[6]:>12,.2f}")
