"""NOVA RETAIL · Modelos de predicción.

Se ejecutan desde el notebook (sección 9) y guardan sus resultados en modelo_nova/, que la app solo lee.

1. Ventas totales (SARIMAX diario)       → pred_ventas_total.parquet
2. Cumplimiento de metas por tienda      → pred_tiendas.parquet, backtest_tiendas.parquet
3. Riesgo de quiebre de stock (logístico) → riesgo_quiebre.parquet
4. Efecto del descuento sobre unidades   → (en modelos.json)
Métricas de validación de todo           → modelos.json
"""
from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ORDEN, ORDEN_EST = (1, 1, 1), (0, 1, 1, 7)      # SARIMA(1,1,1)(0,1,1)7 — elegido por backtest (ver notebook)
HORIZONTE_DIAS = 90                              # ene–mar del año siguiente
FACTOR_META = 1.08                               # meta recalibrada del plan
N_SIM = 500                                      # trayectorias simuladas para probabilidades
SEMILLA = 42


def _serie_diaria(df, col="venta_neta_cop"):
    s = df.set_index("fecha_venta")[col].resample("D").sum() / 1e6
    return s.asfreq("D", fill_value=0.0)


def _exog(idx):
    """Temporada alta (nov–dic): con un solo año no se puede aprender la estacionalidad anual, se modela como variable."""
    return pd.DataFrame({"pico": (idx.month >= 11).astype(float)}, index=idx)


def _ajustar(y, exog=None):
    from statsmodels.tsa.statespace.sarimax import SARIMAX
    return SARIMAX(np.log1p(y), exog=exog, order=ORDEN, seasonal_order=ORDEN_EST).fit(disp=False)


def _mape(real, pred):
    return float((np.abs(pred - real) / real).mean() * 100)


# ───────────────────────────── 1 · Ventas totales ─────────────────────────────
def modelo_ventas_total(fv_ef):
    np.random.seed(SEMILLA)
    y = _serie_diaria(fv_ef)
    # Backtest fuera del pico: entrena ene–jun, pronostica jul–sep
    m_bt = _ajustar(y[:"2025-06-30"])
    idx_bt = pd.date_range("2025-07-01", "2025-09-30", freq="D")
    f_bt = pd.Series(np.expm1(m_bt.get_forecast(len(idx_bt)).predicted_mean.values), index=idx_bt)
    real_bt, pred_bt = y[idx_bt].resample("MS").sum(), f_bt.resample("MS").sum()
    # Backtest del pico (sin variable pico, porque en ene–sep no existe): muestra el límite del modelo
    m_pk = _ajustar(y[:"2025-09-30"])
    idx_pk = pd.date_range("2025-10-01", "2025-12-31", freq="D")
    f_pk = pd.Series(np.expm1(m_pk.get_forecast(len(idx_pk)).predicted_mean.values), index=idx_pk)
    real_pk, pred_pk = y[idx_pk].resample("MS").sum(), f_pk.resample("MS").sum()

    # Modelo final con todo el año + variable de temporada alta
    m = _ajustar(y, _exog(y.index))
    fut = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=HORIZONTE_DIAS, freq="D")
    sims = m.simulate(HORIZONTE_DIAS, repetitions=N_SIM, anchor="end", exog=_exog(fut))
    sims = np.expm1(np.asarray(sims).reshape(HORIZONTE_DIAS, -1))
    mens = pd.DataFrame(sims, index=fut).resample("MS").sum()
    fc = np.expm1(m.get_forecast(HORIZONTE_DIAS, exog=_exog(fut)).predicted_mean.values)
    pred = pd.DataFrame({
        "mes": mens.index.strftime("%Y-%m"),
        "pronostico_M": pd.Series(fc, index=fut).resample("MS").sum().values,
        "p10_M": mens.quantile(.10, axis=1).values, "p90_M": mens.quantile(.90, axis=1).values,
        "tipo": "pronóstico"})
    hist = y.resample("MS").sum()
    hist = pd.DataFrame({"mes": hist.index.strftime("%Y-%m"), "pronostico_M": hist.values, "p10_M": np.nan, "p90_M": np.nan, "tipo": "real"})
    bt = pd.DataFrame({"mes": pred_bt.index.append(pred_pk.index).strftime("%Y-%m"),
                       "pronostico_M": np.r_[pred_bt.values, pred_pk.values], "p10_M": np.nan, "p90_M": np.nan, "tipo": "backtest"})
    metr = {"orden": f"SARIMA{ORDEN}x{ORDEN_EST} sobre log(venta diaria) + variable de temporada nov–dic",
            "mape_jul_sep": _mape(real_bt.values, pred_bt.values),
            "mape_oct_dic_sin_variable_pico": _mape(real_pk.values, pred_pk.values),
            "efecto_pico_pct": float((np.exp(m.params["pico"]) - 1) * 100),
            "aic": float(m.aic)}
    return pd.concat([hist, bt, pred], ignore_index=True), metr


# ───────────────────────────── 2 · Metas por tienda ─────────────────────────────
def modelo_tiendas(fv_ef, tiendas):
    """Pronóstico de venta física por tienda para ene–mar y probabilidad de cumplir la meta recalibrada."""
    fis = fv_ef[~fv_ef["es_online"]]
    vm_total = fis.groupby("mes")["venta_neta_cop"].sum()
    indice = (vm_total / vm_total.mean())
    indice.index = indice.index.str[5:]                          # índice estacional por número de mes (de 2025)
    np.random.seed(SEMILLA)
    filas, bt = [], []
    for sede in tiendas.index:
        y = _serie_diaria(fis[fis["id_sede"] == sede])
        base_mensual = y.sum() / 12
        # Backtest de cumplimiento en jul–sep (fuera del pico)
        m_bt = _ajustar(y[:"2025-06-30"])
        idx_bt = pd.date_range("2025-07-01", "2025-09-30", freq="D")
        f_bt = pd.Series(np.expm1(m_bt.get_forecast(len(idx_bt)).predicted_mean.values), index=idx_bt).resample("MS").sum()
        r_bt = y[idx_bt].resample("MS").sum()
        for mes, p_, r_ in zip(f_bt.index.strftime("%Y-%m"), f_bt.values, r_bt.values):
            bt.append({"id_sede": sede, "mes": mes, "pronostico_M": p_, "real_M": r_})
        # Modelo final y simulación
        m = _ajustar(y, _exog(y.index))
        fut = pd.date_range(y.index[-1] + pd.Timedelta(days=1), periods=HORIZONTE_DIAS, freq="D")
        sims = np.expm1(np.asarray(m.simulate(HORIZONTE_DIAS, repetitions=N_SIM, anchor="end", exog=_exog(fut))).reshape(HORIZONTE_DIAS, -1))
        mens = pd.DataFrame(sims, index=fut).resample("MS").sum()
        for mes, fila in mens.iterrows():
            meta_rec = base_mensual * FACTOR_META * indice.get(mes.strftime("%m"), 1.0)
            meta_orig = tiendas.loc[sede, "meta_ventas_mensual_cop"] / 1e6
            filas.append({"id_sede": sede, "mes": mes.strftime("%Y-%m"), "pronostico_M": float(fila.median()),
                          "p10_M": float(fila.quantile(.10)), "p90_M": float(fila.quantile(.90)),
                          "meta_recalibrada_M": meta_rec, "meta_original_M": meta_orig,
                          "prob_meta_recalibrada": float((fila >= meta_rec).mean()),
                          "prob_meta_original": float((fila >= meta_orig).mean())})
    pred, bt = pd.DataFrame(filas), pd.DataFrame(bt)
    metr = {"mape_tiendas_jul_sep": _mape(bt["real_M"].values, bt["pronostico_M"].values)}
    return pred, bt, metr


# ───────────────────────────── 3 · Riesgo de quiebre ─────────────────────────────
VARS_QUIEBRE = ["unidades_iniciales", "demanda_reciente", "cobertura_inicial", "pico", "es_cd", "rotacion", "quiebre_mes_anterior"]


def _features_quiebre(inv):
    inv = inv.sort_values(["id_sede", "id_producto", "mes"]).copy()
    g = inv.groupby(["id_sede", "id_producto"])
    inv["demanda_reciente"] = pd.concat([g["unidades_vendidas_mes"].shift(1), g["unidades_vendidas_mes"].shift(2)], axis=1).mean(axis=1)
    inv["cobertura_inicial"] = inv["unidades_iniciales"] / inv["demanda_reciente"].replace(0, np.nan)
    inv["pico"] = (inv["mes"].str[5:].astype(int) >= 11).astype(int)
    inv["es_cd"] = (inv["id_sede"] == "CD01").astype(int)
    inv["rotacion"] = inv["rotacion_esperada"].map({"Alta": 2, "Media": 1, "Baja": 0})
    inv["quiebre_mes_anterior"] = g["hubo_quiebre"].shift(1).astype(float)
    return inv


def modelo_quiebres(fi):
    """Regresión logística con información conocida al inicio del mes. Validación: entrena ene–sep, prueba oct–dic."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import average_precision_score, roc_auc_score
    df = _features_quiebre(fi).dropna(subset=["demanda_reciente", "cobertura_inicial"])
    tr, te = df[df["mes"] <= "2025-09"], df[df["mes"] > "2025-09"]

    def prep(X, mu=None, sd=None):
        X = X[VARS_QUIEBRE].fillna(0)
        mu = X.mean() if mu is None else mu
        sd = X.std().replace(0, 1) if sd is None else sd
        return (X - mu) / sd, mu, sd

    Xtr, mu, sd = prep(tr)
    clf = LogisticRegression(class_weight="balanced", max_iter=3000).fit(Xtr, tr["hubo_quiebre"])
    p = clf.predict_proba(prep(te, mu, sd)[0])[:, 1]
    top = np.argsort(-p)[:100]
    metr = {"auc_oct_dic": float(roc_auc_score(te["hubo_quiebre"], p)), "pr_auc_oct_dic": float(average_precision_score(te["hubo_quiebre"], p)),
            "quiebres_oct_dic": int(te["hubo_quiebre"].sum()), "detectados_en_top100": int(te["hubo_quiebre"].values[top].sum()),
            "registros_oct_dic": int(len(te)),
            "coeficientes": dict(zip(VARS_QUIEBRE, np.round(clf.coef_[0], 2).tolist()))}

    # Modelo final con todo el año y riesgo para el mes siguiente (el stock final de dic es el inicial de ene)
    Xall, mu, sd = prep(df)
    clf = LogisticRegression(class_weight="balanced", max_iter=3000).fit(Xall, df["hubo_quiebre"])
    ult = fi["mes"].max()
    f = _features_quiebre(fi)
    sig = f[f["mes"] == ult].copy()
    sig["unidades_iniciales"] = sig["unidades_finales"]
    ult2 = sorted(f["mes"].unique())[-2:]
    dem = f[f["mes"].isin(ult2)].groupby(["id_sede", "id_producto"])["unidades_vendidas_mes"].mean()
    sig["demanda_reciente"] = dem.reindex(pd.MultiIndex.from_frame(sig[["id_sede", "id_producto"]])).values
    sig["cobertura_inicial"] = sig["unidades_iniciales"] / sig["demanda_reciente"].replace(0, np.nan)
    sig["quiebre_mes_anterior"] = sig["hubo_quiebre"].astype(float)
    sig["pico"] = 0
    prox = (pd.Period(ult) + 1).strftime("%Y-%m")
    sig["prob_quiebre"] = clf.predict_proba(prep(sig, mu, sd)[0])[:, 1]
    sig["mes_pronostico"] = prox
    cols = ["mes_pronostico", "id_sede", "id_producto", "nombre_producto", "categoria", "unidades_iniciales", "demanda_reciente", "cobertura_inicial", "prob_quiebre"]
    return sig[cols].sort_values("prob_quiebre", ascending=False), metr


# ───────────────────────────── 4 · Efecto del descuento ─────────────────────────────
def efecto_descuento(fv):
    """OLS: unidades por línea ~ % descuento + efectos fijos de producto, sede y mes (errores robustos)."""
    import statsmodels.formula.api as smf
    m = smf.ols("unidades ~ descuento_pct + C(id_producto) + C(id_sede) + C(mes)", data=fv).fit(cov_type="HC1")
    b, (lo, hi) = m.params["descuento_pct"], m.conf_int().loc["descuento_pct"]
    base = fv["unidades"].mean()
    return {"coef_unidades_por_punto": float(b), "ic95": [float(lo), float(hi)], "p_valor": float(m.pvalues["descuento_pct"]),
            "efecto_10pp_pct": float(b * 0.10 / base * 100), "efecto_10pp_ic95_pct": [float(lo * 0.10 / base * 100), float(hi * 0.10 / base * 100)],
            "unidades_promedio": float(base)}


# ───────────────────────────── Todo ─────────────────────────────
def entrenar_todo(fact_ventas, fact_inventario, dim_sede, salida="modelo_nova"):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    ef = fact_ventas[fact_ventas["venta_efectiva"]]
    tiendas = dim_sede[dim_sede["es_tienda_fisica"]].set_index("id_sede")

    vt, m1 = modelo_ventas_total(ef)
    pt, bt, m2 = modelo_tiendas(ef, tiendas)
    rq, m3 = modelo_quiebres(fact_inventario)
    m4 = efecto_descuento(fact_ventas)

    vt.to_parquet(salida / "pred_ventas_total.parquet", index=False)
    pt.to_parquet(salida / "pred_tiendas.parquet", index=False)
    bt.to_parquet(salida / "backtest_tiendas.parquet", index=False)
    rq.to_parquet(salida / "riesgo_quiebre.parquet", index=False)
    meta = {"ventas_total": m1, "tiendas": m2, "quiebres": m3, "descuento": m4, "factor_meta": FACTOR_META}
    (salida / "modelos.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta
