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

COLORES = {
    "Comida": "#2a9d8f", "Domicilios": "#e76f51", "Transporte": "#457b9d",
    "Servicios": "#8d99ae", "Educación": "#6a4c93", "Salud": "#e9c46a",
    "Ocio": "#f4a261", "Compras": "#d62828", "Otros": "#adb5bd",
}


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


def tarjetas(gastos: pd.DataFrame, ingresos: pd.DataFrame, presupuesto: float) -> str:
    """Resumen en Markdown: ingresos, gastos, balance, ahorro y presupuesto."""
    total_g = int(gastos["monto"].sum()) if not gastos.empty else 0
    total_i = int(ingresos["monto"].sum()) if not ingresos.empty else 0
    if not total_g and not total_i:
        return ("### Aún no hay movimientos este mes\n"
                "Registra tus gastos o ingresos en la pestaña **📝 Registrar**.")

    lineas = []
    if total_i:
        balance = total_i - total_g
        ahorro = balance / total_i
        if ahorro >= 0.2:
            nota = "🏆 ¡Excelente! Estás ahorrando más del 20 %"
        elif ahorro >= 0.1:
            nota = "👍 Bien: estás ahorrando entre el 10 y el 20 %"
        elif ahorro >= 0:
            nota = "⚠️ Ojo: estás ahorrando menos del 10 %"
        else:
            nota = "🚨 Estás gastando más de lo que te entra"
        lineas.append(f"## Balance del mes: {pesos(balance)}")
        lineas.append(f"💵 Ingresos: **{pesos(total_i)}** · 💸 Gastos: **{pesos(total_g)}** · "
                      f"Ahorro: **{ahorro:.0%}** — {nota}")
    else:
        lineas.append(f"## Gastos del mes: {pesos(total_g)}")
        lineas.append("<small>💡 Registra tus ingresos (ej: *“me pagaron 1,2 millones”*) para ver tu balance "
                      "y cuánto ahorras.</small>")

    if total_g:
        dias = max(1, gastos["fecha"].nunique())
        top = gastos.groupby("categoria")["monto"].sum().sort_values(ascending=False)
        lineas.append(f"**{len(gastos)}** gastos · Promedio por día con gastos: **{pesos(total_g / dias)}** · "
                      f"Donde más gastas: **{top.index[0]}** ({pesos(top.iloc[0])}, {top.iloc[0] / total_g:.0%})")

    if presupuesto and presupuesto > 0:
        uso = total_g / presupuesto
        barra = "🟩" * min(10, int(uso * 10)) + "⬜" * max(0, 10 - int(uso * 10))
        if uso >= 1:
            estado = f"🚨 Te pasaste por {pesos(total_g - presupuesto)}"
        elif uso >= 0.8:
            estado = f"⚠️ Ojo: te quedan solo {pesos(presupuesto - total_g)}"
        else:
            estado = f"✅ Vas bien: te quedan {pesos(presupuesto - total_g)}"
        lineas.append(f"**Presupuesto de gastos {pesos(presupuesto)}:** {barra} {uso:.0%} — {estado}")
    return "\n\n".join(lineas)


def grafica_categorias(df: pd.DataFrame):
    if df.empty:
        return None
    datos = df.groupby("categoria", as_index=False)["monto"].sum().sort_values("monto")
    datos["texto"] = datos["monto"].map(pesos)
    fig = px.bar(datos, x="monto", y="categoria", orientation="h", text="texto",
                 color="categoria", color_discrete_map=COLORES,
                 labels={"monto": "Pesos", "categoria": ""}, title="¿En qué se va la plata?")
    fig.update_layout(showlegend=False, margin=dict(l=10, r=10, t=50, b=10), height=360)
    fig.update_traces(textposition="outside", cliponaxis=False)
    return fig


def grafica_dias(df: pd.DataFrame):
    if df.empty:
        return None
    datos = df.groupby(["fecha", "categoria"], as_index=False)["monto"].sum()
    fig = px.bar(datos, x="fecha", y="monto", color="categoria", color_discrete_map=COLORES,
                 labels={"monto": "Pesos", "fecha": "", "categoria": "Categoría"},
                 title="Gastos por día")
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10), height=360, bargap=0.2)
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
