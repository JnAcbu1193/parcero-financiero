"""Cálculos y gráficas de gastos e ingresos (no usa IA)."""

from __future__ import annotations

import tempfile
from datetime import date

import pandas as pd
import plotly.express as px

from ia import normalizar_categoria, normalizar_tipo

COLUMNAS = ["fecha", "descripcion", "categoria", "monto"]
NOMBRES = {"fecha": "Fecha", "descripcion": "Descripción", "categoria": "Categoría", "monto": "Monto"}
MESES = ["", "enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
         "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

def pesos(valor: float) -> str:
    """18500 -> '$18.500' (formato colombiano). Negativos: '-$18.500'."""
    signo = "-" if valor < 0 else ""
    return signo + "$" + f"{abs(int(round(valor))):,}".replace(",", ".")


def a_tabla(movimientos: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(movimientos, columns=COLUMNAS)
    if df.empty:
        return df
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce").fillna(0).astype(int)
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
    return df.dropna(subset=["fecha"]).sort_values("fecha", ascending=False)


def desde_tabla(df: pd.DataFrame) -> list[dict]:
    """Convierte la tabla editable (Tipo, Fecha, Descripción, Categoría, Monto) en movimientos limpios."""
    if df is None or len(df) == 0:
        return []
    df = df.copy()
    df.columns = ["tipo"] + COLUMNAS
    movimientos = []
    for _, fila in df.iterrows():
        try:
            monto = int(float(str(fila["monto"]).replace("$", "").replace(".", "").replace(",", "")))
            fecha = pd.to_datetime(str(fila["fecha"])).date().isoformat()
        except (ValueError, TypeError):
            continue
        if monto <= 0:
            continue
        tipo = normalizar_tipo(fila["tipo"])
        movimientos.append({
            "tipo": tipo,
            "fecha": fecha,
            "descripcion": str(fila["descripcion"]).strip()[:60] or tipo.capitalize(),
            "categoria": normalizar_categoria(fila["categoria"], tipo),
            "monto": monto,
        })
    return movimientos


def meses_disponibles(*listas: list[dict]) -> list[str]:
    hoy = date.today().strftime("%Y-%m")
    meses = {m["fecha"][:7] for lista in listas for m in lista} | {hoy}
    return sorted(meses, reverse=True)


def nombre_mes(clave: str) -> str:
    anio, mes = clave.split("-")
    return f"{MESES[int(mes)].capitalize()} {anio}"


def del_mes(movimientos: list[dict], mes: str) -> pd.DataFrame:
    return a_tabla([m for m in movimientos if m["fecha"].startswith(mes)])


def _pill(clase: str, icono: str, texto: str) -> str:
    return f'<span class="pf-pill {clase}">{icono} {texto}</span>'


_KPI_ESTILO = {"Ingresos": ("ingresos", "💰"), "Gastos": ("gastos", "💸"),
               "Balance": ("balance", "⚖️"), "Tasa de ahorro": ("ahorro", "🐷")}


def _kpi(etiqueta: str, valor: str, sub: str) -> str:
    clase, emoji = _KPI_ESTILO.get(etiqueta, ("", "•"))
    return (f'<div class="pf-kpi {clase}"><div class="pf-kpi-top"><span class="pf-kpi-label">{etiqueta}</span>'
            f'<span class="pf-kpi-emoji" aria-hidden="true">{emoji}</span></div>'
            f'<div class="pf-kpi-value">{valor}</div><div class="pf-kpi-sub">{sub}</div></div>')


def _animo(emoji: str, titulo: str, texto: str) -> str:
    """Mensaje corto del Parcero que celebra o anima según cómo va el mes."""
    return (f'<div class="pf-animo"><span class="pf-animo-emoji" aria-hidden="true">{emoji}</span>'
            f'<div><b>{titulo}</b><span>{texto}</span></div></div>')


def tarjetas(gastos: pd.DataFrame, ingresos: pd.DataFrame, presupuesto: float) -> str:
    """Indicadores del mes en HTML: ingresos, gastos, balance, ahorro, presupuesto."""
    total_g = int(gastos["monto"].sum()) if not gastos.empty else 0
    total_i = int(ingresos["monto"].sum()) if not ingresos.empty else 0
    if not total_g and not total_i:
        return ('<div class="pf-panel pf-empty"><span class="pf-empty-emoji">🌱</span>'
                '<b>Aún no hay movimientos este mes</b>'
                '<span>Registra tus gastos o ingresos en la pestaña <b style="display:inline">Registrar</b> '
                'y aquí verás tu resumen.</span></div>')

    n_g, n_i = len(gastos), len(ingresos)
    if total_i:
        balance = total_i - total_g
        ahorro = balance / total_i
        if ahorro >= 0.2:
            estado = _pill("pf-good", "✓", "Excelente")
            animo = _animo("🏆", "¡Qué nivel, parcero!",
                           f"Estás ahorrando el {ahorro:.0%} de lo que te entra. Sigue así y la meta se cumple sola.")
        elif ahorro >= 0.1:
            estado = _pill("pf-good", "✓", "Saludable")
            animo = _animo("💪", "Vas bien encaminado",
                           "Ya ahorras más del 10 %. Un empujoncito más y llegas al 20 %.")
        elif ahorro >= 0:
            estado = _pill("pf-warn", "!", "Por debajo del 10 %")
            animo = _animo("🎯", "Te falta poquito",
                           "Recorta un gasto pequeño esta semana y súbele al ahorro. Pídele un reto en Consejos.")
        else:
            estado = _pill("pf-crit", "✕", "Gastas más de lo que entra")
            animo = _animo("🚨", "Ojo, la plata se está escapando",
                           "Este mes sale más de lo que entra. Revisa dónde más gastas y pide consejos al Parcero.")
        kpis = [
            _kpi("Ingresos", pesos(total_i), f"{n_i} registro{'s' * (n_i != 1)}"),
            _kpi("Gastos", pesos(total_g), f"{n_g} registro{'s' * (n_g != 1)}"),
            _kpi("Balance", pesos(balance), "Ingresos menos gastos"),
            _kpi("Tasa de ahorro", f"{ahorro:.0%}", estado),
        ]
    else:
        kpis = [
            _kpi("Ingresos", "—", "Sin ingresos registrados"),
            _kpi("Gastos", pesos(total_g), f"{n_g} registro{'s' * (n_g != 1)}"),
            _kpi("Balance", "—", "Registra tus ingresos para verlo"),
            _kpi("Tasa de ahorro", "—", _pill("pf-neutral", "i", "Falta registrar ingresos")),
        ]
        animo = _animo("👋", "¡Ya vas arrancando!",
                       "Registra también tus ingresos para ver tu balance y cuánto estás ahorrando.")
    html = animo + f'<div class="pf-kpis">{"".join(kpis)}</div>'

    if presupuesto and presupuesto > 0:
        uso = total_g / presupuesto
        if uso >= 1:
            clase, estado = "pf-crit", _pill("pf-crit", "✕", f"Te pasaste por {pesos(total_g - presupuesto)}")
        elif uso >= 0.8:
            clase, estado = "pf-warn", _pill("pf-warn", "!", f"Te quedan {pesos(presupuesto - total_g)}")
        else:
            clase, estado = "pf-good", _pill("pf-good", "✓", f"Te quedan {pesos(presupuesto - total_g)}")
        html += (f'<div class="pf-panel"><div class="pf-budget-head"><span><b>Presupuesto de gastos</b></span>'
                 f'<span>{pesos(total_g)} de {pesos(presupuesto)} · <b>{uso:.0%}</b></span></div>'
                 f'<div class="pf-track" role="progressbar" aria-valuenow="{min(uso, 1) * 100:.0f}" '
                 f'aria-valuemin="0" aria-valuemax="100"><div class="pf-fill {clase}" '
                 f'style="width:{min(uso, 1) * 100:.1f}%"></div></div>'
                 f'<div class="pf-budget-foot">{estado}</div></div>')

    if total_g:
        dias = max(1, gastos["fecha"].nunique())
        top = gastos.groupby("categoria")["monto"].sum().sort_values(ascending=False)
        html += (f'<div class="pf-panel pf-insights">'
                 f'<span>Donde más gastas: <b>{top.index[0]}</b> · {pesos(top.iloc[0])} ({top.iloc[0] / total_g:.0%})</span>'
                 f'<span>Promedio por día con gastos: <b>{pesos(total_g / dias)}</b></span></div>')
    return html


def _estilo_grafica(fig, titulo: str):
    from estilos import FUENTE, SUPERFICIE_2, TINTA, TINTA_3

    fig.update_layout(
        title=dict(text=titulo, x=0, xanchor="left", font=dict(size=15, color=TINTA, family=FUENTE)),
        font=dict(family=FUENTE, size=12.5, color=TINTA_3),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=16, t=48, b=8), height=340, showlegend=False, bargap=0.35,
        hoverlabel=dict(bgcolor=SUPERFICIE_2, bordercolor="#3a4366", font=dict(family=FUENTE, color=TINTA, size=13)),
    )
    grid = "rgba(255,255,255,0.07)"
    fig.update_xaxes(showline=False, zeroline=False, gridcolor=grid, title=None, tickfont=dict(color=TINTA_3))
    fig.update_yaxes(showline=False, zeroline=False, gridcolor=grid, title=None, tickfont=dict(color=TINTA_3))
    return fig


def grafica_categorias(df: pd.DataFrame):
    if df.empty:
        return None
    from estilos import SERIE, TINTA_2

    datos = df.groupby("categoria", as_index=False)["monto"].sum().sort_values("monto")
    total = datos["monto"].sum()
    datos["texto"] = datos["monto"].map(pesos)
    datos["pct"] = (datos["monto"] / total).map(lambda x: f"{x:.0%}")
    fig = px.bar(datos, x="monto", y="categoria", orientation="h", text="texto",
                 custom_data=["texto", "pct"])
    fig.update_traces(marker_color=SERIE, marker_cornerradius=4, textposition="outside", cliponaxis=False,
                      textfont=dict(color=TINTA_2, size=12),
                      hovertemplate="<b>%{y}</b><br>%{customdata[0]} · %{customdata[1]} del total<extra></extra>")
    fig = _estilo_grafica(fig, "Gastos por categoría")
    fig.update_xaxes(showticklabels=False, showgrid=False, range=[0, datos["monto"].max() * 1.25])
    fig.update_yaxes(showgrid=False, ticksuffix="  ")
    return fig


def grafica_dias(df: pd.DataFrame):
    if df.empty:
        return None
    from estilos import SERIE

    datos = df.groupby("fecha", as_index=False)["monto"].sum()
    datos["texto"] = datos["monto"].map(pesos)
    fig = px.bar(datos, x="fecha", y="monto", custom_data=["texto"])
    fig.update_traces(marker_color=SERIE, marker_cornerradius=4,
                      hovertemplate="<b>%{x|%d %b}</b><br>%{customdata[0]}<extra></extra>")
    fig = _estilo_grafica(fig, "Gastos por día")
    fig.update_xaxes(showgrid=False, tickformat="%d %b")
    fig.update_yaxes(tickprefix="$", tickformat=",.0f", separatethousands=True)
    fig.update_layout(separators=",.")
    return fig


def tabla_bonita(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=list(NOMBRES.values()))
    salida = df.copy()
    salida["fecha"] = salida["fecha"].astype(str)
    salida["monto"] = salida["monto"].map(pesos)
    return salida.rename(columns=NOMBRES)


def resumen_para_ia(gastos: list[dict], ingresos: list[dict], mes: str, presupuesto: float) -> str:
    """Texto con los números clave que la IA usa para dar consejos."""
    df = del_mes(gastos, mes)
    di = del_mes(ingresos, mes)
    total = int(df["monto"].sum()) if not df.empty else 0
    total_i = int(di["monto"].sum()) if not di.empty else 0
    lineas = [f"Mes: {nombre_mes(mes)}. Hoy es {date.today().isoformat()}."]

    if total_i:
        lineas.append(f"Ingresos del mes: {pesos(total_i)}. Balance (ingresos - gastos): {pesos(total_i - total)}. "
                      f"Porcentaje de ahorro: {(total_i - total) / total_i:.0%}.")
        for cat, valor in di.groupby("categoria")["monto"].sum().sort_values(ascending=False).items():
            lineas.append(f"- Ingreso {cat}: {pesos(valor)}")
    else:
        lineas.append("El usuario no registró ingresos este mes.")

    lineas.append(f"Presupuesto mensual de gastos: {pesos(presupuesto) if presupuesto else 'no definido'}.")
    if df.empty:
        lineas.append("No tiene gastos registrados este mes.")
        return "\n".join(lineas)

    por_cat = df.groupby("categoria")["monto"].agg(["sum", "count"]).sort_values("sum", ascending=False)
    lineas.append(f"Total gastado: {pesos(total)} en {len(df)} gastos, durante {df['fecha'].nunique()} días distintos.")
    lineas.append("Gastos por categoría:")
    for cat, fila in por_cat.iterrows():
        lineas.append(f"- {cat}: {pesos(fila['sum'])} ({int(fila['count'])} gastos, {fila['sum'] / total:.0%})")
    lineas.append("Gastos más grandes:")
    for _, g in df.nlargest(5, "monto").iterrows():
        lineas.append(f"- {g['fecha']} {g['descripcion']} ({g['categoria']}): {pesos(g['monto'])}")
    return "\n".join(lineas)


def exportar_csv(gastos: list[dict], ingresos: list[dict]) -> str | None:
    if not gastos and not ingresos:
        return None
    partes = []
    for tipo, lista in (("Gasto", gastos), ("Ingreso", ingresos)):
        df = a_tabla(lista)
        if not df.empty:
            df.insert(0, "tipo", tipo)
            partes.append(df)
    tabla = pd.concat(partes).sort_values("fecha", ascending=False).rename(columns=NOMBRES | {"tipo": "Tipo"})
    archivo = tempfile.NamedTemporaryFile(delete=False, suffix=".csv", prefix="mis_movimientos_")
    tabla.to_csv(archivo.name, index=False, encoding="utf-8-sig")
    return archivo.name
