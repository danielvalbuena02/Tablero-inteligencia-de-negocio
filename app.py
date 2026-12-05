"""NOVA RETAIL · Tablero de inteligencia de negocio (Streamlit).

Lee el modelo en Parquet que genera NOVA_RETAIL_modelo_de_datos.ipynb (carpeta modelo_nova/).
Ejecutar:  streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import html
import json

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="NOVA RETAIL · Tablero", page_icon="🛒", layout="wide")


# ───────────────────────────── Estilo ─────────────────────────────
LIMA, CELESTE, NARANJA, VIOLETA, ROSA, GRIS = "#c5f542", "#4da3ff", "#ff8a3d", "#a78bfa", "#f472b6", "#8b949c"
CARD, BORDE, TXT, TXT_SUAVE = "#1b1e21", "#2a2e32", "#f2f4f5", "#8b949c"
SECUENCIA = [LIMA, CELESTE, NARANJA, VIOLETA, ROSA]            # validada en modo oscuro (CVD, contraste); la lima es el acento de marca
VERDES = ["#d9ff6a", "#a8e83a", "#6fc22e", "#3f9326", "#24601a"]  # rampa por luminosidad para la dona
COLOR_CANAL = {"Tienda física": LIMA, "Online": CELESTE}
COLOR_ROT = {"Alta": LIMA, "Media": CELESTE, "Baja": NARANJA}
COLOR_ESTADO = {"Entregado": LIMA, "Devuelto": NARANJA, "Cancelado": GRIS}
ESCALA_CALOR = [[0, "#13200d"], [0.5, "#4f8f22"], [1, "#d9ff6a"]]
DEGRADADOS = {                                              # barras de un solo color → degradado por valor (misma tonalidad)
    LIMA: [[0, "#3d7a1c"], [0.55, "#8fd43a"], [1, "#d9ff6a"]],
    CELESTE: [[0, "#1d4f8f"], [1, "#7cc0ff"]],
    NARANJA: [[0, "#9a4416"], [1, "#ffa266"]],
}
px.defaults.template = "plotly_dark"
px.defaults.color_discrete_sequence = SECUENCIA
MULTI_ANIO = False
ABR_MES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
DATA_DIR = Path(__file__).parent / "modelo_nova"
LOGO = Path(__file__).parent / "assets" / "logo.svg"

st.markdown(
    """<style>
    :root {--card:#16191c; --borde:#262b2f; --lima:#c5f542; --suave:#8b949c;}
    [data-testid="stApp"] {
      background:
        radial-gradient(900px 520px at 100% -5%, rgba(140,230,60,.22), transparent 60%),
        radial-gradient(700px 500px at -5% 105%, rgba(40,180,90,.16), transparent 60%),
        radial-gradient(600px 400px at 55% 45%, rgba(197,245,66,.04), transparent 70%),
        #0d0f11;
    }
    [data-testid="stHeader"] {background: transparent;}
    .block-container {padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1500px;}
    h1 {font-size: 1.85rem !important; font-weight: 700 !important; letter-spacing: -.02em; padding-bottom: .2rem;
        background: linear-gradient(90deg, #ffffff 0%, #e6ffb0 45%, #c5f542 100%); -webkit-background-clip: text; background-clip: text; color: transparent !important;}
    h2, h3 {font-weight: 600 !important; letter-spacing: -.01em;}
    h2::before, h3::before {content: ""; display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--lima);
        box-shadow: 0 0 12px 2px rgba(197,245,66,.7); margin: 0 .6rem .2rem 0; vertical-align: middle;}
    [data-testid="stCaptionContainer"] {color: var(--suave);}
    /* barra lateral */
    [data-testid="stSidebar"] {background: linear-gradient(180deg, #0b0c0d 0%, #0d110c 70%, #12200c 100%) !important; border-right: 1px solid #1c2320;}
    [data-testid="stSidebarNavLink"] {border-radius: 12px; color: #aeb6bc; padding: .5rem .75rem; margin-bottom: 2px; transition: all .15s;}
    [data-testid="stSidebarNavLink"]:hover {background: #16191b;}
    [data-testid="stSidebarNavLink"][aria-current="page"] {background: linear-gradient(90deg, #d9ff6a, #a8e83a); color: #0b0c0d; font-weight: 600;
        box-shadow: 0 0 22px rgba(197,245,66,.35);}
    [data-testid="stSidebarNavLink"][aria-current="page"] span, [data-testid="stSidebarNavLink"][aria-current="page"] p {color: #0b0c0d !important;}
    .side-label {font-size: .7rem; letter-spacing: .12em; color: #6c757d; font-weight: 600; margin: .4rem 0 .2rem;}
    [data-testid="stMultiSelect"] [data-tag] {background: #1d2226 !important; border: 1px solid #2f363c; border-radius: 8px;}
    [data-testid="stMultiSelect"] [data-tag], [data-testid="stMultiSelect"] [data-tag] span {color: #f2f4f5 !important;}
    /* tarjetas con borde en degradado */
    .kpi, .panel, [data-testid="stPlotlyChart"] {
      border: 1px solid transparent; border-radius: 20px;
      background:
        linear-gradient(160deg, #1b1f22 0%, #141719 60%, #121514 100%) padding-box,
        linear-gradient(140deg, rgba(197,245,66,.45), rgba(60,70,75,.35) 35%, rgba(40,45,50,.25) 65%, rgba(197,245,66,.18)) border-box;
      box-shadow: 0 10px 30px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.03);
      transition: box-shadow .2s, transform .2s;
    }
    .kpi:hover, .panel:hover, [data-testid="stPlotlyChart"]:hover {box-shadow: 0 10px 34px rgba(0,0,0,.4), 0 0 26px rgba(197,245,66,.10);}
    [data-testid="stPlotlyChart"] {padding: 6px 6px 2px;}
    [data-testid="stDataFrame"] {border-radius: 16px; overflow: hidden; border: 1px solid var(--borde);}
    [data-testid="stAlert"] {border-radius: 14px;}
    .kpis {display: grid; gap: .75rem; grid-template-columns: repeat(var(--n), minmax(0, 1fr)); margin-bottom: .75rem;}
    @media (max-width: 1250px) {.kpis.n7 {grid-template-columns: repeat(4, minmax(0, 1fr));} .kpis.n7 .kpi:nth-child(n+5) {grid-column: span 1;}}
    @media (max-width: 900px) {.kpis {grid-template-columns: repeat(2, minmax(0, 1fr)) !important;}}
    .kpi {padding: 14px 16px; height: 138px; box-sizing: border-box; display: flex; flex-direction: column; position: relative; overflow: hidden;}
    .kpi::after {content: ""; position: absolute; right: -40px; top: -40px; width: 120px; height: 120px; border-radius: 50%;
        background: radial-gradient(circle, rgba(197,245,66,.16), transparent 70%);}
    .kpi-t {color: #b7bfc5; font-size: .8rem; line-height: 1.25; height: 2.5em; display: flex; align-items: flex-start; gap: .5rem; overflow: hidden;}
    .kpi-t > span:last-child {display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;}
    .kpi-ic {flex: 0 0 22px; width: 22px; height: 22px; min-width: 22px; border-radius: 7px; display: inline-flex; line-height: 1; align-items: center; justify-content: center; font-size: .8rem; font-weight: 700;
        background: linear-gradient(135deg, #d9ff6a, #7cc63a); color: #0b0c0d; box-shadow: 0 0 14px rgba(197,245,66,.35);}
    .kpi-v {font-size: clamp(1.2rem, 1.7vw, 1.65rem); font-weight: 700; color: #fff; letter-spacing: -.02em; line-height: 1.15;
            margin-top: .35rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
    .kpi-d {margin-top: auto; font-size: .74rem; color: var(--suave); white-space: nowrap;}
    .kpi-d b {font-weight: 600;}
    .kpi-d.up b {color: var(--lima);} .kpi-d.down b {color: #ff6b6b;}
    .panel {padding: 16px 16px 8px; box-sizing: border-box; overflow: hidden;}
    [data-testid="stVerticalBlock"] {gap: .75rem;}
    [data-testid="stHorizontalBlock"] {gap: .75rem;}
    [data-testid="stMarkdownContainer"] > div.panel, [data-testid="stMarkdownContainer"] > div.kpi {margin: 0;}
    .panel-t {font-size: 1.05rem; font-weight: 600; color: #fff;}
    .panel-s {font-size: .78rem; color: var(--suave); margin: .15rem 0 .9rem;}
    .panel.hero {background:
        radial-gradient(120% 90% at 85% 0%, rgba(197,245,66,.55), transparent 55%),
        radial-gradient(90% 80% at 0% 100%, rgba(40,160,70,.45), transparent 60%),
        linear-gradient(165deg, #1e3a12 0%, #10230d 55%, #0c140b 100%) padding-box,
        linear-gradient(140deg, rgba(220,255,120,.8), rgba(90,170,50,.3)) border-box;}
    .panel.hero .panel-s {color: #c9d6bf;}
    .panel.hero .sig {border-top: 1px solid rgba(255,255,255,.10);}
    .panel.hero .sig-i {background: rgba(11,12,13,.55); box-shadow: 0 0 0 1px rgba(197,245,66,.35);}
    .hero-badge {display: inline-flex; align-items: center; gap: .4rem; background: rgba(11,12,13,.5); border: 1px solid rgba(197,245,66,.35);
        border-radius: 999px; padding: .2rem .7rem; font-size: .74rem; color: #e8ffc0; margin-bottom: .7rem;}
    .sig {display: flex; gap: .7rem; padding: .55rem 0; border-top: 1px solid var(--borde);}
    .sig-i {flex: 0 0 30px; width: 30px; height: 30px; border-radius: 50%; background: rgba(197,245,66,.12); color: var(--lima); display: flex; align-items: center; justify-content: center; font-weight: 700;}
    .sig-a {font-size: .72rem; letter-spacing: .06em; text-transform: uppercase; color: var(--lima); font-weight: 600;}
    .sig-d {font-size: .86rem; color: #dfe4e7; line-height: 1.35;}
    .chip {display: inline-block; background: #1d2226; border: 1px solid #2f363c; color: #dfe4e7; border-radius: 999px; padding: .2rem .65rem; font-size: .76rem; margin: 0 .35rem .5rem 0;}
    .kpi.sm {height: 138px; padding: 12px 12px;}
    .kpi-m {margin-top: auto; font-size: .72rem; color: var(--suave); line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;}
    .kpi-m .ok, .kpi-m .ko {display: block; margin-top: .15rem;}
    .kpi-m b {color: #dfe4e7; font-weight: 600;}
    .ok {color: var(--lima); font-weight: 600;} .ko {color: #ff7a7a; font-weight: 600;}
    .frentes {display: grid; grid-template-columns: repeat(4, 1fr); gap: .75rem; margin: 0 0 .75rem;}
    .frente {border-radius: 16px; padding: 12px 14px; height: 100%; box-sizing: border-box; background: linear-gradient(160deg, #18321a, #0f1d0e); border: 1px solid rgba(197,245,66,.22);}
    .frente-t {font-weight: 700; color: #fff; font-size: .92rem;}
    .frente-v {font-size: 1.35rem; font-weight: 700; color: var(--lima); margin: .15rem 0;}
    .frente-d {font-size: .76rem; color: #b9c7b4; line-height: 1.3;}
    .pregunta {font-size: .95rem; color: #dfe4e7; margin: -.3rem 0 .8rem;}
    .pregunta b {color: var(--lima);}
    .lb-row {display: grid; grid-template-columns: 34px 1.6fr 2.2fr .8fr 1fr .8fr .8fr .8fr; align-items: center; gap: .6rem;
             padding: .55rem .4rem; border-top: 1px solid var(--borde); font-size: .84rem; color: #dfe4e7;}
    .lb-row.head {border-top: none; color: var(--suave); font-size: .72rem; text-transform: uppercase; letter-spacing: .05em;}
    .lb-rank {width: 28px; height: 28px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: 700;
              background: #23282c; color: #dfe4e7;}
    .lb-rank.r1 {background: linear-gradient(135deg, #e9ff8f, #a8e83a); color: #0b0c0d; box-shadow: 0 0 14px rgba(197,245,66,.5);}
    .lb-rank.r2 {background: linear-gradient(135deg, #e6ecef, #9aa6ad); color: #0b0c0d;}
    .lb-rank.r3 {background: linear-gradient(135deg, #f3c99b, #b07a45); color: #0b0c0d;}
    .bar {height: 10px; border-radius: 999px; background: #23282c; position: relative; overflow: visible;}
    .bar > i {display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, #3d7a1c, #c5f542);}
    .bar > i.lejos {background: linear-gradient(90deg, #6b3a1c, #ff8a3d);}
    .bar > u {position: absolute; top: -4px; width: 2px; height: 18px; background: #fff; opacity: .8;}
    .badge {display: inline-block; border-radius: 999px; padding: .1rem .5rem; font-size: .7rem; font-weight: 700;}
    .badge.si {background: var(--lima); color: #0b0c0d;} .badge.no {background: #2a2e32; color: #aeb6bc;}
    .mv-up {color: var(--lima);} .mv-dn {color: #ff7a7a;} .mv-eq {color: var(--suave);}
    .podio {display: grid; grid-template-columns: repeat(3, 1fr); gap: .75rem; margin: 0 0 .75rem;}
    .pod {border-radius: 20px; padding: 16px; text-align: left; position: relative; overflow: hidden;
          background: linear-gradient(160deg, #1b1f22, #121514) padding-box, linear-gradient(140deg, rgba(197,245,66,.5), rgba(40,45,50,.3)) border-box; border: 1px solid transparent;}
    .pod.p1 {background: radial-gradient(120% 90% at 85% 0%, rgba(197,245,66,.5), transparent 55%), linear-gradient(165deg, #1e3a12, #0c140b) padding-box,
             linear-gradient(140deg, rgba(220,255,120,.9), rgba(90,170,50,.3)) border-box;}
    .pod-n {font-size: .78rem; color: var(--suave);} .pod-t {font-size: 1.1rem; font-weight: 700; color: #fff; margin: .2rem 0;}
    .pod-v {font-size: 2rem; font-weight: 800; color: var(--lima); letter-spacing: -.02em;}
    .pod-d {font-size: .78rem; color: #c9d6bf;}
    .mini-lb {font-size: .8rem;} .mini-lb .r {display: grid; grid-template-columns: 18px 1fr 40px; gap: .5rem; align-items: center; padding: .3rem 0; border-top: 1px solid var(--borde);}
    .mini-lb .r span.k {color: var(--suave); font-weight: 700;}
    </style>""",
    unsafe_allow_html=True,
)


if LOGO.exists():
    st.logo(str(LOGO), size="large")


def n(x, dec=0):
    """Número con formato colombiano: 1.234.567,8"""
    if x is None or pd.isna(x):
        return "—"
    return f"{x:,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def millones(x, dec=0):
    return "—" if pd.isna(x) else f"${n(x / 1e6, dec)} M"


def pct(x, dec=1):
    return "—" if pd.isna(x) else f"{n(x, dec)}%"


def mes_corto(m):
    nombre = ABR_MES[int(m[5:7]) - 1]
    return f"{nombre} {m[2:4]}" if MULTI_ANIO else nombre


def estilo(fig, alto=360, titulo=None, leyenda_abajo=False):
    fig.update_layout(
        template="plotly_dark", height=alto, colorway=SECUENCIA, separators=",.",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font=dict(size=12, color="#b7bfc5"),
        margin=dict(l=10, r=10, t=(48 if alto < 300 else 70) if titulo else 24, b=8),
        title=dict(text=titulo, x=0.02, xanchor="left", y=0.97, yanchor="top", font=dict(size=13 if alto < 300 else 15, color=TXT)) if titulo else None,
        bargap=0.28,
        hoverlabel=dict(bgcolor="#2a2e32", bordercolor="#3a3f44", font=dict(color="#ffffff", size=12)),
        legend=dict(orientation="h", yanchor="top", y=-0.2, x=0, title=None, font=dict(color="#b7bfc5", size=11)) if leyenda_abajo
        else dict(orientation="h", yanchor="bottom", y=1.0, x=0.02, title=None, font=dict(color="#b7bfc5")),
    )
    una_serie = sum(1 for t in fig.data if t.type == "bar") == 1
    for t in fig.data:
        base = getattr(t.marker, "color", None) if (t.type == "bar" and una_serie) else None
        if isinstance(base, str) and base in DEGRADADOS:
            vals = np.asarray(t.x if t.orientation == "h" else t.y, dtype=float)
            if vals.size > 1 and np.isfinite(vals).any():
                t.marker.color = vals
                t.marker.colorscale = DEGRADADOS[base]
                t.marker.cmin, t.marker.cmax = 0, float(np.nanmax(vals))
                t.marker.showscale = False
        if t.type == "bar":
            t.marker.cornerradius = 6
    lineas = [t for t in fig.data if t.type == "scatter" and t.mode and "lines" in t.mode and not getattr(t, "_glow", False)]
    for t in lineas:                                            # halo de brillo bajo cada línea
        c_ = t.line.color or LIMA
        fig.add_trace(go.Scatter(x=t.x, y=t.y, mode="lines", line=dict(color=c_, width=12, shape=t.line.shape), opacity=0.13,
                                 hoverinfo="skip", showlegend=False))
        fig.data = (fig.data[-1],) + fig.data[:-1]
    if lineas and len([t for t in fig.data if t.hoverinfo != "skip"]) == 1:
        fig.update_layout(showlegend=False)
    barras_h = [t for t in fig.data if t.type == "bar" and t.orientation == "h" and t.text is not None]
    if len(barras_h) == 1 and fig.layout.xaxis.range is None:                  # deja espacio para la etiqueta externa
        x_ = np.asarray(barras_h[0].x, dtype=float)
        if x_.size and np.isfinite(x_).any():
            fig.update_xaxes(range=[0, np.nanmax(x_) * 1.22])
    if leyenda_abajo:
        fig.update_layout(margin=dict(b=70))
    fig.update_xaxes(title=None, tickangle=0, automargin=True, gridcolor=BORDE, zeroline=False, linecolor=BORDE, tickfont=dict(color=TXT_SUAVE))
    fig.update_yaxes(title=None, gridcolor=BORDE, zeroline=False, linecolor=BORDE, tickfont=dict(color=TXT_SUAVE))
    return fig


def mostrar(fig):
    st.plotly_chart(fig, config={"displayModeBar": False})


def tabla(df, **kw):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:                      # Streamlit antiguo
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


class FilaKPI:
    """Junta las tarjetas de una fila y las pinta en una cuadrícula que se acomoda al ancho (sin cortar títulos)."""
    def __init__(self, n, min_px=180):
        self.n, self.min_px, self.items = n, min_px, []

    def __getitem__(self, i):
        return self

    def add(self, html_):
        self.items.append(html_)
        if len(self.items) == self.n:
            st.markdown(f'<div class="kpis n{self.n}" style="--n:{self.n}">{"".join(self.items)}</div>',
                        unsafe_allow_html=True)


def _pintar(col, html_):
    if isinstance(col, FilaKPI):
        col.add(html_)
    else:
        with col:
            st.markdown(html_, unsafe_allow_html=True)


def kpi(col, titulo, valor, ayuda=None, delta=None, unidad="%", inverso=False, icono=None):
    """Tarjeta KPI. delta = variación del último mes del periodo vs. el mes anterior (inverso=True: bajar es bueno)."""
    pill = ""
    if delta is not None and not pd.isna(delta):
        sube = delta >= 0
        cls = "up" if (sube != inverso) else "down"
        pill = '<div class="kpi-d %s"><b>%s %s%s</b> <span>vs mes anterior</span></div>' % (cls, "↗" if sube else "↘", n(abs(delta), 1), unidad)
    ic = '<span class="kpi-ic">%s</span>' % icono if icono else ""
    _pintar(col, '<div class="kpi" title="%s"><div class="kpi-t">%s<span>%s</span></div><div class="kpi-v">%s</div>%s</div>'
            % (html.escape(ayuda or ""), ic, html.escape(titulo), html.escape(str(valor)), pill))


def kpi_meta(col, titulo, valor, objetivo, cumple, ayuda="", icono=None):
    """Tarjeta KPI compacta contra la meta propuesta del plan (diapositiva 6)."""
    estado = '<span class="ok">✓ Cumple</span>' if cumple else '<span class="ko">✕ No cumple</span>'
    ic = '<span class="kpi-ic">%s</span>' % icono if icono else ""
    _pintar(col, '<div class="kpi sm" title="%s"><div class="kpi-t">%s<span>%s</span></div><div class="kpi-v">%s</div>'
                 '<div class="kpi-m">Meta: <b>%s</b>%s</div></div>'
                 % (html.escape(ayuda), ic, html.escape(titulo), html.escape(str(valor)), html.escape(objetivo), estado))


def var_mensual(serie):
    """% de cambio del último mes disponible vs. el anterior."""
    s_ = serie.dropna()
    return None if len(s_) < 2 or s_.iloc[-2] == 0 else (s_.iloc[-1] / s_.iloc[-2] - 1) * 100


def pp_mensual(serie):
    """Cambio en puntos porcentuales del último mes vs. el anterior."""
    s_ = serie.dropna()
    return None if len(s_) < 2 else s_.iloc[-1] - s_.iloc[-2]


def vacio(msg="No hay datos con los filtros actuales."):
    st.info(msg)


# ───────────────────────────── Datos ─────────────────────────────
if not DATA_DIR.exists():
    st.error("No encuentro la carpeta `modelo_nova/`. Ejecuta primero el notebook NOVA_RETAIL_modelo_de_datos.ipynb.")
    st.stop()


@st.cache_data(show_spinner="Cargando modelo de datos…")
def cargar(nombre):
    return pd.read_parquet(DATA_DIR / f"{nombre}.parquet")


dim_producto = cargar("dim_producto")
fv = cargar("fact_ventas").merge(dim_producto[["id_producto", "activo"]], on="id_producto", how="left")
fi = cargar("fact_inventario")
fp = cargar("fact_pedidos")
dim_sede = cargar("dim_sede")
dim_cliente = cargar("dim_cliente")

@st.cache_data
def cargar_modelos():
    try:
        return {"meta": json.loads((DATA_DIR / "modelos.json").read_text(encoding="utf-8")),
                "ventas": cargar("pred_ventas_total"), "tiendas": cargar("pred_tiendas"),
                "backtest": cargar("backtest_tiendas"), "quiebres": cargar("riesgo_quiebre")}
    except FileNotFoundError:
        return None


MOD = cargar_modelos()
MESES_ALL = sorted(fv["mes"].unique())
MULTI_ANIO = len({m[:4] for m in MESES_ALL}) > 1
CIUDADES = sorted(fv["ciudad_analisis"].dropna().unique())
CATEGORIAS = sorted(fv["categoria"].unique())
CANALES = ["Tienda física", "Online"]
TIENDAS = dim_sede.loc[dim_sede["es_tienda_fisica"]].set_index("id_sede")
NOMBRE_TIENDA = (TIENDAS.index + " · " + TIENDAS["ciudad_sede"] + " " + TIENDAS["zona"]).to_dict()
MESES_PICO = [m for m in MESES_ALL if m[5:7] in ("11", "12")]

# Metas del plan (diapositiva 6)
OBJ = dict(margen=(38.5, 39.0), descuento=1.5, dias_reg=0.01, quiebre=0.5, inv_venta=50.0, cumpl=(90.0, 110.0), entrega_pico=3.8, cancel_dev=3.5)

# ───────────────────────────── Filtros globales ─────────────────────────────
st.sidebar.markdown('<div class="side-label">FILTROS</div>', unsafe_allow_html=True)
m0, m1 = st.sidebar.select_slider("Periodo", options=MESES_ALL, value=(MESES_ALL[0], MESES_ALL[-1]), format_func=mes_corto)
ciudades = st.sidebar.multiselect("Ciudad", CIUDADES, default=CIUDADES,
                                  help="Para ventas online se usa la ciudad de entrega (= ciudad del cliente), no la sede CD01.")
canales = st.sidebar.multiselect("Canal", CANALES, default=CANALES)
cats = st.sidebar.multiselect("Categoría", CATEGORIAS, default=CATEGORIAS)
solo_ef = st.sidebar.toggle("Solo ventas efectivas", value=True,
                            help="Tiendas siempre cuentan. En online solo cuentan pedidos *Entregados* (se excluyen Cancelados y Devueltos).")
st.sidebar.markdown('<div class="side-label">META DE VENTAS</div>', unsafe_allow_html=True)
tipo_meta = st.sidebar.radio("Meta para medir cumplimiento", ["Recalibrada", "Original"], horizontal=True,
                             help="Recalibrada (propuesta del plan): venta real 2025 ÷ 12 × factor × índice estacional del mes. Original: la meta mensual fija de tiendas.csv.")
factor_meta = st.sidebar.number_input("Crecimiento sobre 2025", min_value=1.00, max_value=1.30, value=1.08, step=0.01, format="%.2f",
                                      disabled=tipo_meta == "Original", help="El plan propone × 1,08.")
st.sidebar.caption("Fuente: NOVA RETAIL · datos ficticios 2025 · valores en COP")

if not (ciudades and canales and cats):
    st.warning("Selecciona al menos una ciudad, un canal y una categoría.")
    st.stop()

MESES_SEL = [m for m in MESES_ALL if m0 <= m <= m1]

V_all = fv[fv["mes"].between(m0, m1) & fv["ciudad_analisis"].isin(ciudades) & fv["canal_venta"].isin(canales) & fv["categoria"].isin(cats)]
V = V_all[V_all["venta_efectiva"]] if solo_ef else V_all

ids_online = V_all.loc[V_all["es_online"], "id_transaccion"].unique()
P = fp[fp["id_pedido"].isin(ids_online)]                                   # pedidos con al menos una línea dentro de los filtros

I = fi[fi["mes"].between(m0, m1) & fi["categoria"].isin(cats)]
I = I[((I["id_sede"] != "CD01") & I["ciudad_sede"].isin(ciudades) & ("Tienda física" in canales)) |
      ((I["id_sede"] == "CD01") & ("Online" in canales))]                    # CD01 atiende todo el país: solo depende del canal
TIENDAS_SEL = [t for t in TIENDAS.index if TIENDAS.loc[t, "ciudad_sede"] in ciudades]


def descripcion_filtros():
    partes = [f"{mes_corto(m0)} – {mes_corto(m1)}",
              "todas las ciudades" if len(ciudades) == len(CIUDADES) else f"{len(ciudades)} de {len(CIUDADES)} ciudades",
              " + ".join(canales),
              "todas las categorías" if len(cats) == len(CATEGORIAS) else f"{len(cats)} de {len(CATEGORIAS)} categorías",
              "solo ventas efectivas" if solo_ef else "todas las ventas registradas",
              f"meta {tipo_meta.lower()}"]
    return " · ".join(partes)


# ───────────────────────────── Metas y cumplimiento ─────────────────────────────
@st.cache_data
def venta_tienda_mes():
    t = fv[~fv["es_online"]]
    return t.groupby(["id_sede", "mes"])["venta_neta_cop"].sum().unstack().reindex(index=TIENDAS.index, columns=MESES_ALL).fillna(0)


@st.cache_data
def meta_tienda_mes(tipo, factor):
    """Meta mensual por tienda. Recalibrada = venta 2025 ÷ 12 × factor × índice estacional (venta del mes ÷ promedio mensual)."""
    vs = venta_tienda_mes()
    if tipo == "Original":
        base = TIENDAS["meta_ventas_mensual_cop"].reindex(vs.index).values[:, None]
        return pd.DataFrame(np.repeat(base, len(MESES_ALL), axis=1), index=vs.index, columns=MESES_ALL)
    idx = vs.sum() / vs.sum().mean()
    return pd.DataFrame(vs.sum(axis=1).values[:, None] / len(MESES_ALL) * factor * idx.values[None, :], index=vs.index, columns=MESES_ALL)


VTM = venta_tienda_mes()
MTM = meta_tienda_mes(tipo_meta, factor_meta)


def cumplimiento(meses, tiendas=None, metas=None):
    tiendas = tiendas if tiendas is not None else TIENDAS_SEL
    metas = metas if metas is not None else MTM
    d = pd.DataFrame({"venta": VTM.loc[tiendas, meses].sum(axis=1), "meta": metas.loc[tiendas, meses].sum(axis=1)})
    d["cumpl"] = d["venta"] / d["meta"] * 100
    d["tienda"] = [NOMBRE_TIENDA[t] for t in d.index]
    return d


def metricas_tienda(meses, tiendas=None):
    """Cumplimiento + margen %, descuento % y disponibilidad por tienda (sin filtros de canal/categoría)."""
    tiendas = tiendas if tiendas is not None else TIENDAS_SEL
    d = cumplimiento(meses, tiendas)
    t = fv[fv["mes"].isin(meses) & fv["id_sede"].isin(tiendas)]
    g = t.groupby("id_sede").agg(neta=("venta_neta_cop", "sum"), mb=("margen_bruto_cop", "sum"), desc=("valor_descuento_cop", "sum"),
                                 bruta=("venta_bruta_cop", "sum"), tx=("id_transaccion", "nunique"))
    d = d.join(g)
    d["margen"] = d["mb"] / d["neta"] * 100
    d["descuento"] = d["desc"] / d["bruta"] * 100
    d["ticket"] = d["neta"] / d["tx"]
    inv = fi[fi["mes"].isin(meses) & fi["id_sede"].isin(tiendas)].groupby("id_sede")["dias_sin_stock_estimados"].agg(["sum", "mean"])
    d["dias_sin_stock"] = inv["sum"]
    d["dias_reg"] = inv["mean"]
    return d


def puntaje(d, pesos):
    """Índice 0–100 anclado a las metas del plan, no al promedio entre tiendas."""
    p = pd.DataFrame(index=d.index)
    p["Cumplimiento"] = (d["cumpl"].clip(upper=110) / 110 * 100)
    p["Margen"] = ((d["margen"] - 30) / (OBJ["margen"][1] - 30)).clip(0, 1) * 100
    p["Descuento"] = ((5.0 - d["descuento"]) / (5.0 - OBJ["descuento"])).clip(0, 1) * 100
    p["Disponibilidad"] = (1 - (d["dias_reg"] - OBJ["dias_reg"]).clip(lower=0) / 0.05).clip(0, 1) * 100
    w = pd.Series(pesos)
    return (p[w.index] * w).sum(axis=1) / w.sum(), p


# ───────────────────────────── Componentes ─────────────────────────────
def frente(titulo, valor, detalle):
    return f'<div class="frente"><div class="frente-t">{titulo}</div><div class="frente-v">{valor}</div><div class="frente-d">{detalle}</div></div>'


def fig_barras_h(df, x, y, titulo, alto=270, color=LIMA, texto=None, linea=None, linea_txt=None):
    fig = px.bar(df, y=y, x=x, orientation="h", text=texto)
    fig.update_traces(marker_color=color, textposition="outside", cliponaxis=False, textfont=dict(size=10))
    if linea is not None:
        fig.add_vline(x=linea, line_dash="dot", line_color="#ffffff", opacity=.7,
                      annotation_text=linea_txt, annotation_position="top", annotation_font=dict(size=10, color=TXT_SUAVE))
    fig.update_yaxes(tickfont=dict(size=10))
    return estilo(fig, alto, titulo)


def mes_lbls(meses):
    return [mes_corto(m) for m in meses]


# ───────────────────────────── 1 · Tablero principal ─────────────────────────────
def pagina_principal():
    st.title("¿Por qué NOVA RETAIL no es más rentable?")
    st.markdown('<div class="pregunta">Crecer con rentabilidad y usar mejor el capital. Las tiendas <b>no cumplen sus metas</b> y se pierde valor en cuatro frentes.</div>',
                unsafe_allow_html=True)
    st.caption(descripcion_filtros())
    if V.empty:
        return vacio()

    # ── cifras base ──
    neta, mb, bruta, desc = V["venta_neta_cop"].sum(), V["margen_bruto_cop"].sum(), V["venta_bruta_cop"].sum(), V["valor_descuento_cop"].sum()
    margen_pct, desc_pct = mb / neta * 100, desc / bruta * 100
    d20 = V[V["descuento_pct"] >= 0.2]
    m20 = d20["margen_bruto_cop"].sum() / d20["venta_neta_cop"].sum() * 100 if len(d20) else np.nan
    ult = I["mes"].max() if len(I) else None
    inv_ult = I.loc[I["mes"] == ult, "valor_inventario_final_cop"].sum() if ult else np.nan
    inv_cd = I.loc[(I["mes"] == ult) & (I["id_sede"] == "CD01"), "valor_inventario_final_cop"].sum() if ult else 0
    inv_venta = inv_ult / (neta / len(MESES_SEL) * 12) * 100                    # inventario ÷ venta anualizada
    quiebre = I["hubo_quiebre"].mean() * 100 if len(I) else np.nan
    pico = P[P["mes"].isin(MESES_PICO)]
    ent_pico = pico["dias_entrega"].mean() if len(pico) else np.nan
    ent_resto = P.loc[~P["mes"].isin(MESES_PICO), "dias_entrega"].mean() if len(P) else np.nan
    canc_dev = (P["estado_pedido"] != "Entregado").mean() * 100 if len(P) else np.nan
    M_ORIG, M_REC = meta_tienda_mes("Original", 1.0), meta_tienda_mes("Recalibrada", factor_meta)
    cu = cumplimiento(MESES_SEL, metas=M_ORIG)                       # diagnóstico: la meta vigente
    cu_rec = cumplimiento(MESES_SEL, metas=M_REC)
    cu_mes = (VTM.loc[TIENDAS_SEL, MESES_SEL] / M_ORIG.loc[TIENDAS_SEL, MESES_SEL] * 100)
    meses_ok = int((cu_mes >= 100).sum().sum())

    # ── 4 frentes (diapositiva 1) ──
    st.markdown('<div class="frentes">'
                + frente("Metas que no guían", f"{meses_ok} de {cu_mes.size}", f"meses-tienda con la meta vigente cumplida · las tiendas llegan al {pct(cu['cumpl'].min(), 0)}–{pct(cu['cumpl'].max(), 0)}")
                + frente("Descuentos sin retorno", f"{pct(margen_pct)} → {pct(m20)}", "margen bruto sin descuento vs. con 20 %; las unidades por línea no cambian")
                + frente("Inventario inflado", pct(inv_venta, 0), f"del valor de la venta anual · {pct(inv_cd / inv_ult * 100 if inv_ult else np.nan, 0)} está en CD01")
                + frente("Online frágil", f"{n(ent_pico, 1)} días", f"de entrega en nov–dic vs. {n(ent_resto, 1)} el resto del año")
                + '</div>', unsafe_allow_html=True)

    # ── KPIs contra la meta del plan (diapositiva 6) ──
    c = FilaKPI(7)
    kpi_meta(c[0], "Metas incumplidas", f"{int((cu['cumpl'] < 100).sum())} de {len(cu)}", "90–110 %",
             cu["cumpl"].min() >= OBJ["cumpl"][0] and cu["cumpl"].max() <= OBJ["cumpl"][1], f"Tiendas bajo el 100 % de su meta vigente. Hoy llegan al {pct(cu['cumpl'].min(), 0)}–{pct(cu['cumpl'].max(), 0)}.", "◎")
    kpi_meta(c[1], "% margen bruto", pct(margen_pct), "38,5–39 %", margen_pct >= OBJ["margen"][0], "Ventas netas − costo de lo vendido, sobre ventas netas.", "%")
    kpi_meta(c[2], "% venta en descuentos", pct(desc_pct, 2), "≤ 1,5 %", desc_pct <= OBJ["descuento"], "Valor de descuentos ÷ venta bruta.", "↓")
    kpi_meta(c[3], "% inventario vs. venta", pct(inv_venta, 0), "≤ 50 %", inv_venta <= OBJ["inv_venta"], "Valor del inventario al cierre del periodo (a costo) ÷ venta neta anualizada.", "▤")
    kpi_meta(c[4], "% registros sin stock", pct(quiebre, 2), "≤ 0,5 %", quiebre <= OBJ["quiebre"], "% de registros producto-sede-mes con días sin stock.", "!")
    kpi_meta(c[5], "Días de entrega nov–dic", f"{n(ent_pico, 1)} días", "≤ 3,8 días", ent_pico <= OBJ["entrega_pico"], "Promedio de días de entrega en noviembre y diciembre.", "➜")
    kpi_meta(c[6], "% cancelados o devueltos", pct(canc_dev), "≤ 3,5 %", canc_dev <= OBJ["cancel_dev"], "% de pedidos online cancelados o devueltos.", "↺")

    # ── Fila 1: metas ──
    a, b, c3 = st.columns([1.15, 1.25, 1], gap="small")
    with a:
        d = cu[["tienda", "cumpl"]].rename(columns={"cumpl": "Meta vigente"}).join(cu_rec[["cumpl"]].rename(columns={"cumpl": "Meta recalibrada"}))
        d = d.sort_values("Meta vigente")
        fig = go.Figure()
        fig.add_bar(y=d["tienda"], x=d["Meta vigente"], orientation="h", name="Meta vigente", marker_color=NARANJA,
                    text=d["Meta vigente"].map(lambda v: f"{v:.0f}%"), textposition="outside", cliponaxis=False, textfont=dict(size=9))
        fig.add_bar(y=d["tienda"], x=d["Meta recalibrada"], orientation="h", name="Meta recalibrada", marker_color=LIMA,
                    text=d["Meta recalibrada"].map(lambda v: f"{v:.0f}%"), textposition="outside", cliponaxis=False, textfont=dict(size=9))
        fig.update_layout(barmode="group", bargap=.25, bargroupgap=.05)
        fig.add_vline(x=100, line_dash="dot", line_color="#fff", opacity=.7)
        fig.update_xaxes(range=[0, 125], ticksuffix="%")
        fig.update_yaxes(tickfont=dict(size=9))
        mostrar(estilo(fig, 330, "Cumplimiento por tienda (%)"))
    with b:
        vm = VTM.loc[TIENDAS_SEL, MESES_SEL].sum() / 1e6
        mo = meta_tienda_mes("Original", 1.0).loc[TIENDAS_SEL, MESES_SEL].sum() / 1e6
        mr = meta_tienda_mes("Recalibrada", factor_meta).loc[TIENDAS_SEL, MESES_SEL].sum() / 1e6
        x = mes_lbls(MESES_SEL)
        fig = go.Figure()
        fig.add_bar(x=x, y=vm.values, name="Venta real", marker_color=LIMA, hovertemplate="%{x}: $%{y:,.0f} M<extra>Venta</extra>")
        fig.add_scatter(x=x, y=mo.values, name="Meta original", mode="lines", line=dict(color=NARANJA, width=2, dash="dash"), hovertemplate="%{x}: $%{y:,.0f} M<extra>Meta original</extra>")
        fig.add_scatter(x=x, y=mr.values, name="Meta recalibrada", mode="lines+markers", line=dict(color=CELESTE, width=2), marker=dict(size=5), hovertemplate="%{x}: $%{y:,.0f} M<extra>Meta recalibrada</extra>")
        mostrar(estilo(fig, 330, "Venta vs. meta por mes (COP M)", leyenda_abajo=True))
    with c3:
        dm = metricas_tienda([MESES_SEL[-1]])
        sc, _ = puntaje(dm, {"Cumplimiento": 50, "Margen": 25, "Descuento": 15, "Disponibilidad": 10})
        dm["indice"] = sc
        top = dm.sort_values("indice", ascending=False).head(5)
        filas = "".join(f'<div class="r"><span class="k">{i}</span><div style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{html.escape(r.tienda)}<div class="bar" style="margin-top:4px"><i style="width:{min(r.cumpl, 110) / 1.1:.0f}%"></i></div></div>'
                        f'<b style="text-align:right">{r.indice:.0f}</b></div>' for i, r in enumerate(top.itertuples(), 1))
        st.markdown(f'<div class="panel hero" style="height:340px"><div class="hero-badge">🏆 Carrera por el bono · Top 5 de {mes_corto(MESES_SEL[-1])}</div>'
                    f'<div class="panel-s">Índice 0–100 · barra = cumplimiento de meta</div><div class="mini-lb">{filas}</div></div>',
                    unsafe_allow_html=True)

    # ── Fila 2: rentabilidad ──
    a, b, c3 = st.columns(3, gap="small")
    with a:
        g = V.groupby("mes").agg(mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"))
        y = (g["mb"] / g["v"] * 100).values
        fig = go.Figure()
        fig.add_hrect(y0=OBJ["margen"][0], y1=OBJ["margen"][1], fillcolor=LIMA, opacity=.12, line_width=0,
                      annotation_text="meta 38,5–39 %", annotation_position="top left", annotation_font=dict(size=10, color=TXT_SUAVE))
        fig.add_scatter(x=mes_lbls(g.index), y=y, mode="lines+markers", line=dict(color=LIMA, width=3), marker=dict(size=6), hovertemplate="%{x}: %{y:.2f}%<extra></extra>")
        fig.update_yaxes(range=[min(y.min(), 36) - .5, 39.6], ticksuffix="%")
        mostrar(estilo(fig, 260, "Margen bruto % por mes"))
    with b:
        d = V.groupby("descuento_pct").agg(mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"), u=("unidades", "mean")).reset_index()
        d["m"] = d["mb"] / d["v"] * 100
        d["t"] = (d["descuento_pct"] * 100).round().astype(int).astype(str) + "%"
        fig = px.bar(d, x="t", y="m", text=[f"{m:.0f}% · {u:.1f} u" for m, u in zip(d["m"], d["u"])])
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False, textfont=dict(size=10))
        fig.update_yaxes(range=[0, d["m"].max() * 1.25], ticksuffix="%")
        mostrar(estilo(fig, 260, "Margen y unidades según descuento"))
    with c3:
        g = V.groupby("proveedor").agg(mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"))
        g["m"] = g["mb"] / g["v"] * 100
        g = g.sort_values("m").reset_index()
        g["prov"] = g["proveedor"].str.replace("Proveedor ", "Prov. ")
        fig = fig_barras_h(g, "m", "prov", "Margen % por proveedor", 260, texto=g["m"].map(lambda v: f"{v:.1f}%"), linea=margen_pct, linea_txt="promedio")
        fig.update_xaxes(range=[30, g["m"].max() + 2.5], ticksuffix="%")
        mostrar(fig)

    # ── Fila 3: capital y operación ──
    a, b, c3 = st.columns(3, gap="small")
    with a:
        g = I.assign(sede=np.where(I["id_sede"] == "CD01", "CD01 (online)", "Tiendas")).groupby(["mes", "sede"])["valor_inventario_final_cop"].sum().reset_index()
        g["M"] = g["valor_inventario_final_cop"] / 1e6
        g["lbl"] = g["mes"].map(mes_corto)
        fig = px.bar(g, x="lbl", y="M", color="sede", color_discrete_map={"CD01 (online)": NARANJA, "Tiendas": LIMA},
                     category_orders={"lbl": mes_lbls(MESES_SEL), "sede": ["Tiendas", "CD01 (online)"]})
        fig.update_traces(marker_line_color=CARD, marker_line_width=1, hovertemplate="%{x} · %{fullData.name}: $%{y:,.0f} M<extra></extra>")
        mostrar(estilo(fig, 260, "Inventario a costo (COP M)"))
    with b:
        g = P[P["dias_entrega"].notna()].groupby("mes")["dias_entrega"].mean()
        fig = go.Figure()
        for mp in [m for m in MESES_PICO if m in g.index]:
            fig.add_vrect(x0=mes_corto(mp), x1=mes_corto(mp), line_width=14, line_color="rgba(255,138,61,.15)")
        fig.add_hline(y=OBJ["entrega_pico"], line_dash="dot", line_color="#fff", opacity=.6, annotation_text="meta pico 3,8",
                      annotation_font=dict(size=10, color=TXT_SUAVE), annotation_position="top left")
        fig.add_scatter(x=mes_lbls(g.index), y=g.values, mode="lines+markers", line=dict(color=CELESTE, width=3), marker=dict(size=6),
                        hovertemplate="%{x}: %{y:.1f} días<extra></extra>")
        fig.update_yaxes(range=[0, max(g.max() * 1.2, 4.5)] if len(g) else None)
        mostrar(estilo(fig, 260, "Días de entrega online"))
    with c3:
        extra_desc = (V.loc[V["descuento_pct"] > 0.10, "venta_bruta_cop"] * (V.loc[V["descuento_pct"] > 0.10, "descuento_pct"] - 0.10)).sum()
        caja = 0.15 * inv_ult if not np.isnan(inv_ult) else np.nan
        inact = V.loc[V["activo"] == False, "venta_neta_cop"].sum() / neta * 100
        st.markdown('<div class="panel" style="height:270px"><div class="panel-t">Resultado esperado del plan</div>'
                    '<div class="panel-s">Volumen constante · validar con finanzas</div>'
                    f'<div class="sig"><div class="sig-i">$</div><div><div class="sig-a">Tope de descuento al 10 %</div><div class="sig-d">≈ <b>{millones(extra_desc)}</b> más de margen</div></div></div>'
                    f'<div class="sig"><div class="sig-i">▤</div><div><div class="sig-a">Inventario −15 %</div><div class="sig-d">≈ <b>{millones(caja)}</b> de caja liberada</div></div></div>'
                    f'<div class="sig"><div class="sig-i">✕</div><div><div class="sig-a">Catálogo</div><div class="sig-d"><b>{pct(inact)}</b> de la venta en inactivos</div></div></div>'
                    '</div>', unsafe_allow_html=True)


# ───────────────────────────── 2 · Carrera por el bono ─────────────────────────────
def pagina_bono():
    st.title("Carrera por el bono")
    st.markdown('<div class="pregunta">¿Quién va ganando, quién se lleva el bono y <b>cuánto le falta</b> a cada tienda?</div>', unsafe_allow_html=True)

    a, b, c3 = st.columns([1.2, 1.4, 1.2])
    with a:
        modo = st.radio("Periodo de la carrera", ["Mes", "Trimestre", "Periodo del filtro"], horizontal=True)
    if modo == "Mes":
        opciones = [[m] for m in MESES_SEL]
        nombres = [mes_corto(m) for m in MESES_SEL]
    elif modo == "Trimestre":
        tri = {}
        for m in MESES_SEL:
            tri.setdefault(f"T{(int(m[5:7]) - 1) // 3 + 1} {m[:4]}", []).append(m)
        nombres, opciones = list(tri.keys()), list(tri.values())
    else:
        nombres, opciones = [f"{mes_corto(m0)} – {mes_corto(m1)}"], [MESES_SEL]
    with b:
        i_sel = st.selectbox("Cuál", range(len(nombres)), index=len(nombres) - 1, format_func=lambda i: nombres[i])
    with c3:
        umbral = st.slider("Umbral del bono (% de cumplimiento)", 80, 110, 100, 1)
    meses = opciones[i_sel]
    previo = opciones[i_sel - 1] if i_sel > 0 else None

    with st.expander("Pesos del índice competitivo"):
        k = st.columns(4)
        pesos = {"Cumplimiento": k[0].slider("Cumplimiento", 0, 100, 50, 5), "Margen": k[1].slider("Margen %", 0, 100, 25, 5),
                 "Descuento": k[2].slider("Disciplina en descuento", 0, 100, 15, 5), "Disponibilidad": k[3].slider("Disponibilidad", 0, 100, 10, 5)}
        st.caption("Cada componente va de 0 a 100 contra las metas del plan: cumplimiento hasta 110 %, margen hasta 39 %, "
                   "descuento de 5 % (0 pts) a ≤ 1,5 % (100 pts) de la venta bruta, días sin stock ≤ 0,01 por registro.")
    if sum(pesos.values()) == 0:
        return vacio("Asigna peso a al menos un componente.")
    if not TIENDAS_SEL:
        return vacio()

    d = metricas_tienda(meses)
    d["indice"], comp = puntaje(d, pesos)
    d["meta_bono"] = d["meta"] * umbral / 100
    d["falta"] = (d["meta_bono"] - d["venta"]).clip(lower=0)
    d["gana"] = d["cumpl"] >= umbral
    d = d.sort_values("indice", ascending=False)
    d["pos"] = range(1, len(d) + 1)
    if previo:
        dp = metricas_tienda(previo)
        dp["indice"], _ = puntaje(dp, pesos)
        d["mov"] = dp["indice"].rank(ascending=False, method="first").reindex(d.index) - d["pos"]
    else:
        d["mov"] = np.nan
    lider = d.iloc[0]
    st.caption(f"{nombres[i_sel]} · meta {tipo_meta.lower()} · umbral del bono {umbral} % · "
               f"{int(d['gana'].sum())} de {len(d)} tiendas lo alcanzan")

    # ── podio ──
    pods = ""
    for i, r in enumerate(d.head(3).itertuples(), 1):
        estado = "🏆 Gana el bono" if r.gana else f"Le faltan {millones(r.falta)} para el bono"
        pods += (f'<div class="pod p{i}"><div class="pod-n">#{i} en el índice</div><div class="pod-t">{html.escape(r.tienda)}</div>'
                 f'<div class="pod-v">{r.indice:.0f}<span style="font-size:1rem;color:#c9d6bf"> pts</span></div>'
                 f'<div class="pod-d">Cumplimiento {pct(r.cumpl)} · {estado}</div></div>')
    st.markdown(f'<div class="podio">{pods}</div>', unsafe_allow_html=True)

    # ── tabla de posiciones ──
    filas = ('<div class="lb-row head"><span>#</span><span>Tienda</span><span>Avance hacia el bono</span><span>Cumpl.</span>'
             '<span>Falta (COP)</span><span>Margen</span><span>Desc.</span><span>Índice</span></div>')
    for r in d.itertuples():
        ancho = min(r.cumpl, 115) / 115 * 100
        marca = umbral / 115 * 100
        clase = "" if r.cumpl >= umbral * 0.95 else "lejos"
        if pd.isna(r.mov) or r.mov == 0:
            mv = '<span class="mv-eq">＝</span>'
        elif r.mov > 0:
            mv = f'<span class="mv-up">▲{int(r.mov)}</span>'
        else:
            mv = f'<span class="mv-dn">▼{int(-r.mov)}</span>'
        rk = f"r{r.pos}" if r.pos <= 3 else ""
        falta = '<span class="badge si">BONO</span>' if r.gana else millones(r.falta, 1)
        filas += (f'<div class="lb-row"><span class="lb-rank {rk}">{r.pos}</span><span>{html.escape(r.tienda)} {mv}</span>'
                  f'<span class="bar"><i class="{clase}" style="width:{ancho:.0f}%"></i><u style="left:{marca:.0f}%"></u></span>'
                  f'<span><b>{pct(r.cumpl)}</b></span><span>{falta}</span><span>{pct(r.margen)}</span><span>{pct(r.descuento, 2)}</span>'
                  f'<span><b style="color:#c5f542">{r.indice:.0f}</b></span></div>')
    st.markdown(f'<div class="panel"><div class="panel-t">Tabla de posiciones</div>'
                f'<div class="panel-s">Ordenada por índice. La línea blanca marca el umbral del bono; ▲▼ = puestos ganados o perdidos vs. el periodo anterior.</div>{filas}</div>',
                unsafe_allow_html=True)

    a, b = st.columns(2, gap="small")
    with a:
        g = d.sort_values("falta")
        g = g[~g["gana"]]
        if g.empty:
            st.success("Todas las tiendas alcanzan el umbral del bono en este periodo.")
        else:
            fig = fig_barras_h(g.sort_values("falta", ascending=False), g.sort_values("falta", ascending=False)["falta"] / 1e6, "tienda",
                               "Cuánto le falta a cada tienda para el bono (COP M)", 330, color=NARANJA,
                               texto=(g.sort_values("falta", ascending=False)["falta"] / 1e6).map(lambda v: n(v, 1)))
            mostrar(fig)
    with b:
        cm = comp.loc[d.index].copy()
        cm.index = d["tienda"]
        fig = px.imshow(cm.iloc[::-1], aspect="auto", text_auto=".0f", color_continuous_scale=ESCALA_CALOR, zmin=0, zmax=100)
        fig.update_coloraxes(showscale=False)
        fig.update_xaxes(side="top")
        mostrar(estilo(fig, 330, "Puntos por componente (0–100)"))

    hm = (VTM.loc[TIENDAS_SEL, MESES_SEL] / MTM.loc[TIENDAS_SEL, MESES_SEL] * 100)
    hm = hm.loc[d.index]
    hm.index = d["tienda"]
    hm.columns = mes_lbls(MESES_SEL)
    fig = px.imshow(hm, aspect="auto", text_auto=".0f", color_continuous_scale=ESCALA_CALOR, zmin=min(60, hm.min().min()), zmax=max(105, hm.max().max()))
    fig.update_coloraxes(showscale=False)
    mostrar(estilo(fig, 360, f"Cumplimiento mensual de cada tienda (%) · meta {tipo_meta.lower()}"))
    if tipo_meta == "Recalibrada" and modo == "Periodo del filtro" and len(MESES_SEL) == len(MESES_ALL):
        st.info("Con la meta recalibrada sobre la misma venta de 2025, en el año completo todas las tiendas quedan iguales "
                f"({pct(100 / factor_meta)}). La carrera se diferencia por mes o trimestre; en 2026 se mediría contra venta nueva.")


# ───────────────────────────── 3 · Rentabilidad ─────────────────────────────
def pagina_rentabilidad():
    st.title("Rentabilidad y descuentos")
    st.markdown('<div class="pregunta">¿Dónde se pierde margen? Descuentos que <b>no suben las unidades</b>, proveedores más caros y productos inactivos.</div>',
                unsafe_allow_html=True)
    st.caption(descripcion_filtros())
    if V.empty:
        return vacio()
    neta, mb = V["venta_neta_cop"].sum(), V["margen_bruto_cop"].sum()
    desc_pct = V["valor_descuento_cop"].sum() / V["venta_bruta_cop"].sum() * 100

    tope = st.slider("Simular tope de descuento", 0, 20, 10, 5, format="%d %%",
                     help="Las líneas con descuento mayor se recalculan al tope, con las mismas unidades (escenario del plan).") / 100
    exc = V[V["descuento_pct"] > tope]
    extra = (exc["venta_bruta_cop"] * (exc["descuento_pct"] - tope)).sum()
    c = FilaKPI(5)
    kpi_meta(c[0], "% de margen bruto", pct(mb / neta * 100), "38,5–39 %", mb / neta * 100 >= 38.5, icono="%")
    kpi_meta(c[1], "% de la venta en descuentos", pct(desc_pct, 2), "≤ 1,5 %", desc_pct <= 1.5, icono="↓")
    kpi(c[2], "Margen que se recupera con el tope", millones(extra), "Escenario con volumen constante.", icono="$")
    kpi(c[3], "% de margen bruto con el tope", pct((mb + extra) / (neta + extra) * 100), icono="◎")
    kpi(c[4], "% de la venta en productos inactivos", pct(V.loc[V["activo"] == False, "venta_neta_cop"].sum() / neta * 100), icono="✕")

    with st.expander("¿Cómo funciona el simulador?"):
        txt = ("Toma cada línea de venta con un descuento **mayor al tope** y la recalcula al tope, manteniendo las **mismas unidades**. "
               "El margen recuperado es: venta bruta × (descuento aplicado − tope). Es un escenario aritmético, no un pronóstico.\n\n")
        if MOD:
            e = MOD["meta"]["descuento"]
            txt += (f"**¿Por qué es válido suponer las mismas unidades?** Una regresión de unidades por línea contra el % de descuento, "
                    f"con efectos fijos de producto, tienda y mes, estima que 10 puntos más de descuento cambian las unidades en "
                    f"**{n(e['efecto_10pp_pct'], 2)} %** (IC 95 %: {n(e['efecto_10pp_ic95_pct'][0], 1)} % a {n(e['efecto_10pp_ic95_pct'][1], 1)} %; "
                    f"p = {n(e['p_valor'], 2)}). El descuento no está moviendo las ventas, así que quitarlo no debería hacerlas caer.")
        st.markdown(txt)

    a, b, c3 = st.columns(3, gap="small")
    with a:
        d = V.groupby("descuento_pct").agg(mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"), u=("unidades", "mean"), l=("id_linea_venta", "count")).reset_index()
        d["m"] = d["mb"] / d["v"] * 100
        d["t"] = (d["descuento_pct"] * 100).round().astype(int).astype(str) + "%"
        fig = px.bar(d, x="t", y="m", text=d["m"].map(lambda v: f"{v:.0f}%"))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        fig.update_yaxes(range=[0, d["m"].max() * 1.25], ticksuffix="%")
        mostrar(estilo(fig, 280, "Margen % según descuento"))
    with b:
        fig = px.bar(d, x="t", y="u", text=d["u"].map(lambda v: n(v, 2)))
        fig.update_traces(marker_color=CELESTE, textposition="outside", cliponaxis=False)
        fig.update_yaxes(range=[0, d["u"].max() * 1.25])
        mostrar(estilo(fig, 280, "Unidades por línea según descuento (no suben)"))
    with c3:
        t = V[~V["es_online"]].groupby("id_sede").agg(d_=("valor_descuento_cop", "sum"), b_=("venta_bruta_cop", "sum"))
        t["p"] = t["d_"] / t["b_"] * 100
        t = t.sort_values("p").reset_index()
        t["tienda"] = t["id_sede"].map(NOMBRE_TIENDA)
        fig = fig_barras_h(t, "p", "tienda", "Descuento / venta bruta por tienda (%)", 280, color=NARANJA, texto=t["p"].map(lambda v: f"{v:.2f}%"),
                           linea=OBJ["descuento"], linea_txt="meta ≤1,5")
        mostrar(fig)

    a, b, c3 = st.columns(3, gap="small")
    with a:
        g = V.groupby("proveedor").agg(mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"))
        g["m"] = g["mb"] / g["v"] * 100
        g = g.sort_values("m").reset_index()
        fig = fig_barras_h(g, "m", "proveedor", "Margen % por proveedor", 290, texto=g["m"].map(lambda v: f"{v:.1f}%"), linea=mb / neta * 100, linea_txt="promedio")
        fig.update_xaxes(range=[30, g["m"].max() + 2.5], ticksuffix="%")
        mostrar(fig)
    with b:
        g = V.groupby("categoria").agg(mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"))
        g["m"] = g["mb"] / g["v"] * 100
        g = g.sort_values("mb").reset_index()
        fig = fig_barras_h(g, g["mb"] / 1e6, "categoria", "Margen bruto por categoría (COP M)", 290,
                           texto=[f"{n(x / 1e6)} · {m:.1f}%" for x, m in zip(g["mb"], g["m"])])
        mostrar(fig)
    with c3:
        g = V.groupby("mes").agg(d_=("valor_descuento_cop", "sum"), b_=("venta_bruta_cop", "sum"), mb=("margen_bruto_cop", "sum"), v=("venta_neta_cop", "sum"))
        fig = go.Figure()
        fig.add_bar(x=mes_lbls(g.index), y=g["d_"] / g["b_"] * 100, name="Descuento %", marker_color=NARANJA)
        fig.add_hline(y=OBJ["descuento"], line_dash="dot", line_color="#fff", opacity=.6, annotation_text="meta ≤1,5 %", annotation_font=dict(size=10, color=TXT_SUAVE))
        fig.update_yaxes(ticksuffix="%")
        mostrar(estilo(fig, 290, "Descuento / venta bruta por mes"))

    st.subheader("Productos inactivos que se siguen vendiendo")
    g = V[V["activo"] == False].groupby(["nombre_producto", "categoria", "proveedor"]).agg(
        venta=("venta_neta_cop", "sum"), margen=("margen_bruto_cop", "sum"), unidades=("unidades", "sum")).reset_index().sort_values("venta", ascending=False)
    g["margen %"] = g["margen"] / g["venta"] * 100
    g["venta"] = g["venta"] / 1e6
    g["margen"] = g["margen"] / 1e6
    tabla(g.rename(columns={"nombre_producto": "Producto", "categoria": "Categoría", "proveedor": "Proveedor", "venta": "Venta (COP M)",
                            "margen": "Margen (COP M)", "unidades": "Unidades"}).round(1))


# ───────────────────────────── 4 · Inventario y capital ─────────────────────────────
def pagina_inventario():
    st.title("Inventario y capital")
    st.markdown('<div class="pregunta">El inventario casi se duplicó en el año y <b>la mayor parte está en CD01</b>. ¿Cuánto capital se puede liberar sin perder venta?</div>',
                unsafe_allow_html=True)
    st.caption(descripcion_filtros() + " · CD01 se incluye cuando el canal Online está seleccionado.")
    if I.empty:
        return vacio()
    ult, pri = I["mes"].max(), I["mes"].min()
    inv_u = I.loc[I["mes"] == ult, "valor_inventario_final_cop"].sum()
    inv_p = I.loc[I["mes"] == pri, "valor_inventario_final_cop"].sum()
    cd = I.loc[(I["mes"] == ult) & (I["id_sede"] == "CD01"), "valor_inventario_final_cop"].sum()
    venta_anual = V["venta_neta_cop"].sum() / len(MESES_SEL) * 12
    red = st.slider("Simular reducción del inventario", 0, 40, 15, 5, format="%d %%")
    c = FilaKPI(5)
    kpi(c[0], f"Valor del inventario a costo ({mes_corto(ult)})", millones(inv_u), icono="▤")
    kpi(c[1], f"Crecimiento del inventario vs. {mes_corto(pri)}", pct((inv_u / inv_p - 1) * 100 if inv_p else np.nan, 0), icono="↗")
    kpi_meta(c[2], "Inventario como % de la venta anual", pct(inv_u / venta_anual * 100, 0), "≤ 50 %", inv_u / venta_anual * 100 <= 50, icono="%")
    kpi(c[3], "% del inventario en CD01", pct(cd / inv_u * 100 if inv_u else np.nan, 0), icono="⌂")
    kpi(c[4], f"Caja liberada al reducir {red} %", millones(inv_u * red / 100), icono="$")

    a, b, c3 = st.columns(3, gap="small")
    with a:
        g = I.assign(sede=np.where(I["id_sede"] == "CD01", "CD01 (online)", "Tiendas")).groupby(["mes", "sede"])["valor_inventario_final_cop"].sum().reset_index()
        g["M"] = g["valor_inventario_final_cop"] / 1e6
        g["lbl"] = g["mes"].map(mes_corto)
        fig = px.bar(g, x="lbl", y="M", color="sede", color_discrete_map={"CD01 (online)": NARANJA, "Tiendas": LIMA},
                     category_orders={"lbl": mes_lbls(MESES_SEL), "sede": ["Tiendas", "CD01 (online)"]})
        fig.update_traces(marker_line_color=CARD, marker_line_width=1)
        mostrar(estilo(fig, 290, "Valor del inventario al cierre (COP M)"))
    with b:
        mp = I.groupby(["id_sede", "mes"]).agg(s=("unidades_finales", "sum"), v=("unidades_vendidas_mes", "sum")).reset_index()
        cob = mp.groupby("id_sede").agg(s=("s", "mean"), v=("v", "mean"))
        cob["cob"] = cob["s"] / cob["v"]
        tiendas_cob = cob.drop("CD01", errors="ignore").sort_values("cob").reset_index()
        tiendas_cob["tienda"] = tiendas_cob["id_sede"].map(NOMBRE_TIENDA)
        fig = fig_barras_h(tiendas_cob, "cob", "tienda", "Cobertura por tienda (meses)", 290, texto=tiendas_cob["cob"].map(lambda v: n(v, 1)))
        fig.add_vrect(x0=1.5, x1=4, fillcolor=LIMA, opacity=.08, line_width=0, annotation_text="rango sano 1,5–4", annotation_position="top left",
                      annotation_font=dict(size=10, color=TXT_SUAVE))
        mostrar(fig)
        if "CD01" in cob.index:
            st.caption(f"CD01: **{n(cob.loc['CD01', 'cob'], 0)} meses** de cobertura (stock promedio ÷ unidades despachadas por mes).")
    with c3:
        g = I.groupby("mes")["dias_sin_stock_estimados"].sum()
        fig = px.bar(x=mes_lbls(g.index), y=g.values)
        fig.update_traces(marker_color=NARANJA)
        mostrar(estilo(fig, 290, "Días sin stock por mes (se concentran en el pico)"))

    st.subheader("Productos con exceso de cobertura")
    umbral = st.slider("Cobertura mínima para listar (meses)", 2, 12, 6)
    mp = I.groupby(["id_sede", "id_producto", "nombre_producto", "categoria", "proveedor", "costo_unitario_cop"]).agg(
        stock=("unidades_finales", "mean"), vend=("unidades_vendidas_mes", "mean")).reset_index()
    mp = mp[mp["vend"] > 0]
    mp["cob"] = mp["stock"] / mp["vend"]
    mp["valor"] = mp["stock"] * mp["costo_unitario_cop"] / 1e6
    ex = mp[mp["cob"] >= umbral].sort_values("valor", ascending=False)
    st.caption(f"{len(ex)} combinaciones sede-producto con ≥ {umbral} meses de cobertura, que inmovilizan {millones(ex['valor'].sum() * 1e6)} en promedio.")
    tabla(ex[["id_sede", "nombre_producto", "categoria", "proveedor", "stock", "vend", "cob", "valor"]].rename(columns={
        "id_sede": "Sede", "nombre_producto": "Producto", "categoria": "Categoría", "proveedor": "Proveedor", "stock": "Stock prom.",
        "vend": "Ventas/mes", "cob": "Cobertura (meses)", "valor": "Valor (COP M)"}).round(1).head(200), height=360)


# ───────────────────────────── 5 · Online en el pico ─────────────────────────────
def pagina_online():
    st.title("Online en el pico")
    st.markdown('<div class="pregunta">La entrega se alarga justo en <b>noviembre y diciembre</b>, cuando más se vende. ¿Dónde reforzar la logística?</div>',
                unsafe_allow_html=True)
    st.caption(descripcion_filtros())
    if "Online" not in canales:
        return vacio("Selecciona el canal Online.")
    if P.empty:
        return vacio()
    pico, resto = P[P["mes"].isin(MESES_PICO)], P[~P["mes"].isin(MESES_PICO)]
    cd = (P["estado_pedido"] != "Entregado").mean() * 100
    part = V.loc[V["es_online"], "venta_neta_cop"].sum() / V["venta_neta_cop"].sum() * 100 if len(V) else np.nan
    c = FilaKPI(5)
    kpi_meta(c[0], "Días de entrega en nov–dic", f"{n(pico['dias_entrega'].mean(), 1)} días", "≤ 3,8 días", pico["dias_entrega"].mean() <= 3.8, icono="➜")
    kpi(c[1], "Días de entrega el resto del año", f"{n(resto['dias_entrega'].mean(), 1)} días", icono="◷")
    kpi_meta(c[2], "% de pedidos cancelados o devueltos", pct(cd), "≤ 3,5 %", cd <= 3.5, icono="↺")
    kpi(c[3], "% de la venta que es online", pct(part), icono="◎")
    kpi(c[4], "Pedidos online", n(len(P)), icono="▣")

    a, b, c3 = st.columns(3, gap="small")
    with a:
        g = P[P["dias_entrega"].notna()].groupby("mes")["dias_entrega"].mean()
        fig = go.Figure(go.Scatter(x=mes_lbls(g.index), y=g.values, mode="lines+markers", line=dict(color=CELESTE, width=3)))
        fig.add_hline(y=3.8, line_dash="dot", line_color="#fff", opacity=.6, annotation_text="meta pico", annotation_font=dict(size=10, color=TXT_SUAVE))
        fig.update_yaxes(range=[0, max(g.max() * 1.2, 4.5)])
        mostrar(estilo(fig, 280, "Días de entrega por mes"))
    with b:
        e = pd.DataFrame({"Pico (nov–dic)": pico.groupby("ciudad_entrega")["dias_entrega"].mean(),
                          "Resto del año": resto.groupby("ciudad_entrega")["dias_entrega"].mean()}).sort_values("Pico (nov–dic)")
        fig = go.Figure()
        fig.add_bar(y=e.index, x=e["Resto del año"], orientation="h", name="Resto del año", marker_color="#3a4148")
        fig.add_bar(y=e.index, x=e["Pico (nov–dic)"], orientation="h", name="Pico (nov–dic)", marker_color=NARANJA,
                    text=e["Pico (nov–dic)"].map(lambda v: n(v, 1)), textposition="outside", cliponaxis=False)
        fig.update_layout(barmode="group")
        mostrar(estilo(fig, 280, "Días de entrega por ciudad: pico vs. resto"))
    with c3:
        g = P.groupby(["mes", "estado_pedido"]).size().unstack(fill_value=0)
        tasa = (g.drop(columns="Entregado", errors="ignore").sum(axis=1) / g.sum(axis=1) * 100)
        fig = px.bar(x=mes_lbls(tasa.index), y=tasa.values, text=[f"{v:.1f}%" for v in tasa.values])
        fig.update_traces(marker_color=NARANJA, textposition="outside", cliponaxis=False, textfont=dict(size=10))
        fig.add_hline(y=3.5, line_dash="dot", line_color="#fff", opacity=.6, annotation_text="meta 3,5 %", annotation_font=dict(size=10, color=TXT_SUAVE))
        fig.update_yaxes(ticksuffix="%", range=[0, max(tasa.max() * 1.3, 4)])
        mostrar(estilo(fig, 280, "Cancelación + devolución por mes"))

    a, b = st.columns([1.4, 1], gap="small")
    with a:
        hm = P[P["dias_entrega"].notna()].pivot_table(index="ciudad_entrega", columns="mes", values="dias_entrega", aggfunc="mean")
        hm.columns = mes_lbls(hm.columns)
        fig = px.imshow(hm, aspect="auto", text_auto=".1f", color_continuous_scale=[[0, "#13202b"], [1, NARANJA]])
        fig.update_coloraxes(showscale=False)
        mostrar(estilo(fig, 280, "Días de entrega por ciudad y mes"))
    with b:
        mot = P["motivo_devolucion"].value_counts().sort_values().reset_index()
        mot.columns = ["motivo", "pedidos"]
        if mot.empty:
            vacio("Sin devoluciones con los filtros actuales.")
        else:
            mostrar(fig_barras_h(mot, "pedidos", "motivo", "Motivos de devolución", 280, color=NARANJA, texto=mot["pedidos"]))


# ───────────────────────────── 6 · Clientes (RFM) ─────────────────────────────
def pagina_clientes():
    st.title("Clientes por comportamiento")
    st.markdown('<div class="pregunta">El segmento actual no distingue a quién cuidar. La segmentación por <b>recencia, frecuencia y valor (margen)</b> sí.</div>',
                unsafe_allow_html=True)
    st.caption(descripcion_filtros())
    if V.empty:
        return vacio()
    fin = pd.Timestamp(m1 + "-01") + pd.offsets.MonthEnd(0)
    c_ = V.groupby("id_cliente").agg(ult=("fecha_venta", "max"), pri=("fecha_venta", "min"), F=("id_transaccion", "nunique"), M=("margen_bruto_cop", "sum"),
                                     venta=("venta_neta_cop", "sum"), desc=("valor_descuento_cop", "sum"), bruta=("venta_bruta_cop", "sum"))
    c_["R"] = (fin - c_["ult"]).dt.days
    q = lambda s, asc=True: pd.qcut(s.rank(method="first", ascending=asc), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    if len(c_) < 5:
        return vacio("Muy pocos clientes para segmentar.")
    c_["r"], c_["f"], c_["m"] = q(c_["R"], asc=False), q(c_["F"]), q(c_["M"])
    c_["ciclo"] = ((c_["ult"] - c_["pri"]).dt.days / (c_["F"] - 1).replace(0, np.nan)).fillna(60)
    c_["riesgo"] = c_["R"] > 2 * c_["ciclo"]                       # lleva más del doble de su ciclo habitual sin comprar
    c_["seg"] = np.select(
        [(c_.m >= 3) & c_.riesgo, (c_.r >= 4) & (c_.f >= 4) & (c_.m >= 4), (c_.f >= 3) & (c_.m >= 3) & (c_.r >= 3), (c_.r >= 4) & (c_.f <= 2), (c_.r <= 2) & (c_.m <= 2)],
        ["En riesgo (valiosos)", "Campeones", "Leales", "Recientes", "Hibernando"], "Potenciales")
    c_ = c_.join(dim_cliente.set_index("id_cliente")[["segmento_cliente", "ciudad_residencia"]])
    ORD = ["Campeones", "Leales", "Potenciales", "Recientes", "En riesgo (valiosos)", "Hibernando"]
    COL = {"Campeones": LIMA, "Leales": "#8bd13b", "Potenciales": CELESTE, "Recientes": VIOLETA, "En riesgo (valiosos)": NARANJA, "Hibernando": GRIS}

    g = c_.groupby("seg").agg(clientes=("F", "size"), margen=("M", "sum"), mpc=("M", "mean"), F=("F", "mean"), R=("R", "mean")).reindex(ORD).dropna()
    c = FilaKPI(4)
    top = g.loc[["Campeones", "Leales"]].sum() if {"Campeones", "Leales"} <= set(g.index) else None
    kpi(c[0], "Clientes que compraron", n(len(c_)), icono="●")
    kpi(c[1], "% del margen de Campeones y Leales", pct(top["margen"] / c_["M"].sum() * 100, 0) if top is not None else "—",
        f"Con el {pct(top['clientes'] / len(c_) * 100, 0) if top is not None else '—'} de los clientes", icono="★")
    kpi(c[2], "Clientes valiosos en riesgo", n(g.loc["En riesgo (valiosos)", "clientes"]) if "En riesgo (valiosos)" in g.index else "0", icono="!")
    kpi(c[3], "Margen bruto promedio por cliente", millones(c_["M"].mean(), 1), icono="$")

    a, b, c3 = st.columns(3, gap="small")
    with a:
        fig = px.bar(g.reset_index(), x="seg", y="clientes", color="seg", color_discrete_map=COL, text="clientes")
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        mostrar(estilo(fig, 290, "Clientes por segmento RFM"))
    with b:
        fig = px.bar(g.reset_index(), x="seg", y=g["mpc"].values / 1e6, color="seg", color_discrete_map=COL, text=(g["mpc"] / 1e6).map(lambda v: n(v, 2)).values)
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        mostrar(estilo(fig, 290, "Margen bruto por cliente (COP M)"))
    with c3:
        ct = pd.crosstab(c_["segmento_cliente"], c_["seg"], normalize="index").reindex(columns=[o for o in ORD if o in c_["seg"].unique()]) * 100
        ct = ct.reindex(["Premium", "Frecuente", "Ocasional"])
        fig = px.imshow(ct, aspect="auto", text_auto=".0f", color_continuous_scale=ESCALA_CALOR)
        fig.update_coloraxes(showscale=False)
        fig.update_xaxes(tickangle=-25, tickfont=dict(size=9))
        mostrar(estilo(fig, 290, "Segmento actual vs. RFM (% de cada fila)"))

    st.subheader("Clientes valiosos en riesgo")
    st.caption("Clientes con margen alto que llevan más del doble de su ciclo habitual de compra sin volver: prioridad para contactar.")
    r = c_[c_["seg"] == "En riesgo (valiosos)"].sort_values("M", ascending=False)
    tienda_pr = V[~V["es_online"]].groupby("id_cliente")["id_sede"].agg(lambda s: s.value_counts().index[0])
    r = r.join(tienda_pr.rename("tienda_principal"))
    r["ciclo"] = r["ciclo"].round(0)
    r = r.reset_index()[["id_cliente", "segmento_cliente", "ciudad_residencia", "tienda_principal", "R", "ciclo", "F", "M"]]
    r["M"] = r["M"] / 1e6
    tabla(r.rename(columns={"id_cliente": "Cliente", "segmento_cliente": "Segmento actual", "ciudad_residencia": "Ciudad", "tienda_principal": "Tienda principal",
                            "R": "Días sin comprar", "ciclo": "Ciclo habitual (días)", "F": "Compras", "M": "Margen (COP M)"}).round(2).head(100), height=320)



# ───────────────────────────── 7 · Predicciones ─────────────────────────────
def pagina_predicciones():
    st.title("Predicciones para el próximo trimestre")
    st.markdown('<div class="pregunta">¿Cuánto venderemos, <b>qué tiendas cumplirán su meta</b> y dónde nos quedaremos sin stock?</div>', unsafe_allow_html=True)
    if MOD is None:
        return vacio("No encuentro los resultados de los modelos. Ejecuta la sección 9 del notebook para generarlos en `modelo_nova/`.")
    mt, pv, pt, bt, rq = MOD["meta"], MOD["ventas"], MOD["tiendas"], MOD["backtest"], MOD["quiebres"]
    fut = pv[pv["tipo"] == "pronóstico"]
    meses_f = fut["mes"].tolist()
    st.caption(f"Pronóstico {mes_corto(meses_f[0])}–{mes_corto(meses_f[-1])} {meses_f[-1][:4]} · entrenado con 2025 · "
               "los filtros de la barra lateral no aplican a esta página")

    pt_t = pt[pt["id_sede"].isin(TIENDAS_SEL)]
    p1 = pt_t[pt_t["mes"] == meses_f[0]]
    c = FilaKPI(5)
    kpi(c[0], f"Venta total pronosticada {mes_corto(meses_f[0])}–{mes_corto(meses_f[-1])}", millones(fut["pronostico_M"].sum() * 1e6),
        "Suma del pronóstico mensual (todas las ventas efectivas).", icono="$")
    kpi(c[1], "Error del modelo de ventas", f"{n(mt['ventas_total']['mape_jul_sep'], 1)} %",
        "Error porcentual medio mensual al pronosticar jul–sep entrenando con ene–jun.", icono="◎")
    kpi(c[2], f"Tiendas con > 50 % de prob. de cumplir ({mes_corto(meses_f[0])})", f"{int((p1['prob_meta_recalibrada'] > .5).sum())} de {len(p1)}",
        "Contra la meta recalibrada (venta 2025 ÷ 12 × 1,08 × índice estacional).", icono="🏆")
    kpi(c[3], "Productos-sede con riesgo alto de quiebre", n((rq["prob_quiebre"] >= .5).sum()), f"Probabilidad ≥ 50 % en {mes_corto(rq['mes_pronostico'].iloc[0])}.", icono="!")
    kpi(c[4], "Quiebres anticipados en la prueba", f"{mt['quiebres']['detectados_en_top100']} de {mt['quiebres']['quiebres_oct_dic']}",
        "Quiebres reales de oct–dic que estaban entre los 100 registros de mayor riesgo (de 3.120).", icono="▤")

    # ── 1. ventas totales ──
    st.subheader("Ventas totales")
    a, b = st.columns([2.2, 1], gap="small")
    with a:
        fig = go.Figure()
        r_ = pv[pv["tipo"] == "real"]
        b_ = pv[pv["tipo"] == "backtest"]
        fig.add_scatter(x=pd.to_datetime(fut["mes"] + "-01"), y=fut["p90_M"], mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip")
        fig.add_scatter(x=pd.to_datetime(fut["mes"] + "-01"), y=fut["p10_M"], mode="lines", line=dict(width=0), fill="tonexty",
                        fillcolor="rgba(255,138,61,.18)", name="Rango 80 %", hoverinfo="skip")
        lbl = lambda d: pd.to_datetime(d["mes"] + "-01")
        fig.add_bar(x=lbl(r_), y=r_["pronostico_M"], name="Real 2025", marker_color=LIMA, opacity=.9, hovertemplate="%{x}: $%{y:,.0f} M<extra>Real</extra>")
        fig.add_scatter(x=lbl(b_), y=b_["pronostico_M"], name="Backtest", mode="lines+markers", line=dict(color="#dfe4e7", dash="dot", width=2),
                        hovertemplate="%{x}: $%{y:,.0f} M<extra>Backtest</extra>")
        fig.add_scatter(x=lbl(fut), y=fut["pronostico_M"], name="Pronóstico", mode="lines+markers", line=dict(color=NARANJA, width=3), marker=dict(size=8),
                        hovertemplate="%{x}: $%{y:,.0f} M<extra>Pronóstico</extra>")
        todos = pd.to_datetime(pd.concat([pv["mes"]]).drop_duplicates().sort_values() + "-01")
        fig.update_xaxes(tickvals=todos, ticktext=[f"{ABR_MES[d.month - 1]} {str(d.year)[2:]}" for d in todos])
        fig.update_layout(separators=",.")
        mostrar(estilo(fig, 330, "Venta neta mensual: real, backtest y pronóstico (COP M)", leyenda_abajo=True))
    with b:
        v = mt["ventas_total"]
        st.markdown('<div class="panel" style="height:340px"><div class="panel-t">Cómo se calcula</div>'
                    '<div class="panel-s">SARIMA(1,1,1)(0,1,1)₇ sobre la venta diaria</div>'
                    f'<div class="sig"><div class="sig-i">✓</div><div><div class="sig-a">Fuera del pico</div><div class="sig-d">Error de <b>{n(v["mape_jul_sep"], 1)} %</b> al pronosticar jul–sep</div></div></div>'
                    f'<div class="sig"><div class="sig-i">!</div><div><div class="sig-a">Pico de fin de año</div><div class="sig-d">Sin la variable de temporada fallaba <b>{n(v["mape_oct_dic_sin_variable_pico"], 0)} %</b>; nov–dic venden <b>+{n(v["efecto_pico_pct"], 0)} %</b></div></div></div>'
                    '<div class="sig"><div class="sig-i">i</div><div><div class="sig-a">Límite</div><div class="sig-d">Un solo año de historia: el pico se modela como variable, no se aprende</div></div></div>'
                    '</div>', unsafe_allow_html=True)

    # ── 2. metas por tienda ──
    st.subheader("Probabilidad de cumplir la meta por tienda")
    a, b = st.columns([1.3, 1], gap="small")
    with a:
        mes_sel = st.radio("Mes", meses_f, horizontal=True, format_func=lambda m: f"{mes_corto(m)} {m[:4]}", label_visibility="collapsed")
        d = pt_t[pt_t["mes"] == mes_sel].copy()
        d["tienda"] = d["id_sede"].map(NOMBRE_TIENDA)
        d["prob"] = d["prob_meta_recalibrada"] * 100
        d = d.sort_values("prob")
        fig = fig_barras_h(d, "prob", "tienda", f"Probabilidad de cumplir la meta recalibrada · {mes_corto(mes_sel)} (%)", 360,
                           texto=d["prob"].map(lambda v: f"{v:.0f}%"), linea=50, linea_txt="50 %")
        fig.update_xaxes(range=[0, 115], ticksuffix="%")
        fig.update_traces(customdata=np.c_[d["pronostico_M"], d["meta_recalibrada_M"], d["p10_M"], d["p90_M"]],
                          hovertemplate="%{y}<br>Probabilidad: %{x:.0f}%<br>Pronóstico: $%{customdata[0]:,.1f} M (%{customdata[2]:,.1f}–%{customdata[3]:,.1f})<br>Meta: $%{customdata[1]:,.1f} M<extra></extra>")
        mostrar(fig)
    with b:
        t = d.sort_values("prob", ascending=False)[["tienda", "pronostico_M", "meta_recalibrada_M", "prob", "prob_meta_original"]].copy()
        t["prob_meta_original"] = t["prob_meta_original"] * 100
        t["brecha_M"] = t["pronostico_M"] - t["meta_recalibrada_M"]
        tabla(t[["tienda", "pronostico_M", "meta_recalibrada_M", "brecha_M", "prob", "prob_meta_original"]].rename(columns={
            "tienda": "Tienda", "pronostico_M": "Pronóstico (M)", "meta_recalibrada_M": "Meta recal. (M)", "brecha_M": "Brecha (M)",
            "prob": "Prob. meta recal. %", "prob_meta_original": "Prob. meta original %"}).round(1), height=400)
    btt = bt[bt["id_sede"].isin(TIENDAS_SEL)]
    st.caption(f"Pronóstico por tienda con 500 simulaciones del SARIMA. Error en la prueba jul–sep: {n(mt['tiendas']['mape_tiendas_jul_sep'], 1)} % "
               "(las series por tienda son más ruidosas que el total, por eso se reporta como probabilidad y no como cifra exacta). "
               "Con la meta original, la probabilidad es 0 % en todas las tiendas.")

    # ── 3. quiebres ──
    st.subheader(f"Riesgo de quiebre de stock · {mes_corto(rq['mes_pronostico'].iloc[0])} {rq['mes_pronostico'].iloc[0][:4]}")
    q = mt["quiebres"]
    a, b = st.columns([1, 1.6], gap="small")
    with a:
        r_ = rq[rq["id_sede"].isin(TIENDAS_SEL + ["CD01"])]
        g = r_[r_["prob_quiebre"] >= .5].groupby("id_sede").size().reindex(TIENDAS_SEL + ["CD01"], fill_value=0).sort_values().reset_index(name="n")
        fig = fig_barras_h(g, "n", "id_sede", "Productos con riesgo ≥ 50 % por sede", 380, color=NARANJA, texto=g["n"])
        mostrar(fig)
    with b:
        umbral = st.slider("Probabilidad mínima", 0.1, 0.9, 0.5, 0.05, format="%.2f")
        t = r_[r_["prob_quiebre"] >= umbral].copy()
        t["prob_quiebre"] = t["prob_quiebre"] * 100
        tabla(t[["id_sede", "nombre_producto", "unidades_iniciales", "demanda_reciente", "cobertura_inicial", "prob_quiebre"]].rename(columns={
            "id_sede": "Sede", "nombre_producto": "Producto", "categoria": "Categoría", "unidades_iniciales": "Stock inicial",
            "demanda_reciente": "Venta/mes reciente", "cobertura_inicial": "Cobertura (meses)", "prob_quiebre": "Prob. quiebre %"}).round(1), height=330)
    st.caption(f"Regresión logística con lo que se sabe al inicio del mes: stock inicial, venta de los 2 meses previos, cobertura, rotación esperada y si hubo quiebre el mes anterior. "
               f"Validación entrenando ene–sep y probando oct–dic: AUC {n(q['auc_oct_dic'], 2)}; revisando solo los 100 registros de mayor riesgo "
               f"(3 % del total) se anticipaban {q['detectados_en_top100']} de {q['quiebres_oct_dic']} quiebres. El factor que más pesa es un stock inicial bajo.")

# ───────────────────────────── Navegación ─────────────────────────────
pg = st.navigation([
    st.Page(pagina_principal, title="Tablero principal", icon=":material/dashboard:", default=True),
    st.Page(pagina_bono, title="Carrera por el bono", icon=":material/emoji_events:", url_path="bono"),
    st.Page(pagina_rentabilidad, title="Rentabilidad y descuentos", icon=":material/percent:", url_path="rentabilidad"),
    st.Page(pagina_inventario, title="Inventario y capital", icon=":material/inventory_2:", url_path="inventario"),
    st.Page(pagina_online, title="Online en el pico", icon=":material/local_shipping:", url_path="online"),
    st.Page(pagina_clientes, title="Clientes (RFM)", icon=":material/groups:", url_path="clientes"),
    st.Page(pagina_predicciones, title="Predicciones", icon=":material/insights:", url_path="predicciones"),
])
pg.run()
