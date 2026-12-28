"""Entrada, versões candidatas e métricas do MMM. Não lê nada de dados/gabarito."""
import os, warnings
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3"); warnings.filterwarnings("ignore")
from pathlib import Path
import setuptools   # fornece 'distutils', que uma dependência do Meridian ainda usa e o Python 3.12 removeu
import numpy as np, pandas as pd
from meridian import backend
from meridian.data import data_frame_input_data_builder as construtor
from meridian.model import model, prior_distribution, spec
from meridian.analysis import analyzer
tfd, num = backend.tfd, backend.np_float_dtype

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "dados/modelo"
VALOR_CONTA = 85.0                       # R$ em 12 meses, ver docs/premissas.md
CANAIS = {"inv_tv": "TV", "inv_youtube": "YouTube", "inv_meta": "Meta", "inv_tiktok": "TikTok",
          "inv_search": "Google Search", "inv_influenciadores": "Influenciadores", "inv_crm": "CRM"}
EVENTOS = ["black_friday", "pre_black_friday", "decimo_terceiro", "natal", "ano_novo", "carnaval",
           "acao_concorrente", "crise_pix", "pos_crise_pix"]
CONTROLES = ["selic_media", "ano_sen", "ano_cos"] + EVENTOS
TESTE = 13

def entrada():
    """Devolve (InputData do Meridian, tabela). Receita por conta é a mesma em todos os canais."""
    df = pd.read_csv(SAIDA / "entrada_modelo.csv")
    d = pd.to_datetime(df.semana); fase = 2 * np.pi * d.dt.dayofyear / 365.25
    df["ano_sen"], df["ano_cos"] = np.sin(fase), np.cos(fase)     # estação do ano
    df = df.rename(columns={"semana": "time", "regiao": "geo", "novas_contas": "kpi", "mercado_potencial": "population"})
    df["revenue_per_kpi"] = VALOR_CONTA
    cols = list(CANAIS)
    b = construtor.DataFrameInputDataBuilder(kpi_type="non_revenue").with_kpi(df).with_revenue_per_kpi(df).with_population(df)
    b = b.with_controls(df, control_cols=CONTROLES)
    b = b.with_media(df, media_cols=cols, media_spend_cols=cols, media_channels=list(CANAIS.values()))
    return b.build(), df

# Quatro versões, definidas antes de ver qualquer resultado.
#   nós: quantas vezes a base pode mudar de rumo (12 = por trimestre, 24 = a cada 6 semanas)
#   saturação: "padrão" do Meridian ou "aberta", que aceita canais ainda longe de saturar
# A inclinação da curva fica em 1 (padrão do Meridian) nas quatro: deixá-la livre trava o cálculo nas semanas sem TV.
# Consequência conhecida: uma curva em S não pode ser reproduzida.
CANDIDATAS = {"A": (12, "padrão"), "B": (12, "aberta"), "C": (24, "padrão"), "D": (24, "aberta")}

def especificacao(versao, n_semanas, fora=None, ultimo_no=None, priori_roi=(0.2, 0.9)):
    nos, sat = CANDIDATAS[versao]
    pr = {"roi_m": tfd.LogNormal(*map(num, priori_roi), name="roi_m")}      # igual para todos os canais
    if sat == "aberta":
        pr["ec_m"] = tfd.LogNormal(num(0.3), num(0.9), name="ec_m")
    fim = (ultimo_no if ultimo_no is not None else n_semanas - 1)
    locais = sorted({int(round(x)) for x in np.linspace(0, fim, nos)})
    return spec.ModelSpec(prior=prior_distribution.PriorDistribution(**pr), media_prior_type="roi", knots=locais,
                          max_lag=8, unique_sigma_for_each_geo=True, holdout_id=fora)

def treinar(dados, sp, cadeias=4, adapta=800, aquece=400, guarda=500, semente=11):
    m = model.Meridian(input_data=dados, model_spec=sp)
    m.sample_posterior(n_chains=cadeias, n_adapt=adapta, n_burnin=aquece, n_keep=guarda, seed=semente)
    return m, analyzer.Analyzer(m)

def esperado(a):                          # amostras x região x semana, em contas
    e = np.array(a.expected_outcome(aggregate_geos=False, aggregate_times=False, use_kpi=True)); return e.reshape(-1, *e.shape[2:])
def rhat(a): return max(float(np.nanmax(np.array(v))) for v in a.get_rhat().values() if np.size(v))
def wmape(y, e): return float(np.abs(y - e).sum() / y.sum())
def log_pred(m, e, fora):
    """Log-densidade preditiva média nas células não vistas: premia acertar e ter a incerteza certa."""
    y = np.array(m.kpi); pop = np.array(m.population)[:, None]; esc = np.array(m.kpi_transformer._population_scaled_stdev)
    s = np.array(m.inference_data.posterior.sigma); s = s.reshape(-1, s.shape[-1])[:, :, None] * esc * pop[None]
    l = -0.5 * ((y[None] - e) / s) ** 2 - np.log(s) - 0.5 * np.log(2 * np.pi)
    mx = l.max(0); return float((mx + np.log(np.exp(l - mx).mean(0)))[fora].mean())
