"""NOVA RETAIL · Tablero de inteligencia de negocio (Streamlit).

Lee el modelo en Parquet que genera NOVA_RETAIL_modelo_de_datos.ipynb (carpeta modelo_nova/).
Ejecutar:  streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import html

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
    .kpi {padding: 16px 18px; min-height: 124px; margin-bottom: 1rem; position: relative; overflow: hidden;}
    .kpi::after {content: ""; position: absolute; right: -40px; top: -40px; width: 120px; height: 120px; border-radius: 50%;
        background: radial-gradient(circle, rgba(197,245,66,.16), transparent 70%);}
    .kpi-t {color: var(--suave); font-size: .82rem; margin-bottom: .3rem; display: flex; align-items: center; gap: .5rem;}
    .kpi-ic {width: 26px; height: 26px; border-radius: 8px; display: inline-flex; align-items: center; justify-content: center; font-size: .8rem; font-weight: 700;
        background: linear-gradient(135deg, #d9ff6a, #7cc63a); color: #0b0c0d; box-shadow: 0 0 14px rgba(197,245,66,.35);}
    .kpi-v {font-size: 1.7rem; font-weight: 700; color: #fff; letter-spacing: -.02em; line-height: 1.15;}
    .kpi-d {margin-top: .5rem; font-size: .76rem; color: var(--suave); white-space: nowrap;}
    .kpi-d b {font-weight: 600;}
    .kpi-d.up b {color: var(--lima);} .kpi-d.down b {color: #ff6b6b;}
    .panel {padding: 18px 18px 8px; margin-bottom: 1rem;}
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
    .sig {display: flex; gap: .75rem; padding: .7rem 0; border-top: 1px solid var(--borde);}
    .sig-i {flex: 0 0 34px; height: 34px; border-radius: 50%; background: rgba(197,245,66,.12); color: var(--lima); display: flex; align-items: center; justify-content: center; font-weight: 700;}
    .sig-a {font-size: .72rem; letter-spacing: .06em; text-transform: uppercase; color: var(--lima); font-weight: 600;}
    .sig-d {font-size: .86rem; color: #dfe4e7; line-height: 1.35;}
    .chip {display: inline-block; background: #1d2226; border: 1px solid #2f363c; color: #dfe4e7; border-radius: 999px; padding: .2rem .65rem; font-size: .76rem; margin: 0 .35rem .5rem 0;}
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
        margin=dict(l=14, r=14, t=70 if titulo else 28, b=12),
        title=dict(text=titulo, x=0.02, xanchor="left", y=0.97, yanchor="top", font=dict(size=15, color=TXT)) if titulo else None,
        bargap=0.28,
        hoverlabel=dict(bgcolor="#2a2e32", bordercolor="#3a3f44", font=dict(color="#ffffff", size=12)),
        legend=dict(orientation="h", yanchor="top", y=-0.12, x=0, title=None, font=dict(color="#b7bfc5")) if leyenda_abajo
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
    fig.update_xaxes(title=None, gridcolor=BORDE, zeroline=False, linecolor=BORDE, tickfont=dict(color=TXT_SUAVE))
    fig.update_yaxes(title=None, gridcolor=BORDE, zeroline=False, linecolor=BORDE, tickfont=dict(color=TXT_SUAVE))
    return fig


def mostrar(fig):
    st.plotly_chart(fig, config={"displayModeBar": False})


def tabla(df, **kw):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:                      # Streamlit antiguo
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def kpi(col, titulo, valor, ayuda=None, delta=None, unidad="%", inverso=False, icono=None):
    """Tarjeta KPI. delta = variación del último mes del periodo vs. el mes anterior (inverso=True: bajar es bueno)."""
    pill = ""
    if delta is not None and not pd.isna(delta):
        sube = delta >= 0
        cls = "up" if (sube != inverso) else "down"
        pill = f'<div class="kpi-d {cls}"><b>{"↗" if sube else "↘"} {n(abs(delta), 1)}{unidad}</b> <span>vs mes anterior</span></div>'
    with col:
        st.markdown(f'<div class="kpi" title="{html.escape(ayuda or "")}"><div class="kpi-t">{f'<span class="kpi-ic">{icono}</span>' if icono else ""}{html.escape(titulo)}</div>'
                    f'<div class="kpi-v">{html.escape(str(valor))}</div>{pill}</div>', unsafe_allow_html=True)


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


fv = cargar("fact_ventas")
fi = cargar("fact_inventario")
fp = cargar("fact_pedidos")
dim_sede = cargar("dim_sede")

MESES_ALL = sorted(fv["mes"].unique())
MULTI_ANIO = len({m[:4] for m in MESES_ALL}) > 1
CIUDADES = sorted(fv["ciudad_analisis"].dropna().unique())
CATEGORIAS = sorted(fv["categoria"].unique())
CANALES = ["Tienda física", "Online"]

# ───────────────────────────── Filtros globales ─────────────────────────────
st.sidebar.markdown('<div class="side-label">FILTROS</div>', unsafe_allow_html=True)
m0, m1 = st.sidebar.select_slider("Periodo", options=MESES_ALL, value=(MESES_ALL[0], MESES_ALL[-1]), format_func=mes_corto)
ciudades = st.sidebar.multiselect("Ciudad", CIUDADES, default=CIUDADES,
                                  help="Para ventas online se usa la ciudad de entrega (= ciudad del cliente), no la sede CD01.")
canales = st.sidebar.multiselect("Canal", CANALES, default=CANALES)
cats = st.sidebar.multiselect("Categoría", CATEGORIAS, default=CATEGORIAS)
solo_ef = st.sidebar.toggle("Solo ventas efectivas", value=True,
                            help="Tiendas siempre cuentan. En online solo cuentan pedidos *Entregados* (se excluyen Cancelados y Devueltos).")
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


def descripcion_filtros():
    partes = [f"{mes_corto(m0)} – {mes_corto(m1)}",
              "todas las ciudades" if len(ciudades) == len(CIUDADES) else f"{len(ciudades)} de {len(CIUDADES)} ciudades",
              " + ".join(canales),
              "todas las categorías" if len(cats) == len(CATEGORIAS) else f"{len(cats)} de {len(CATEGORIAS)} categorías",
              "solo ventas efectivas" if solo_ef else "todas las ventas registradas"]
    return " · ".join(partes)


def cumplimiento_tiendas():
    """Venta neta física promedio mensual ÷ meta mensual, por tienda. No usa filtros de canal ni categoría."""
    t = fv[fv["mes"].between(m0, m1) & ~fv["es_online"] & fv["ciudad_analisis"].isin(ciudades)]
    g = t.groupby("id_sede")["venta_neta_cop"].sum().div(len(MESES_SEL)).rename("venta_prom_mensual_cop")
    d = dim_sede[dim_sede["es_tienda_fisica"]].set_index("id_sede")[["ciudad_sede", "zona", "meta_ventas_mensual_cop"]].join(g, how="inner")
    d["cumplimiento"] = d["venta_prom_mensual_cop"] / d["meta_ventas_mensual_cop"]
    d["tienda"] = d.index + " · " + d["ciudad_sede"] + " " + d["zona"]
    return d.sort_values("cumplimiento")


# ───────────────────────────── Páginas ─────────────────────────────
def pagina_resumen():
    st.title("Resumen ejecutivo")
    st.caption(descripcion_filtros())
    if V.empty:
        return vacio()

    ventas_n, margen = V["venta_neta_cop"].sum(), V["margen_bruto_cop"].sum()
    part = V.loc[V["es_online"], "venta_neta_cop"].sum() / ventas_n * 100
    ticket = ventas_n / V["id_transaccion"].nunique()
    ent, dev = (P["estado_pedido"] == "Entregado").sum(), (P["estado_pedido"] == "Devuelto").sum()
    tasa_dev = dev / ent * 100 if ent else np.nan
    dias = P["dias_entrega"].mean() if len(P) else np.nan

    # variación del último mes del periodo vs. el anterior
    mv = V.groupby("mes")["venta_neta_cop"].sum()
    mm = V.groupby("mes")["margen_bruto_cop"].sum()
    mtx = V.groupby("mes")["id_transaccion"].nunique()
    mo = V[V["es_online"]].groupby("mes")["venta_neta_cop"].sum().reindex(mv.index).fillna(0)
    d_dias = var_mensual(P.groupby("mes")["dias_entrega"].mean()) if len(P) else None
    ayuda_d = " Variación: último mes del periodo vs. el mes anterior."

    c = st.columns(6, gap="small")
    kpi(c[0], "Ventas netas", millones(ventas_n), "Ingresos después de descuentos (COP millones)." + ayuda_d, var_mensual(mv), icono="$")
    kpi(c[1], "Margen bruto", millones(margen), "Ventas netas − unidades × costo unitario." + ayuda_d, var_mensual(mm), icono="◆")
    kpi(c[2], "Margen %", pct(margen / ventas_n * 100), "Margen bruto ÷ ventas netas. Variación en puntos porcentuales.", pp_mensual(mm / mv * 100), "pp", icono="%")
    kpi(c[3], "Part. online", pct(part), "Ventas netas online ÷ ventas netas totales. Variación en puntos porcentuales.", pp_mensual(mo / mv * 100), "pp", icono="◎")
    kpi(c[4], "Ticket prom.", f"${n(ticket)}", "Ventas netas ÷ número de transacciones." + ayuda_d, var_mensual(mv / mtx), icono="▣")
    kpi(c[5], "Entrega (días)", n(dias, 1) if not np.isnan(dias) else "—",
        f"Promedio de días hasta la entrega (pedidos no cancelados). Tasa de devolución: {pct(tasa_dev)} (devueltos ÷ entregados)." + ayuda_d, d_dias, inverso=True, icono="➜")

    # señales para explorar (panel lateral)
    señales = []
    cu = cumplimiento_tiendas()
    if len(cu):
        peor, mejor = cu.iloc[0], cu.iloc[-1]
        señales.append(("$", "Comercial", f"Cumplimiento de meta entre <b>{pct(peor.cumplimiento * 100, 0)}</b> ({peor.tienda}) y <b>{pct(mejor.cumplimiento * 100, 0)}</b> ({mejor.tienda})."))
    cm = V.groupby("categoria").agg(v=("venta_neta_cop", "sum"), m=("margen_bruto_cop", "sum"))
    if len(cm):
        cm["p"] = cm.m / cm.v * 100
        señales.append(("%", "Comercial", f"Margen bruto por categoría entre <b>{pct(cm.p.min())}</b> ({cm.p.idxmin()}) y <b>{pct(cm.p.max())}</b> ({cm.p.idxmax()})."))
    if len(P) and P["dias_entrega"].notna().any():
        ec = P.groupby("ciudad_entrega")["dias_entrega"].mean()
        señales.append(("↗", "Experiencia online", f"Entrega más lenta en <b>{ec.idxmax()}</b> ({n(ec.max(), 1)} días) y más rápida en <b>{ec.idxmin()}</b> ({n(ec.min(), 1)} días)."))
    if len(I):
        ds = I.groupby("id_sede")["dias_sin_stock_estimados"].sum()
        if ds.max() > 0:
            señales.append(("▤", "Inventarios", f"Mayor número de días sin stock en <b>{ds.idxmax()}</b> ({n(ds.max())} días en el periodo)."))

    izq, der = st.columns([3.1, 1.05], gap="medium")
    with izq:
        a, b = st.columns([1.5, 1], gap="medium")
        with a:
            g = V.groupby(["mes", "canal_venta"], as_index=False)["venta_neta_cop"].sum()
            g["mes_lbl"] = g["mes"].map(mes_corto); g["M"] = g["venta_neta_cop"] / 1e6
            fig = px.bar(g, x="mes_lbl", y="M", color="canal_venta", color_discrete_map=COLOR_CANAL, category_orders={"mes_lbl": [mes_corto(m) for m in MESES_SEL]})
            fig.update_traces(marker_line_color=CARD, marker_line_width=1.5, hovertemplate="%{x}<br>%{fullData.name}: $%{y:,.0f} M<extra></extra>")
            mostrar(estilo(fig, 400, "Ventas netas por mes y canal (COP millones)"))
        with b:
            cat = V.groupby("categoria")["venta_neta_cop"].sum().sort_values(ascending=False)
            etq = [f"{k} · {v / cat.sum() * 100:.0f}%" for k, v in cat.items()]
            fig = go.Figure(go.Pie(labels=etq, values=cat.values / 1e6, hole=0.66, sort=False, direction="clockwise", textinfo="none",
                                   marker=dict(colors=VERDES[: len(cat)], line=dict(color=CARD, width=3)),
                                   hovertemplate="%{label}<br>$%{value:,.0f} M<extra></extra>"))
            fig.add_annotation(text=f"<b>{millones(cat.sum())}</b><br><span style='font-size:11px;color:{TXT_SUAVE}'>ventas netas</span>",
                               showarrow=False, font=dict(size=19, color="#ffffff"))
            estilo(fig, 400, "Ventas por categoría")
            fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.02, x=0.0, font=dict(size=11, color="#b7bfc5")), margin=dict(l=14, r=14, t=70, b=60))
            mostrar(fig)

        a, b = st.columns([1.5, 1], gap="medium")
        with a:
            x = [mes_corto(m) for m in mm.index]
            y = mm.values / 1e6
            kw = dict(x=x, y=y, mode="lines+markers", line=dict(color=LIMA, width=3, shape="spline"),
                      marker=dict(size=8, color=LIMA, line=dict(color=CARD, width=2)), fill="tozeroy",
                      hovertemplate="%{x}<br>Margen bruto: $%{y:,.0f} M<extra></extra>")
            try:
                trace = go.Scatter(**kw, fillgradient=dict(type="vertical", colorscale=[[0, "rgba(40,120,30,0.0)"], [0.6, "rgba(120,210,50,0.25)"], [1, "rgba(197,245,66,0.55)"]]))
            except (ValueError, TypeError):                  # plotly antiguo sin degradado
                trace = go.Scatter(**kw, fillcolor="rgba(197,245,66,0.14)")
            fig = go.Figure(trace)
            fig.update_yaxes(range=[0, y.max() * 1.18])
            mostrar(estilo(fig, 340, "Margen bruto estimado por mes (COP millones)"))
        with b:
            g = V.groupby(["ciudad_analisis", "canal_venta"], as_index=False)["venta_neta_cop"].sum()
            g["M"] = g["venta_neta_cop"] / 1e6
            orden = g.groupby("ciudad_analisis")["M"].sum().sort_values().index.tolist()
            fig = px.bar(g, y="ciudad_analisis", x="M", color="canal_venta", orientation="h", color_discrete_map=COLOR_CANAL, category_orders={"ciudad_analisis": orden})
            fig.update_traces(marker_line_color=CARD, marker_line_width=1.5, hovertemplate="%{y}<br>%{fullData.name}: $%{x:,.0f} M<extra></extra>")
            mostrar(estilo(fig, 340, "Ventas netas por ciudad (COP M)"))

    with der:
        cu_ = cumplimiento_tiendas()
        if len(cu_):
            meta_tot = (cu_["meta_ventas_mensual_cop"]).sum()
            real_tot = cu_["venta_prom_mensual_cop"].sum()
            val = real_tot / meta_tot * 100
            fig = go.Figure(go.Indicator(
                mode="gauge+number", value=val, number=dict(suffix="%", font=dict(size=34, color="#ffffff")),
                gauge=dict(shape="angular", axis=dict(range=[0, 100], visible=False), bar=dict(color=LIMA, thickness=0.32),
                           bgcolor="#23282c", borderwidth=0, steps=[dict(range=[0, 100], color="#1b1f22")],
                           threshold=dict(line=dict(color="#ffffff", width=2), thickness=0.4, value=100))))
            estilo(fig, 230, "Meta de ventas de tiendas")
            fig.update_layout(margin=dict(l=24, r=24, t=64, b=8))
            fig.add_annotation(text=f"${n(real_tot / 1e6)} M de ${n(meta_tot / 1e6)} M al mes", x=0.5, y=-0.02, showarrow=False,
                               font=dict(size=11, color=TXT_SUAVE), xref="paper", yref="paper")
            mostrar(fig)
        items = "".join(f'<div class="sig"><div class="sig-i">{ic}</div><div><div class="sig-a">{ar}</div><div class="sig-d">{tx}</div></div></div>' for ic, ar, tx in señales)
        st.markdown(f'<div class="panel hero"><div class="hero-badge">⚡ Insights</div><div class="panel-t">Señales para explorar</div>'
                    f'<div class="panel-s">Puntos de partida con los filtros actuales, no conclusiones.</div>{items}</div>', unsafe_allow_html=True)
        chips = [mes_corto(m0) + " – " + mes_corto(m1)] + ([] if len(ciudades) == len(CIUDADES) else ciudades) + canales + \
                ([] if len(cats) == len(CATEGORIAS) else cats) + (["Solo efectivas"] if solo_ef else ["Todas las ventas"])
        st.markdown('<div class="panel"><div class="panel-t">Filtros activos</div><div class="panel-s">Cámbialos en la barra lateral.</div>' +
                    "".join(f'<span class="chip">{html.escape(c_)}</span>' for c_ in chips) + "</div>", unsafe_allow_html=True)


def pagina_comercial():
    st.title("Desempeño comercial")
    st.caption(descripcion_filtros())
    if V.empty:
        return vacio()

    a, b = st.columns(2)
    with a:
        g = V.groupby("ciudad_analisis", as_index=False)["venta_neta_cop"].sum().sort_values("venta_neta_cop")
        g["M"] = g["venta_neta_cop"] / 1e6
        fig = px.bar(g, y="ciudad_analisis", x="M", orientation="h", text=g["M"].map(lambda v: n(v)))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 340, "Ventas netas por ciudad (COP millones)"))
    with b:
        g = V.groupby("id_sede", as_index=False)["venta_neta_cop"].sum().merge(dim_sede[["id_sede", "ciudad_sede", "zona"]], on="id_sede")
        g["tienda"] = np.where(g["id_sede"] == "CD01", "CD01 · Online", g["id_sede"] + " · " + g["ciudad_sede"] + " " + g["zona"])
        g = g.sort_values("venta_neta_cop"); g["M"] = g["venta_neta_cop"] / 1e6
        fig = px.bar(g, y="tienda", x="M", orientation="h", text=g["M"].map(lambda v: n(v)))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 340, "Ventas netas por sede (COP millones)"))

    st.subheader("Cumplimiento de meta por tienda")
    st.caption("Venta neta física promedio mensual ÷ meta mensual. Usa periodo y ciudad; no aplica los filtros de canal ni categoría.")
    cu = cumplimiento_tiendas()
    if cu.empty:
        vacio()
    else:
        if cu["cumplimiento"].max() < 1:
            st.warning(f"Ninguna tienda alcanza su meta: el mejor cumplimiento es {pct(cu['cumplimiento'].max() * 100, 0)}. "
                       "Antes de concluir que el desempeño es bajo conviene validar cómo se definió la meta.")
        c1, c2 = st.columns([2, 3])
        with c1:
            fig = px.bar(cu, y="tienda", x=cu["cumplimiento"] * 100, orientation="h", text=(cu["cumplimiento"] * 100).map(lambda v: f"{v:.0f}%"))
            fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
            fig.add_vline(x=100, line_dash="dash", line_color=GRIS, annotation_text="meta", annotation_position="top")
            fig.update_xaxes(range=[0, max(115, cu["cumplimiento"].max() * 100 * 1.15)])
            mostrar(estilo(fig, 400, "Cumplimiento promedio (%)"))
        with c2:
            t = fv[fv["mes"].between(m0, m1) & ~fv["es_online"] & fv["id_sede"].isin(cu.index)]
            hm = t.pivot_table(index="id_sede", columns="mes", values="venta_neta_cop", aggfunc="sum").reindex(cu.index)
            hm = hm.div(cu["meta_ventas_mensual_cop"], axis=0)
            hm.index = cu["tienda"]; hm.columns = [mes_corto(m) for m in hm.columns]
            fig = px.imshow(hm, aspect="auto", text_auto=".0%", color_continuous_scale=ESCALA_CALOR, zmin=0)
            fig.update_coloraxes(showscale=False)
            mostrar(estilo(fig, 400, "Cumplimiento por tienda y mes"))

    st.subheader("Categorías y productos")
    a, b = st.columns(2)
    with a:
        g = V.groupby("categoria").agg(venta=("venta_neta_cop", "sum"), margen=("margen_bruto_cop", "sum")).reset_index()
        g["margen_pct"] = g["margen"] / g["venta"] * 100
        g = g.sort_values("margen")
        fig = px.bar(g, y="categoria", x=g["margen"] / 1e6, orientation="h", text=g["margen_pct"].map(lambda v: f"{v:.0f}% margen"))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 340, "Margen bruto estimado por categoría (COP millones)"))
    with b:
        g = V.groupby(["nombre_producto", "categoria"], as_index=False)["margen_bruto_cop"].sum().nlargest(10, "margen_bruto_cop").sort_values("margen_bruto_cop")
        fig = px.bar(g, y="nombre_producto", x=g["margen_bruto_cop"] / 1e6, orientation="h", color="categoria")
        fig.update_traces(hovertemplate="%{y}<br>$%{x:,.1f} M<extra></extra>")
        mostrar(estilo(fig, 340, "Top 10 productos por margen bruto (COP millones)"))

    st.subheader("Descuentos")
    d = V.groupby("descuento_pct").agg(lineas=("id_linea_venta", "count"), unidades_prom=("unidades", "mean"),
                                       margen=("margen_bruto_cop", "sum"), venta=("venta_neta_cop", "sum")).reset_index()
    d["margen_pct"] = d["margen"] / d["venta"] * 100
    d["tramo"] = (d["descuento_pct"] * 100).round().astype(int).astype(str) + "%"
    a, b = st.columns(2)
    with a:
        fig = px.bar(d, x="tramo", y="unidades_prom", text=d["unidades_prom"].map(lambda v: n(v, 1)))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Unidades promedio por línea según descuento"))
    with b:
        fig = px.bar(d, x="tramo", y="margen_pct", text=d["margen_pct"].map(lambda v: f"{v:.0f}%"))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Margen bruto % según descuento"))


def pagina_omnicanal():
    st.title("Omnicanalidad")
    st.caption(descripcion_filtros())
    if len(canales) < 2:
        return vacio("Selecciona ambos canales (Tienda física y Online) para comparar y ver cómo se complementan.")
    if V.empty:
        return vacio()

    a, b = st.columns(2)
    with a:
        g = V.pivot_table(index="mes", columns="es_online", values="venta_neta_cop", aggfunc="sum").fillna(0)
        g.columns = ["tienda" if not c else "online" for c in g.columns]
        g["part"] = g.get("online", 0) / g.sum(axis=1) * 100
        g["lbl"] = [mes_corto(m) for m in g.index]
        fig = px.line(g, x="lbl", y="part", markers=True)
        fig.update_traces(line_color=CELESTE, line_width=3, marker=dict(size=8, line=dict(color=CARD, width=2)), hovertemplate="%{x}: %{y:.1f}%<extra></extra>")
        fig.update_yaxes(range=[0, max(g["part"].max() * 1.3, 1)], ticksuffix="%")
        mostrar(estilo(fig, 340, "Participación online en las ventas netas (%)"))
    with b:
        g = V.groupby(["categoria", "es_online"])["venta_neta_cop"].sum().unstack(fill_value=0)
        g["part"] = g.get(True, 0) / g.sum(axis=1) * 100
        g = g.sort_values("part").reset_index()
        fig = px.bar(g, y="categoria", x="part", orientation="h", text=g["part"].map(lambda v: f"{v:.1f}%"))
        fig.update_traces(marker_color=CELESTE, textposition="outside", cliponaxis=False)
        fig.update_xaxes(ticksuffix="%", range=[0, g["part"].max() * 1.25])
        mostrar(estilo(fig, 340, "Participación online por categoría (%)"))

    st.subheader("Cómo compran los clientes entre canales")
    tx = V.drop_duplicates("id_transaccion")
    por_cli = pd.DataFrame({
        "tx_tienda": tx[~tx["es_online"]].groupby("id_cliente").size(),
        "tx_online": tx[tx["es_online"]].groupby("id_cliente").size(),
        "venta": V.groupby("id_cliente")["venta_neta_cop"].sum(),
    }).fillna(0)
    por_cli["tipo"] = np.select([(por_cli.tx_tienda > 0) & (por_cli.tx_online > 0), por_cli.tx_online > 0], ["Omnicanal", "Solo online"], "Solo tienda")
    tp = por_cli.groupby("tipo").agg(clientes=("venta", "size"), venta_total=("venta", "sum"), venta_por_cliente=("venta", "mean"),
                                    transacciones=("tx_tienda", "sum"), tx_online=("tx_online", "sum"))
    tp["transacciones"] = tp["transacciones"] + tp["tx_online"]
    tp["tx_por_cliente"] = tp["transacciones"] / tp["clientes"]
    tp = tp.reindex([t for t in ["Solo tienda", "Solo online", "Omnicanal"] if t in tp.index])
    a, b, c = st.columns(3)
    for col, campo, ttl, fmt in [(a, "clientes", "Clientes", lambda v: n(v)), (b, "venta_por_cliente", "Venta neta por cliente (COP M)", lambda v: n(v / 1e6, 1)),
                                 (c, "tx_por_cliente", "Transacciones por cliente", lambda v: n(v, 1))]:
        with col:
            fig = px.bar(tp.reset_index(), x="tipo", y=campo, text=tp[campo].map(fmt).values)
            fig.update_traces(marker_color=[{"Solo tienda": LIMA, "Solo online": CELESTE, "Omnicanal": VIOLETA}[t] for t in tp.index], textposition="outside", cliponaxis=False)
            fig.update_yaxes(range=[0, tp[campo].max() * 1.18])
            mostrar(estilo(fig, 300, ttl))

    st.subheader("Canal preferido declarado vs. canal real")
    t = V.assign(online=V["venta_neta_cop"].where(V["es_online"], 0)).groupby("canal_preferido")[["online", "venta_neta_cop"]].sum()
    g = t["online"] / t["venta_neta_cop"] * 100
    g = g.rename("share").reset_index().sort_values("share")
    fig = px.bar(g, y="canal_preferido", x="share", orientation="h", text=g["share"].map(lambda v: f"{v:.1f}%"))
    fig.update_traces(marker_color=CELESTE, textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, max(g["share"].max() * 1.3, 1)], ticksuffix="%")
    mostrar(estilo(fig, 260, "% de las ventas netas que se hace online, según la preferencia declarada del cliente"))

    a, b = st.columns(2)
    for col, canal in ((a, "Tienda física"), (b, "Online")):
        d = V[V["canal_venta"] == canal]
        with col:
            st.markdown(
                f'<div class="panel"><div class="panel-t">{canal}</div><div class="panel-s">Resumen del canal con los filtros actuales</div>'
                f'<div class="sig"><div><div class="sig-a">Ticket promedio</div><div class="sig-d"><b>${n(d["venta_neta_cop"].sum() / d["id_transaccion"].nunique())}</b></div></div></div>'
                f'<div class="sig"><div><div class="sig-a">Margen bruto</div><div class="sig-d"><b>{pct(d["margen_bruto_cop"].sum() / d["venta_neta_cop"].sum() * 100)}</b></div></div></div>'
                f'<div class="sig"><div><div class="sig-a">Descuento promedio</div><div class="sig-d"><b>{pct(d["descuento_pct"].mean() * 100)}</b></div></div></div></div>',
                unsafe_allow_html=True)


def pagina_inventarios():
    st.title("Inventarios y disponibilidad")
    st.caption(descripcion_filtros() + " · CD01 (centro de distribución) se incluye cuando el canal Online está seleccionado.")
    if I.empty:
        return vacio()

    ultimo = I["mes"].max()
    snap = I[I["mes"] == ultimo]
    c = st.columns(4)
    kpi(c[0], "Días sin stock (suma)", n(I["dias_sin_stock_estimados"].sum()), "Suma de días sin disponibilidad estimados en todos los registros producto-sede-mes.", icono="▤")
    kpi(c[1], "Registros con quiebre", pct(I["hubo_quiebre"].mean() * 100, 2), "% de registros producto-sede-mes con al menos un día sin stock.", icono="!")
    kpi(c[2], f"Valor inventario ({mes_corto(ultimo)})", millones(snap["valor_inventario_final_cop"].sum()), "Unidades finales × costo unitario al cierre del último mes del periodo.", icono="$")
    kpi(c[3], "Cobertura mediana (meses)", n(I["cobertura_meses"].median(), 1), "Unidades finales ÷ unidades vendidas del mes (mediana).", icono="◷")

    a, b = st.columns(2)
    with a:
        g = I.groupby("id_sede", as_index=False)["dias_sin_stock_estimados"].sum().sort_values("dias_sin_stock_estimados")
        fig = px.bar(g, y="id_sede", x="dias_sin_stock_estimados", orientation="h", text="dias_sin_stock_estimados")
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 380, "Días sin stock por sede"))
    with b:
        g = I.groupby("mes", as_index=False)["dias_sin_stock_estimados"].sum()
        g["lbl"] = g["mes"].map(mes_corto)
        fig = px.bar(g, x="lbl", y="dias_sin_stock_estimados", category_orders={"lbl": [mes_corto(m) for m in MESES_SEL]})
        fig.update_traces(marker_color=NARANJA)
        mostrar(estilo(fig, 380, "Días sin stock por mes"))

    st.subheader("Disponibilidad y ventas")
    prod_q = I.groupby(["id_producto", "nombre_producto", "categoria", "rotacion_esperada"], as_index=False).agg(
        dias_sin_stock=("dias_sin_stock_estimados", "sum"), unidades_vendidas=("unidades_vendidas_mes", "sum"))
    a, b = st.columns([3, 2])
    with a:
        fig = px.scatter(prod_q, x="dias_sin_stock", y="unidades_vendidas", color="rotacion_esperada", hover_name="nombre_producto",
                         color_discrete_map=COLOR_ROT, category_orders={"rotacion_esperada": ["Alta", "Media", "Baja"]})
        fig.update_traces(marker=dict(size=9, line=dict(color=CARD, width=1.2)))
        fig.update_xaxes(title="Días sin stock en el periodo"); fig.update_yaxes(title="Unidades vendidas")
        mostrar(estilo(fig, 400, "Un punto por producto: días sin stock vs. unidades vendidas", leyenda_abajo=True))
    with b:
        r = I.groupby("rotacion_esperada").agg(reg=("hubo_quiebre", "size"), q=("hubo_quiebre", "sum"), dias=("dias_sin_stock_estimados", "sum")).reindex(["Alta", "Media", "Baja"]).dropna()
        r["pct"] = r["q"] / r["reg"] * 100
        fig = px.bar(r.reset_index(), x="rotacion_esperada", y="pct", color="rotacion_esperada", color_discrete_map=COLOR_ROT, text=r["pct"].map(lambda v: f"{v:.2f}%").values)
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(showlegend=False)
        fig.update_yaxes(range=[0, max(r["pct"].max() * 1.3, 0.1)], ticksuffix="%")
        mostrar(estilo(fig, 400, "Registros con quiebre según rotación esperada"))
        if len(prod_q) > 2 and prod_q["dias_sin_stock"].std() > 0:
            st.caption(f"Correlación días sin stock ↔ unidades vendidas (por producto): {n(prod_q['dias_sin_stock'].corr(prod_q['unidades_vendidas']), 2)}")

    st.subheader("Señales de baja rotación o exceso de inventario")
    st.caption("Cobertura = stock promedio mensual ÷ unidades vendidas por mes. Una cobertura alta indica más meses de venta inmovilizados en inventario.")
    mp = I.groupby(["mes", "id_producto", "nombre_producto", "categoria", "rotacion_esperada", "costo_unitario_cop"], as_index=False).agg(
        stock=("unidades_finales", "sum"), vend=("unidades_vendidas_mes", "sum"))
    pr = mp.groupby(["id_producto", "nombre_producto", "categoria", "rotacion_esperada", "costo_unitario_cop"], as_index=False).agg(
        stock_prom=("stock", "mean"), vend_mes=("vend", "mean"))
    pr = pr[pr["vend_mes"] > 0].copy()
    pr["cobertura_meses"] = pr["stock_prom"] / pr["vend_mes"]
    pr["valor_stock_prom_cop"] = pr["stock_prom"] * pr["costo_unitario_cop"]
    top = pr.nlargest(15, "cobertura_meses").sort_values("cobertura_meses")
    a, b = st.columns(2)
    with a:
        fig = px.bar(top, y="nombre_producto", x="cobertura_meses", orientation="h", color="rotacion_esperada",
                     color_discrete_map=COLOR_ROT)
        fig.update_traces(hovertemplate="%{y}<br>%{x:.1f} meses<extra></extra>")
        mostrar(estilo(fig, 460, "15 productos con mayor cobertura (meses)"))
    with b:
        t = top.sort_values("cobertura_meses", ascending=False)[["nombre_producto", "rotacion_esperada", "cobertura_meses", "stock_prom", "valor_stock_prom_cop"]].copy()
        t["valor_stock_prom_cop"] = t["valor_stock_prom_cop"] / 1e6
        t = t.rename(columns={"nombre_producto": "Producto", "rotacion_esperada": "Rotación", "cobertura_meses": "Cobertura (meses)",
                              "stock_prom": "Stock prom. (und)", "valor_stock_prom_cop": "Valor stock (COP M)"})
        tabla(t.round(1), height=460)


def pagina_clientes():
    st.title("Clientes")
    st.caption(descripcion_filtros())
    if V.empty:
        return vacio()

    cli = V.groupby("id_cliente").agg(venta=("venta_neta_cop", "sum"), tx=("id_transaccion", "nunique"),
                                      segmento=("segmento_cliente", "first"), edad=("rango_edad", "first"), ciudad=("ciudad_residencia", "first"))
    omni = V.drop_duplicates("id_transaccion").groupby("id_cliente")["es_online"].agg(["min", "max"])
    pct_omni = ((omni["min"] == False) & (omni["max"] == True)).mean() * 100          # compran en ambos canales
    c = st.columns(4)
    kpi(c[0], "Clientes con compras", n(len(cli)), icono="●")
    kpi(c[1], "Venta neta por cliente", millones(cli["venta"].mean(), 1), icono="$")
    kpi(c[2], "Transacciones por cliente", n(cli["tx"].mean(), 1), icono="⇄")
    kpi(c[3], "Clientes omnicanal", pct(pct_omni, 0), "Compraron en tienda física y online dentro de los filtros.", icono="◎")

    SEG = ["Premium", "Frecuente", "Ocasional"]
    seg = cli.groupby("segmento").agg(clientes=("venta", "size"), venta=("venta", "sum"), vpc=("venta", "mean"), tx=("tx", "mean")).reindex(SEG).dropna()
    a, b, c3 = st.columns(3)
    with a:
        fig = px.bar(seg.reset_index(), x="segmento", y="clientes", text="clientes")
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Clientes por segmento"))
    with b:
        fig = px.bar(seg.reset_index(), x="segmento", y=seg["venta"] / 1e6, text=(seg["venta"] / 1e6).map(lambda v: n(v)).values)
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Ventas netas por segmento (COP M)"))
    with c3:
        fig = px.bar(seg.reset_index(), x="segmento", y=seg["vpc"] / 1e6, text=(seg["vpc"] / 1e6).map(lambda v: n(v, 1)).values)
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Venta neta por cliente (COP M)"))

    a, b = st.columns(2)
    with a:
        g = V.groupby(["rango_edad", "canal_venta"])["venta_neta_cop"].sum().reset_index()
        g["share"] = g["venta_neta_cop"] / g.groupby("rango_edad")["venta_neta_cop"].transform("sum") * 100
        fig = px.bar(g, x="rango_edad", y="share", color="canal_venta", color_discrete_map=COLOR_CANAL, category_orders={"rango_edad": sorted(g["rango_edad"].unique())})
        fig.update_traces(marker_line_color=CARD, marker_line_width=1.5, hovertemplate="%{x}: %{y:.1f}%<extra></extra>")
        fig.update_yaxes(ticksuffix="%")
        mostrar(estilo(fig, 340, "Mezcla de canal por rango de edad (% de ventas netas)"))
    with b:
        g = cli.groupby("ciudad").agg(clientes=("venta", "size"), vpc=("venta", "mean")).sort_values("clientes").reset_index()
        fig = px.bar(g, y="ciudad", x="clientes", orientation="h", text="clientes")
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 340, "Clientes con compras por ciudad de residencia"))

    f = cli["tx"].clip(upper=15).value_counts().sort_index().reset_index()
    f.columns = ["tx", "clientes"]
    f["lbl"] = f["tx"].astype(int).astype(str).where(f["tx"] < 15, "15+")
    fig = px.bar(f, x="lbl", y="clientes", category_orders={"lbl": f["lbl"].tolist()})
    fig.update_traces(marker_color=LIMA)
    mostrar(estilo(fig, 300, "Distribución de clientes según número de transacciones en el periodo"))


def pagina_experiencia():
    st.title("Experiencia online")
    st.caption(descripcion_filtros() + " · usa periodo, ciudad y categoría.")
    if "Online" not in canales:
        return vacio("Selecciona el canal Online para ver entregas, cancelaciones y devoluciones.")
    if P.empty:
        return vacio()

    tot = len(P)
    est = P["estado_pedido"].value_counts()
    ent_ok = P[P["dias_entrega"].notna()]
    c = st.columns(5)
    kpi(c[0], "Pedidos", n(tot), icono="▣")
    kpi(c[1], "Cancelados", pct(est.get("Cancelado", 0) / tot * 100), icono="✕")
    kpi(c[2], "Devueltos", pct(est.get("Devuelto", 0) / tot * 100), "% sobre el total de pedidos.", icono="↺")
    kpi(c[3], "Días de entrega", n(ent_ok["dias_entrega"].mean(), 1) if len(ent_ok) else "—", icono="➜")
    kpi(c[4], "Entregas > 5 días", pct((ent_ok["dias_entrega"] > 5).mean() * 100) if len(ent_ok) else "—", "Umbral de 5 días solo como referencia de lectura.", icono="⏱")

    a, b = st.columns(2)
    with a:
        g = ent_ok.groupby("ciudad_entrega").agg(dias=("dias_entrega", "mean"), pedidos=("id_pedido", "count")).sort_values("dias").reset_index()
        fig = px.bar(g, y="ciudad_entrega", x="dias", orientation="h", text=g["dias"].map(lambda v: n(v, 1)))
        fig.update_traces(marker_color=LIMA, textposition="outside", cliponaxis=False,
                          hovertemplate="%{y}: %{x:.2f} días<extra></extra>")
        mostrar(estilo(fig, 340, "Días promedio de entrega por ciudad"))
    with b:
        h = ent_ok["dias_entrega"].astype(int).value_counts().sort_index().reset_index()
        h.columns = ["dias", "pedidos"]
        fig = px.bar(h, x="dias", y="pedidos")
        fig.update_traces(marker_color=LIMA)
        fig.update_xaxes(dtick=1)
        mostrar(estilo(fig, 340, "Distribución de días de entrega (nº de pedidos)"))

    a, b = st.columns(2)
    with a:
        hm = ent_ok.pivot_table(index="ciudad_entrega", columns="mes", values="dias_entrega", aggfunc="mean")
        hm.columns = [mes_corto(m) for m in hm.columns]
        fig = px.imshow(hm, aspect="auto", text_auto=".1f", color_continuous_scale=ESCALA_CALOR)
        fig.update_coloraxes(showscale=False)
        mostrar(estilo(fig, 340, "Días promedio de entrega por ciudad y mes"))
    with b:
        g = P.groupby(["mes", "estado_pedido"]).size().reset_index(name="pedidos")
        g["lbl"] = g["mes"].map(mes_corto)
        fig = px.bar(g, x="lbl", y="pedidos", color="estado_pedido", color_discrete_map=COLOR_ESTADO, category_orders={"lbl": [mes_corto(m) for m in MESES_SEL]})
        fig.update_traces(marker_line_color=CARD, marker_line_width=1.5)
        mostrar(estilo(fig, 340, "Pedidos por estado y mes"))

    st.subheader("Devoluciones")
    a, b = st.columns(2)
    with a:
        mot = P["motivo_devolucion"].value_counts().sort_values().reset_index()
        mot.columns = ["motivo", "pedidos"]
        if mot.empty:
            vacio("Sin devoluciones con los filtros actuales.")
        else:
            fig = px.bar(mot, y="motivo", x="pedidos", orientation="h", text="pedidos")
            fig.update_traces(marker_color=NARANJA, textposition="outside", cliponaxis=False)
            mostrar(estilo(fig, 320, "Motivos de devolución (nº de pedidos)"))
    with b:
        lin = V_all[V_all["es_online"] & V_all["estado_pedido"].isin(["Entregado", "Devuelto"])]
        g = lin.groupby("categoria").agg(lineas=("id_linea_venta", "count"), dev=("fue_devuelto", "sum")).reset_index()
        g["tasa"] = g["dev"] / g["lineas"] * 100
        g = g.sort_values("tasa")
        if g.empty:
            vacio()
        else:
            fig = px.bar(g, y="categoria", x="tasa", orientation="h", text=g["tasa"].map(lambda v: f"{v:.1f}%"))
            fig.update_traces(marker_color=NARANJA, textposition="outside", cliponaxis=False)
            fig.update_xaxes(ticksuffix="%", range=[0, g["tasa"].max() * 1.25])
            mostrar(estilo(fig, 320, "Líneas devueltas por categoría (% de líneas entregadas o devueltas)"))


# ───────────────────────────── Navegación ─────────────────────────────
pg = st.navigation([
    st.Page(pagina_resumen, title="Resumen ejecutivo", icon=":material/dashboard:", default=True),
    st.Page(pagina_comercial, title="Desempeño comercial", icon=":material/storefront:", url_path="comercial"),
    st.Page(pagina_omnicanal, title="Omnicanalidad", icon=":material/hub:", url_path="omnicanalidad"),
    st.Page(pagina_inventarios, title="Inventarios", icon=":material/inventory_2:", url_path="inventarios"),
    st.Page(pagina_clientes, title="Clientes", icon=":material/groups:", url_path="clientes"),
    st.Page(pagina_experiencia, title="Experiencia online", icon=":material/local_shipping:", url_path="experiencia"),
])
pg.run()
