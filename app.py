"""NOVA RETAIL · Tablero de inteligencia de negocio (Streamlit).

Lee el modelo en Parquet que genera NOVA_RETAIL_modelo_de_datos.ipynb (carpeta modelo_nova/).
Ejecutar:  streamlit run app.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="NOVA RETAIL · Tablero", page_icon="🛒", layout="wide")

# ───────────────────────────── Estilo ─────────────────────────────
AZUL, NARANJA, AQUA, AMARILLO, ROSA, VIOLETA, GRIS = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#6a4ce2", "#9aa0a6"
SECUENCIA = [AZUL, NARANJA, AQUA, AMARILLO, ROSA, VIOLETA]
COLOR_CANAL = {"Tienda física": AZUL, "Online": NARANJA}
COLOR_ROT = {"Alta": AZUL, "Media": AQUA, "Baja": NARANJA}
COLOR_ESTADO = {"Entregado": AZUL, "Devuelto": NARANJA, "Cancelado": GRIS}
ABR_MES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
DATA_DIR = Path(__file__).parent / "modelo_nova"

st.markdown(
    """<style>
    .block-container {padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1400px;}
    [data-testid="stMetricValue"] {font-size: 1.55rem;}
    [data-testid="stMetricLabel"] p {font-size: .85rem;}
    </style>""",
    unsafe_allow_html=True,
)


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
    return f"{ABR_MES[int(m[5:7]) - 1]} {m[2:4]}"


def estilo(fig, alto=360, titulo=None, leyenda_abajo=False):
    fig.update_layout(
        template="plotly_white", height=alto, colorway=SECUENCIA, separators=",.", font=dict(size=12),
        margin=dict(l=8, r=8, t=64 if titulo else 28, b=8),
        title=dict(text=titulo, x=0, xanchor="left", font=dict(size=15)) if titulo else None,
        legend=dict(orientation="h", yanchor="top", y=-0.12, x=0, title=None) if leyenda_abajo
        else dict(orientation="h", yanchor="bottom", y=1.0, x=0, title=None),
    )
    fig.update_xaxes(title=None)
    fig.update_yaxes(title=None)
    return fig


def mostrar(fig):
    st.plotly_chart(fig, config={"displayModeBar": False})


def tabla(df, **kw):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:                      # Streamlit antiguo
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def kpi(col, titulo, valor, ayuda=None):
    with col:
        with st.container(border=True):
            st.metric(titulo, valor, help=ayuda)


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
CIUDADES = sorted(fv["ciudad_analisis"].dropna().unique())
CATEGORIAS = sorted(fv["categoria"].unique())
CANALES = ["Tienda física", "Online"]

# ───────────────────────────── Filtros globales ─────────────────────────────
st.sidebar.markdown("### Filtros")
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

    c = st.columns(6)
    kpi(c[0], "Ventas netas", millones(ventas_n), "Ingresos después de descuentos (COP millones).")
    kpi(c[1], "Margen bruto", millones(margen), "Ventas netas − unidades × costo unitario.")
    kpi(c[2], "Margen %", pct(margen / ventas_n * 100), "Margen bruto ÷ ventas netas.")
    kpi(c[3], "Part. online", pct(part), "Ventas netas online ÷ ventas netas totales.")
    kpi(c[4], "Ticket prom.", f"${n(ticket)}", "Ventas netas ÷ número de transacciones.")
    kpi(c[5], "Entrega (días)", n(dias, 1) if not np.isnan(dias) else "—",
        f"Promedio de días hasta la entrega (pedidos no cancelados). Tasa de devolución: {pct(tasa_dev)} (devueltos ÷ entregados).")

    a, b = st.columns([3, 2])
    with a:
        g = V.groupby(["mes", "canal_venta"], as_index=False)["venta_neta_cop"].sum()
        g["mes_lbl"] = g["mes"].map(mes_corto); g["M"] = g["venta_neta_cop"] / 1e6
        fig = px.bar(g, x="mes_lbl", y="M", color="canal_venta", color_discrete_map=COLOR_CANAL, category_orders={"mes_lbl": [mes_corto(m) for m in MESES_SEL]},
                     labels={"M": "COP millones", "canal_venta": "Canal"})
        fig.update_traces(marker_line_color="white", marker_line_width=1.5, hovertemplate="%{x}<br>%{fullData.name}: $%{y:,.0f} M<extra></extra>")
        mostrar(estilo(fig, 380, "Ventas netas por mes y canal (COP millones)"))
    with b:
        g = V.groupby(["ciudad_analisis", "canal_venta"], as_index=False)["venta_neta_cop"].sum()
        g["M"] = g["venta_neta_cop"] / 1e6
        orden = g.groupby("ciudad_analisis")["M"].sum().sort_values().index.tolist()
        fig = px.bar(g, y="ciudad_analisis", x="M", color="canal_venta", orientation="h", color_discrete_map=COLOR_CANAL, category_orders={"ciudad_analisis": orden})
        fig.update_traces(marker_line_color="white", marker_line_width=1.5, hovertemplate="%{y}<br>%{fullData.name}: $%{x:,.0f} M<extra></extra>")
        mostrar(estilo(fig, 380, "Ventas netas por ciudad (COP millones)"))

    st.subheader("Señales para explorar")
    st.caption("Son puntos de partida calculados con los filtros actuales, no conclusiones: un dato todavía no es un hallazgo.")
    señales = []
    cu = cumplimiento_tiendas()
    if len(cu):
        peor, mejor = cu.iloc[0], cu.iloc[-1]
        señales.append(f"**Comercial** · Cumplimiento de meta entre {pct(peor.cumplimiento * 100, 0)} ({peor.tienda}) y {pct(mejor.cumplimiento * 100, 0)} ({mejor.tienda}).")
    cm = V.groupby("categoria").agg(v=("venta_neta_cop", "sum"), m=("margen_bruto_cop", "sum"))
    if len(cm):
        cm["p"] = cm.m / cm.v * 100
        señales.append(f"**Comercial** · Margen bruto por categoría entre {pct(cm.p.min())} ({cm.p.idxmin()}) y {pct(cm.p.max())} ({cm.p.idxmax()}).")
    if len(P) and P["dias_entrega"].notna().any():
        ec = P.groupby("ciudad_entrega")["dias_entrega"].mean()
        señales.append(f"**Experiencia online** · Entrega más lenta en {ec.idxmax()} ({n(ec.max(), 1)} días) y más rápida en {ec.idxmin()} ({n(ec.min(), 1)} días).")
    if len(I):
        ds = I.groupby("id_sede")["dias_sin_stock_estimados"].sum()
        if ds.max() > 0:
            señales.append(f"**Inventarios** · Mayor número de días sin stock en {ds.idxmax()} ({n(ds.max())} días en el periodo).")
    for s in señales:
        st.markdown(f"- {s}")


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
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 340, "Ventas netas por ciudad (COP millones)"))
    with b:
        g = V.groupby("id_sede", as_index=False)["venta_neta_cop"].sum().merge(dim_sede[["id_sede", "ciudad_sede", "zona"]], on="id_sede")
        g["tienda"] = np.where(g["id_sede"] == "CD01", "CD01 · Online", g["id_sede"] + " · " + g["ciudad_sede"] + " " + g["zona"])
        g = g.sort_values("venta_neta_cop"); g["M"] = g["venta_neta_cop"] / 1e6
        fig = px.bar(g, y="tienda", x="M", orientation="h", text=g["M"].map(lambda v: n(v)))
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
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
            fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
            fig.add_vline(x=100, line_dash="dash", line_color=GRIS, annotation_text="meta", annotation_position="top")
            fig.update_xaxes(range=[0, max(115, cu["cumplimiento"].max() * 100 * 1.15)])
            mostrar(estilo(fig, 400, "Cumplimiento promedio (%)"))
        with c2:
            t = fv[fv["mes"].between(m0, m1) & ~fv["es_online"] & fv["id_sede"].isin(cu.index)]
            hm = t.pivot_table(index="id_sede", columns="mes", values="venta_neta_cop", aggfunc="sum").reindex(cu.index)
            hm = hm.div(cu["meta_ventas_mensual_cop"], axis=0)
            hm.index = cu["tienda"]; hm.columns = [mes_corto(m) for m in hm.columns]
            fig = px.imshow(hm, aspect="auto", text_auto=".0%", color_continuous_scale=[[0, "#eaf2fc"], [1, AZUL]], zmin=0)
            fig.update_coloraxes(showscale=False)
            mostrar(estilo(fig, 400, "Cumplimiento por tienda y mes"))

    st.subheader("Categorías y productos")
    a, b = st.columns(2)
    with a:
        g = V.groupby("categoria").agg(venta=("venta_neta_cop", "sum"), margen=("margen_bruto_cop", "sum")).reset_index()
        g["margen_pct"] = g["margen"] / g["venta"] * 100
        g = g.sort_values("margen")
        fig = px.bar(g, y="categoria", x=g["margen"] / 1e6, orientation="h", text=g["margen_pct"].map(lambda v: f"{v:.0f}% margen"))
        fig.update_traces(marker_color=AQUA, textposition="outside", cliponaxis=False)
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
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Unidades promedio por línea según descuento"))
    with b:
        fig = px.bar(d, x="tramo", y="margen_pct", text=d["margen_pct"].map(lambda v: f"{v:.0f}%"))
        fig.update_traces(marker_color=AQUA, textposition="outside", cliponaxis=False)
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
        fig.update_traces(line_color=NARANJA, line_width=2.5, marker=dict(size=8, line=dict(color="white", width=1.5)), hovertemplate="%{x}: %{y:.1f}%<extra></extra>")
        fig.update_yaxes(range=[0, max(g["part"].max() * 1.3, 1)], ticksuffix="%")
        mostrar(estilo(fig, 340, "Participación online en las ventas netas (%)"))
    with b:
        g = V.groupby(["categoria", "es_online"])["venta_neta_cop"].sum().unstack(fill_value=0)
        g["part"] = g.get(True, 0) / g.sum(axis=1) * 100
        g = g.sort_values("part").reset_index()
        fig = px.bar(g, y="categoria", x="part", orientation="h", text=g["part"].map(lambda v: f"{v:.1f}%"))
        fig.update_traces(marker_color=NARANJA, textposition="outside", cliponaxis=False)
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
            fig.update_traces(marker_color=[AZUL, NARANJA, AQUA][: len(tp)], textposition="outside", cliponaxis=False)
            fig.update_yaxes(range=[0, tp[campo].max() * 1.18])
            mostrar(estilo(fig, 300, ttl))

    st.subheader("Canal preferido declarado vs. canal real")
    t = V.assign(online=V["venta_neta_cop"].where(V["es_online"], 0)).groupby("canal_preferido")[["online", "venta_neta_cop"]].sum()
    g = t["online"] / t["venta_neta_cop"] * 100
    g = g.rename("share").reset_index().sort_values("share")
    fig = px.bar(g, y="canal_preferido", x="share", orientation="h", text=g["share"].map(lambda v: f"{v:.1f}%"))
    fig.update_traces(marker_color=NARANJA, textposition="outside", cliponaxis=False)
    fig.update_xaxes(range=[0, max(g["share"].max() * 1.3, 1)], ticksuffix="%")
    mostrar(estilo(fig, 260, "% de las ventas netas que se hace online, según la preferencia declarada del cliente"))

    a, b = st.columns(2)
    for col, canal in ((a, "Tienda física"), (b, "Online")):
        d = V[V["canal_venta"] == canal]
        with col:
            with st.container(border=True):
                st.markdown(f"**{canal}**")
                st.write(f"Ticket promedio: **${n(d['venta_neta_cop'].sum() / d['id_transaccion'].nunique())}** · "
                         f"Margen bruto: **{pct(d['margen_bruto_cop'].sum() / d['venta_neta_cop'].sum() * 100)}** · "
                         f"Descuento promedio: **{pct(d['descuento_pct'].mean() * 100)}**")


def pagina_inventarios():
    st.title("Inventarios y disponibilidad")
    st.caption(descripcion_filtros() + " · CD01 (centro de distribución) se incluye cuando el canal Online está seleccionado.")
    if I.empty:
        return vacio()

    ultimo = I["mes"].max()
    snap = I[I["mes"] == ultimo]
    c = st.columns(4)
    kpi(c[0], "Días sin stock (suma)", n(I["dias_sin_stock_estimados"].sum()), "Suma de días sin disponibilidad estimados en todos los registros producto-sede-mes.")
    kpi(c[1], "Registros con quiebre", pct(I["hubo_quiebre"].mean() * 100, 2), "% de registros producto-sede-mes con al menos un día sin stock.")
    kpi(c[2], f"Valor inventario ({mes_corto(ultimo)})", millones(snap["valor_inventario_final_cop"].sum()), "Unidades finales × costo unitario al cierre del último mes del periodo.")
    kpi(c[3], "Cobertura mediana (meses)", n(I["cobertura_meses"].median(), 1), "Unidades finales ÷ unidades vendidas del mes (mediana).")

    a, b = st.columns(2)
    with a:
        g = I.groupby("id_sede", as_index=False)["dias_sin_stock_estimados"].sum().sort_values("dias_sin_stock_estimados")
        fig = px.bar(g, y="id_sede", x="dias_sin_stock_estimados", orientation="h", text="dias_sin_stock_estimados")
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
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
        fig.update_traces(marker=dict(size=9, line=dict(color="white", width=1.2)))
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
    kpi(c[0], "Clientes con compras", n(len(cli)))
    kpi(c[1], "Venta neta por cliente", millones(cli["venta"].mean(), 1))
    kpi(c[2], "Transacciones por cliente", n(cli["tx"].mean(), 1))
    kpi(c[3], "Clientes omnicanal", pct(pct_omni, 0), "Compraron en tienda física y online dentro de los filtros.")

    SEG = ["Premium", "Frecuente", "Ocasional"]
    seg = cli.groupby("segmento").agg(clientes=("venta", "size"), venta=("venta", "sum"), vpc=("venta", "mean"), tx=("tx", "mean")).reindex(SEG).dropna()
    a, b, c3 = st.columns(3)
    with a:
        fig = px.bar(seg.reset_index(), x="segmento", y="clientes", text="clientes")
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Clientes por segmento"))
    with b:
        fig = px.bar(seg.reset_index(), x="segmento", y=seg["venta"] / 1e6, text=(seg["venta"] / 1e6).map(lambda v: n(v)).values)
        fig.update_traces(marker_color=AQUA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Ventas netas por segmento (COP M)"))
    with c3:
        fig = px.bar(seg.reset_index(), x="segmento", y=seg["vpc"] / 1e6, text=(seg["vpc"] / 1e6).map(lambda v: n(v, 1)).values)
        fig.update_traces(marker_color=NARANJA, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 320, "Venta neta por cliente (COP M)"))

    a, b = st.columns(2)
    with a:
        g = V.groupby(["rango_edad", "canal_venta"])["venta_neta_cop"].sum().reset_index()
        g["share"] = g["venta_neta_cop"] / g.groupby("rango_edad")["venta_neta_cop"].transform("sum") * 100
        fig = px.bar(g, x="rango_edad", y="share", color="canal_venta", color_discrete_map=COLOR_CANAL, category_orders={"rango_edad": sorted(g["rango_edad"].unique())})
        fig.update_traces(marker_line_color="white", marker_line_width=1.5, hovertemplate="%{x}: %{y:.1f}%<extra></extra>")
        fig.update_yaxes(ticksuffix="%")
        mostrar(estilo(fig, 340, "Mezcla de canal por rango de edad (% de ventas netas)"))
    with b:
        g = cli.groupby("ciudad").agg(clientes=("venta", "size"), vpc=("venta", "mean")).sort_values("clientes").reset_index()
        fig = px.bar(g, y="ciudad", x="clientes", orientation="h", text="clientes")
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False)
        mostrar(estilo(fig, 340, "Clientes con compras por ciudad de residencia"))

    f = cli["tx"].clip(upper=15).value_counts().sort_index().reset_index()
    f.columns = ["tx", "clientes"]
    f["lbl"] = f["tx"].astype(int).astype(str).where(f["tx"] < 15, "15+")
    fig = px.bar(f, x="lbl", y="clientes", category_orders={"lbl": f["lbl"].tolist()})
    fig.update_traces(marker_color=VIOLETA)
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
    kpi(c[0], "Pedidos", n(tot))
    kpi(c[1], "Cancelados", pct(est.get("Cancelado", 0) / tot * 100))
    kpi(c[2], "Devueltos", pct(est.get("Devuelto", 0) / tot * 100), "% sobre el total de pedidos.")
    kpi(c[3], "Días de entrega", n(ent_ok["dias_entrega"].mean(), 1) if len(ent_ok) else "—")
    kpi(c[4], "Entregas > 5 días", pct((ent_ok["dias_entrega"] > 5).mean() * 100) if len(ent_ok) else "—", "Umbral de 5 días solo como referencia de lectura.")

    a, b = st.columns(2)
    with a:
        g = ent_ok.groupby("ciudad_entrega").agg(dias=("dias_entrega", "mean"), pedidos=("id_pedido", "count")).sort_values("dias").reset_index()
        fig = px.bar(g, y="ciudad_entrega", x="dias", orientation="h", text=g["dias"].map(lambda v: n(v, 1)))
        fig.update_traces(marker_color=AZUL, textposition="outside", cliponaxis=False,
                          hovertemplate="%{y}: %{x:.2f} días<extra></extra>")
        mostrar(estilo(fig, 340, "Días promedio de entrega por ciudad"))
    with b:
        h = ent_ok["dias_entrega"].astype(int).value_counts().sort_index().reset_index()
        h.columns = ["dias", "pedidos"]
        fig = px.bar(h, x="dias", y="pedidos")
        fig.update_traces(marker_color=AZUL)
        fig.update_xaxes(dtick=1)
        mostrar(estilo(fig, 340, "Distribución de días de entrega (nº de pedidos)"))

    a, b = st.columns(2)
    with a:
        hm = ent_ok.pivot_table(index="ciudad_entrega", columns="mes", values="dias_entrega", aggfunc="mean")
        hm.columns = [mes_corto(m) for m in hm.columns]
        fig = px.imshow(hm, aspect="auto", text_auto=".1f", color_continuous_scale=[[0, "#eaf2fc"], [1, AZUL]])
        fig.update_coloraxes(showscale=False)
        mostrar(estilo(fig, 340, "Días promedio de entrega por ciudad y mes"))
    with b:
        g = P.groupby(["mes", "estado_pedido"]).size().reset_index(name="pedidos")
        g["lbl"] = g["mes"].map(mes_corto)
        fig = px.bar(g, x="lbl", y="pedidos", color="estado_pedido", color_discrete_map=COLOR_ESTADO, category_orders={"lbl": [mes_corto(m) for m in MESES_SEL]})
        fig.update_traces(marker_line_color="white", marker_line_width=1.5)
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
