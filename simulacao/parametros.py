"""Parâmetros da simulação da NovaPay Brasil (empresa fictícia, dados simulados).

Tudo o que é PREMISSA está aqui. O que é dado real vem de dados/referencia:
Selic e dólar (Banco Central, séries SGS 432 e 1) e população por região (IBGE, Censo 2022).
"""
import datetime as dt

SEMENTE = 20261210
INICIO = dt.date(2024, 1, 1)          # segunda-feira
SEMANAS = 153                         # até domingo, 06/12/2026
SEMANAS_TESTE = 13                    # reservadas para testar o modelo

REGIOES = ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"]
SIGLA = {"Sudeste": "SE", "Sul": "S", "Nordeste": "NE", "Centro-Oeste": "CO", "Norte": "N"}
# Presença da NovaPay por região: mesma distribuição de clientes do case de CX.
PRESENCA = [57.3, 19.5, 13.2, 7.5, 2.4]

CANAIS = ["TV", "YouTube", "Meta", "TikTok", "Google Search", "Influenciadores", "CRM"]
# decaimento, defasagem máx. (semanas), ec (meia-saturação), inclinação, custo por conta incremental médio (R$)
VERDADE = {
    "TV": (0.75, 8, 1.2, 1.5, 130), "YouTube": (0.50, 6, 4.0, 1.0, 70), "Meta": (0.30, 4, 0.35, 1.0, 90),
    "TikTok": (0.25, 4, 4.0, 1.0, 55), "Google Search": (0.10, 2, 0.9, 1.2, 85),
    "Influenciadores": (0.45, 6, 0.8, 1.3, 105), "CRM": (0.20, 3, 0.4, 1.0, 20),
}
BASE_SEMANAL = 38000                  # contas/semana que abririam sem mídia (média)
VALOR_CONTA_12M = 85.0                # R$, ver docs/premissas.md

# canal -> (código na taxonomia, objetivo, tipo, CPM R$, CTR, pesos seg..dom)
CADASTRO = {
    "TV": ("TV", "ALCANCE", "Offline", 14, None, (.9, .9, 1., 1., 1., 1.1, 1.3)),
    "YouTube": ("YOUTUBE", "ALCANCE", "Digital", 18, .0035, (.95, .95, .95, 1., 1.05, 1.1, 1.1)),
    "Meta": ("META", "AQUISICAO", "Digital", 16, .011, (1.05, 1.05, 1.05, 1., 1., .9, .95)),
    "TikTok": ("TIKTOK", "AQUISICAO", "Digital", 10, .008, (.95, .95, 1., 1., 1.05, 1.05, 1.)),
    "Google Search": ("SEARCH", "AQUISICAO", "Digital", 180, .06, (1.12, 1.1, 1.08, 1.05, 1., .8, .8)),
    "Influenciadores": ("INFLU", "AQUISICAO", "Digital", 35, .012, (.8, 1., 1.1, 1.2, 1.1, .9, .9)),
    "CRM": ("CRM", "REATIVACAO", "Próprio", 40, .025, (1.2, 1.2, 1.2, 1.1, 1., .6, .6)),
}

ORG = "Orgânico / Indicação / Direto"; APP = "App Store / SEO"; PARC = "Parcerias"
CANAIS_UC = ["Google Search", "Meta", "TikTok", "YouTube", "Influenciadores", "CRM", APP, PARC, ORG]
# De onde a conta realmente veio -> quem leva o crédito no último clique
ULTIMO_CLIQUE = {
    "Base": {"Google Search": .10, "Meta": .03, "TikTok": .01, "Influenciadores": .10, "CRM": .03, APP: .19, PARC: .10, ORG: .44},
    "TV": {"Google Search": .45, APP: .20, ORG: .35},
    "YouTube": {"Google Search": .30, "YouTube": .20, APP: .15, ORG: .35},
    "Meta": {"Meta": .75, "Google Search": .10, ORG: .15},
    "TikTok": {"TikTok": .55, "Google Search": .15, APP: .10, ORG: .20},
    "Google Search": {"Google Search": .95, "CRM": .05},
    "Influenciadores": {"Influenciadores": .55, "Google Search": .10, APP: .10, ORG: .25},
    "CRM": {"CRM": .90, ORG: .10},
}
