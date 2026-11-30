"""Parcero Financiero 🧾💰 — interfaz web (Gradio).

Dos formas de usarla:
  • ☁️ Con cuenta: gastos e ingresos se guardan en la base de datos (Supabase).
  • 👤 Modo invitado: se guardan solo en el navegador.

Ejecutar:  python app.py   y abrir http://127.0.0.1:7860
"""

from __future__ import annotations

import functools
import html
import os
from datetime import date, datetime

import gradio as gr
import pandas as pd

import db
import estilos
import finanzas as fz
import ia
from prompts import CATEGORIAS, CATEGORIAS_INGRESO

ESTADO_INICIAL = {"gastos": [], "ingresos": [], "presupuesto": 0}
COLUMNAS_TABLA = ["Tipo", "Fecha", "Descripción", "Categoría", "Monto"]
SECRETO = os.getenv("APP_SECRET") or "parcero-financiero-clase-ia"

# ============================================================ utilidades ===

def etiqueta_modelo(modelo: ia.Modelo, fallos: list[str]) -> str:
    texto = f"Respondió: {modelo.etiqueta}"
    if fallos:
        texto += f" · modelo de respaldo (fallaron: {', '.join(fallos)})"
    return f'<span class="pf-modelo">{texto}</span>'


def _estado(estado) -> dict:
    estado = dict(estado or {})
    estado.setdefault("gastos", [])
    estado.setdefault("ingresos", [])
    estado.setdefault("presupuesto", 0)
    return estado


def _sesion(sesion) -> dict:
    sesion = dict(sesion or {})
    if not db.disponible() and sesion.get("modo") != "invitado":
        sesion = {"modo": "invitado"}  # sin Supabase configurado: siempre modo invitado
    return sesion


def en_nube(sesion) -> bool:
    return sesion.get("modo") == "nube"


def leer(estado: dict, sesion: dict):
    """Devuelve (gastos, ingresos, presupuesto, sesion) desde la nube o desde el navegador."""
    if en_nube(sesion):
        sesion = db.asegurar_sesion(sesion)
        gastos, ingresos, presupuesto = db.cargar(sesion)
        return gastos, ingresos, presupuesto, sesion
    return estado["gastos"], estado["ingresos"], estado["presupuesto"], sesion


def con_tipo(lista: list[dict], tipo: str) -> list[dict]:
    return [dict(m, tipo=tipo) for m in lista]


def manejar_nube(funcion):
    """Si falla la nube: sesión vencida → volver al login; otro error → aviso."""

    @functools.wraps(funcion)
    def envoltura(*args):
        try:
            return funcion(*args)
        except db.SesionVencida as error:
            return {sesion_c: {}, pantalla_login: gr.Row(visible=True),
                    pantalla_app: gr.Column(visible=False), login_msg: f"⚠️ {error}",
                    cabecera_c: "", btn_salir: gr.Button(visible=False)}
        except db.ErrorNube as error:
            gr.Warning(str(error))
            return {}

    return envoltura


# ================================================================ vista ===

def vista(estado, sesion, mes=None) -> dict:
    """Calcula TODO lo que se ve en pantalla según el modo y los datos."""
    estado, sesion = _estado(estado), _sesion(sesion)
    if sesion.get("modo") not in ("nube", "invitado"):
        return {sesion_c: sesion, pantalla_login: gr.Row(visible=True),
                pantalla_app: gr.Column(visible=False), cabecera_c: "", btn_salir: gr.Button(visible=False)}

    gastos, ingresos, presupuesto, sesion = leer(estado, sesion)
    meses = fz.meses_disponibles(gastos, ingresos)
    mes = mes if mes in meses else meses[0]
    df_g, df_i = fz.del_mes(gastos, mes), fz.del_mes(ingresos, mes)
    csv = fz.exportar_csv(gastos, ingresos)

    if en_nube(sesion):
        cabecera = ('<div class="pf-user-chip" title="Tus datos se guardan en la nube">'
                    f'<span class="pf-dot"></span><b>{html.escape(sesion["email"])}</b></div>')
        boton_salir = "Cerrar sesión"
        pendientes_invitado = len(estado["gastos"]) + len(estado["ingresos"])
    else:
        cabecera = ('<div class="pf-user-chip" title="Tus datos se guardan solo en este navegador">'
                    '<span class="pf-dot guest"></span><b>Modo invitado</b> · datos en este navegador</div>')
        boton_salir = "Entrar o crear cuenta" if db.disponible() else ""
        pendientes_invitado = 0

    return {
        sesion_c: sesion,
        pantalla_login: gr.Row(visible=False),
        pantalla_app: gr.Column(visible=True),
        login_msg: "",
        cabecera_c: cabecera,
        btn_salir: gr.Button(value=boton_salir or "-", visible=bool(boton_salir)),
        btn_migrar: gr.Button(value=f"Subir a mi cuenta {pendientes_invitado} movimiento(s) del modo invitado",
                              visible=pendientes_invitado > 0),
        mes_c: gr.Dropdown(choices=[(fz.nombre_mes(m), m) for m in meses], value=mes),
        presupuesto_c: presupuesto or None,
        tarjetas: fz.tarjetas(df_g, df_i, presupuesto),
        graf_cat: fz.grafica_categorias(df_g),
        graf_dias: fz.grafica_dias(df_g),
        tabla: fz.tabla_bonita(df_g),
        tabla_ingresos: gr.Dataframe(value=fz.tabla_bonita(df_i), visible=not df_i.empty),
        btn_csv: gr.DownloadButton(value=csv, visible=csv is not None),
    }


@manejar_nube
def inicio(estado, sesion):
    return vista(estado, sesion)


@manejar_nube
def cambiar_mes(estado, sesion, mes):
    return vista(estado, sesion, mes)


# ============================================================== cuentas ===

def entrar(email, clave, estado):
    if not (email or "").strip() or not clave:
        return {login_msg: "Escribe tu correo y tu contraseña."}
    try:
        sesion = db.iniciar_sesion(email, clave)
        salida = vista(estado, sesion)
    except db.ErrorNube as error:
        return {login_msg: f"⚠️ {error}"}
    gr.Info("¡Bienvenido, parce! 👋")
    return salida | {clave_in: ""}


def registrarse(email, clave, clave2, estado):
    if not (email or "").strip() or not clave:
        return {login_msg: "Escribe un correo y una contraseña."}
    if clave != clave2:
        return {login_msg: "Las contraseñas no coinciden."}
    try:
        sesion = db.crear_cuenta(email, clave)
        if sesion is None:
            return {login_msg: "📧 ¡Cuenta creada! Te enviamos un correo para confirmarla. "
                               "Después de confirmarla, entra en la pestaña **Entrar**.",
                    clave_nueva: "", clave_nueva2: ""}
        salida = vista(estado, sesion)
    except db.ErrorNube as error:
        return {login_msg: f"⚠️ {error}"}
    gr.Info("¡Cuenta creada! Bienvenido 🎉")
    return salida | {clave_nueva: "", clave_nueva2: ""}


def modo_invitado(estado):
    return vista(estado, {"modo": "invitado"})


def salir(estado, sesion):
    sesion = _sesion(sesion)
    if en_nube(sesion):
        db.cerrar_sesion(sesion)
    return vista(estado, {})


@manejar_nube
def migrar(estado, sesion, mes):
    estado, sesion = _estado(estado), db.asegurar_sesion(_sesion(sesion))
    movimientos = con_tipo(estado["gastos"], "gasto") + con_tipo(estado["ingresos"], "ingreso")
    db.agregar(sesion, movimientos)
    estado["gastos"], estado["ingresos"] = [], []
    gr.Info(f"Subí {len(movimientos)} movimiento(s) a tu cuenta ☁️")
    return vista(estado, sesion, mes) | {estado_c: estado}


# ============================================================ registrar ===

def _tabla_vacia():
    return pd.DataFrame(columns=COLUMNAS_TABLA)


def analizar(texto, imagen):
    if not (texto or "").strip() and not imagen:
        gr.Warning("Escribe un gasto o un ingreso, o sube la foto de un recibo 😉")
        return gr.skip(), gr.skip(), gr.skip()
    try:
        movimientos, modelo, fallos = ia.extraer_movimientos(texto or "", imagen)
    except ia.SinRespuesta:
        msg = "😓 El Parcero está ocupado en este momento. Intenta en un minuto"
        msg += ", o escribe el gasto en texto." if imagen else "."
        return _tabla_vacia(), msg, gr.Column(visible=False)
    except Exception as error:  # p. ej. archivo que no es imagen
        return _tabla_vacia(), f"😓 No pude procesar eso: {error}", gr.Column(visible=False)

    if not movimientos:
        return (_tabla_vacia(),
                "🤔 No encontré ningún gasto ni ingreso ahí. Prueba algo como *“almuerzo 18 mil”*.\n\n"
                + etiqueta_modelo(modelo, fallos), gr.Column(visible=False))
    tabla_nueva = pd.DataFrame(
        [[m["tipo"].capitalize(), m["fecha"], m["descripcion"], m["categoria"], m["monto"]] for m in movimientos],
        columns=COLUMNAS_TABLA,
    )
    gastos = [m for m in movimientos if m["tipo"] == "gasto"]
    ingresos = [m for m in movimientos if m["tipo"] == "ingreso"]
    partes = []
    if gastos:
        partes.append(f"**{len(gastos)}** gasto(s) por **{fz.pesos(sum(m['monto'] for m in gastos))}**")
    if ingresos:
        partes.append(f"**{len(ingresos)}** ingreso(s) por **{fz.pesos(sum(m['monto'] for m in ingresos))}**")
    mensaje = (f"✅ Encontré {' y '.join(partes)}. Revisa y corrige la tabla si algo quedó mal "
               "(también puedes cambiar el **Tipo**), y luego dale **Guardar**.\n\n"
               + etiqueta_modelo(modelo, fallos))
    return tabla_nueva, mensaje, gr.Column(visible=True)


@manejar_nube
def guardar(pendientes, estado, sesion):
    estado, sesion = _estado(estado), _sesion(sesion)
    nuevos = fz.desde_tabla(pendientes)
    if not nuevos:
        gr.Warning("No hay movimientos válidos para guardar.")
        return {}
    if en_nube(sesion):
        sesion = db.asegurar_sesion(sesion)
        db.agregar(sesion, nuevos)
    else:
        ahora = datetime.now().isoformat()
        for m in nuevos:
            lista = "ingresos" if m["tipo"] == "ingreso" else "gastos"
            fila = {k: m[k] for k in fz.COLUMNAS} | {"creado": ahora}
            estado[lista] = estado[lista] + [fila]
    gr.Info(f"Guardado: {len(nuevos)} movimiento(s) 💾")
    return vista(estado, sesion, nuevos[-1]["fecha"][:7]) | {
        estado_c: estado, texto: "", imagen: None, info: "",
        pendientes_c: _tabla_vacia(), bloque_revision: gr.Column(visible=False),
    }


# ============================================================== gestión ===

@manejar_nube
def guardar_presupuesto(valor, estado, sesion, mes):
    estado, sesion = _estado(estado), _sesion(sesion)
    valor = int(valor or 0)
    if en_nube(sesion):
        sesion = db.asegurar_sesion(sesion)
        db.guardar_presupuesto(sesion, valor)
    else:
        estado["presupuesto"] = valor
    gr.Info("Presupuesto actualizado 🎯")
    return vista(estado, sesion, mes) | {estado_c: estado}


@manejar_nube
def deshacer_ultimo(estado, sesion, mes):
    """Elimina el último movimiento registrado (gasto o ingreso)."""
    estado, sesion = _estado(estado), _sesion(sesion)
    gastos, ingresos, _, sesion = leer(estado, sesion)
    clave = "creado_en" if en_nube(sesion) else "creado"
    candidatos = [("gasto", gastos[-1])] if gastos else []
    if ingresos:
        candidatos.append(("ingreso", ingresos[-1]))
    if not candidatos:
        gr.Info("No hay movimientos para eliminar.")
        return {}
    tipo, ultimo = max(candidatos, key=lambda c: str(c[1].get(clave) or ""))
    if en_nube(sesion):
        db.borrar(sesion, tipo, ultimo["id"])
    else:
        lista = "ingresos" if tipo == "ingreso" else "gastos"
        estado[lista] = estado[lista][:-1]
    gr.Info(f"Eliminado ({tipo}): {ultimo['descripcion']} ({fz.pesos(ultimo['monto'])})")
    return vista(estado, sesion, mes) | {estado_c: estado}


@manejar_nube
def borrar_todo(estado, sesion):
    estado, sesion = _estado(estado), _sesion(sesion)
    if en_nube(sesion):
        sesion = db.asegurar_sesion(sesion)
        db.borrar_todo(sesion)
    else:
        estado["gastos"], estado["ingresos"] = [], []
    gr.Info("Se borraron todos tus gastos e ingresos 🧹")
    return vista(estado, sesion) | {estado_c: estado, btn_confirmar: gr.Button(visible=False)}


# ===================================================== consejos y compra ===

@manejar_nube
def consejos(estado, sesion, mes):
    gastos, ingresos, presupuesto, sesion = leer(_estado(estado), _sesion(sesion))
    mes = mes or date.today().strftime("%Y-%m")
    if fz.del_mes(gastos, mes).empty and fz.del_mes(ingresos, mes).empty:
        texto_salida = "Primero registra algunos gastos o ingresos de este mes para poder aconsejarte, parce 🙌"
    else:
        try:
            respuesta, modelo, fallos = ia.dar_consejos(fz.resumen_para_ia(gastos, ingresos, mes, presupuesto))
            texto_salida = respuesta + "\n\n" + etiqueta_modelo(modelo, fallos)
        except ia.SinRespuesta:
            texto_salida = "😓 El Parcero está ocupado en este momento. Intenta en un minuto."
    return {salida_consejos: texto_salida, sesion_c: sesion}


@manejar_nube
def evaluar_compra(producto, precio, ingreso, horas, motivo, estado, sesion):
    if not (producto or "").strip() or not precio or precio <= 0:
        gr.Warning("Cuéntame qué quieres comprar y cuánto cuesta.")
        return {}
    gastos, ingresos, presupuesto, sesion = leer(_estado(estado), _sesion(sesion))
    mes = date.today().strftime("%Y-%m")
    df_g, df_i = fz.del_mes(gastos, mes), fz.del_mes(ingresos, mes)
    gastado = int(df_g["monto"].sum()) if not df_g.empty else 0
    ingresado = int(df_i["monto"].sum()) if not df_i.empty else 0
    if not ingreso and ingresado:
        ingreso = ingresado  # usa los ingresos registrados este mes

    import calendar

    hoy = date.today()
    dias_restantes = calendar.monthrange(hoy.year, hoy.month)[1] - hoy.day
    lineas = [f"Hoy es {hoy.isoformat()}; quedan {dias_restantes} días para terminar el mes.",
              f"Producto: {producto.strip()}", f"Precio: {fz.pesos(precio)}"]
    if motivo:
        lineas.append(f"Por qué lo quiere: {motivo.strip()}")
    if ingreso and ingreso > 0:
        lineas.append(f"Ingreso mensual: {fz.pesos(ingreso)} (el precio es el {precio / ingreso:.0%} de su ingreso)")
        if horas and horas > 0:
            valor_hora = ingreso / (horas * 4.33)
            lineas.append(f"Gana unos {fz.pesos(valor_hora)} por hora: esta compra le cuesta "
                          f"{precio / valor_hora:.1f} horas de trabajo")
    if ingresado:
        lineas.append(f"Este mes le han entrado {fz.pesos(ingresado)} y ha gastado {fz.pesos(gastado)}: "
                      f"le quedan {fz.pesos(ingresado - gastado)} disponibles")
    if presupuesto:
        lineas.append(f"Presupuesto de gastos del mes: {fz.pesos(presupuesto)}; ya gastó {fz.pesos(gastado)}; "
                      f"le quedan {fz.pesos(presupuesto - gastado)}")
    elif not ingresado:
        lineas.append(f"Este mes lleva gastado {fz.pesos(gastado)} (sin presupuesto definido)")
    try:
        respuesta, modelo, fallos = ia.lo_compro("\n".join(lineas))
        texto_salida = respuesta + "\n\n" + etiqueta_modelo(modelo, fallos)
    except ia.SinRespuesta:
        texto_salida = "😓 El Parcero está ocupado en este momento. Intenta en un minuto."
    return {salida_compra: texto_salida, sesion_c: sesion}


# ============================================================= interfaz ===

def seccion(titulo: str, texto: str = ""):
    sub = f"<p>{texto}</p>" if texto else ""
    return gr.HTML(f'<div class="pf-section"><h3>{titulo}</h3>{sub}</div>')


with gr.Blocks(title="Parcero Financiero") as demo:
    estado_c = gr.BrowserState(ESTADO_INICIAL, storage_key="parcero_financiero", secret=SECRETO)
    sesion_c = gr.BrowserState({}, storage_key="parcero_sesion", secret=SECRETO)

    # ------------------------------------------------ encabezado
    with gr.Row(elem_id="pf-header", equal_height=True):
        gr.HTML(estilos.MARCA_HTML, scale=3, min_width=300)
        cabecera_c = gr.HTML(elem_id="pf-user", scale=3)
        btn_salir = gr.Button("Cerrar sesión", size="sm", variant="secondary", scale=0, min_width=150,
                              visible=False, elem_id="pf-salir")

    # ------------------------------------------------ pantalla de inicio
    with gr.Row(visible=False, elem_id="pf-login") as pantalla_login:
        with gr.Column(scale=6):
            gr.HTML(estilos.HERO_HTML)
        with gr.Column(scale=5, elem_id="pf-login-card"):
            gr.HTML('<div class="pf-card-title">¡Hola, parcero! 👋</div>'
                    '<div class="pf-card-sub">Entra a tu cuenta para ver tus finanzas desde cualquier dispositivo.</div>')
            with gr.Tabs():
                with gr.Tab("Entrar"):
                    email_in = gr.Textbox(label="Correo electrónico", type="email", placeholder="tu@correo.com")
                    clave_in = gr.Textbox(label="Contraseña", type="password", placeholder="••••••••")
                    btn_entrar = gr.Button("Entrar", variant="primary")
                with gr.Tab("Crear cuenta"):
                    email_nuevo = gr.Textbox(label="Correo electrónico", type="email", placeholder="tu@correo.com")
                    clave_nueva = gr.Textbox(label="Contraseña", type="password", placeholder="Mínimo 6 caracteres")
                    clave_nueva2 = gr.Textbox(label="Confirma la contraseña", type="password")
                    btn_registro = gr.Button("Crear cuenta", variant="primary")
            login_msg = gr.Markdown()
            gr.HTML('<div class="pf-sep">o</div>')
            btn_invitado = gr.Button("Continuar sin cuenta", variant="secondary")
            gr.HTML('<div class="pf-nota">En modo invitado tus datos se guardan solo en este navegador.</div>')

    # ------------------------------------------------ aplicación
    with gr.Column(visible=False) as pantalla_app:
        btn_migrar = gr.Button(visible=False, variant="secondary")

        with gr.Tabs(elem_id="pf-tabs"):
            with gr.Tab("Registrar"):
                seccion("Registra tus movimientos",
                        "Escribe tus gastos o ingresos con tus palabras, o sube la foto de un recibo. "
                        "La IA los organiza y tú los revisas antes de guardar.")
                with gr.Row(equal_height=True):
                    with gr.Column(scale=3):
                        texto = gr.Textbox(label="¿Qué gastaste o recibiste?", lines=4,
                                           placeholder="Ej: me pagaron 1,2 millones, almuerzo 18 mil y bus 2.950")
                        gr.Examples(
                            examples=[
                                "almuerzo 18 mil y bus 2.950",
                                "me pagaron 1,2 millones del trabajo y ayer pedí un Rappi de 32 lucas",
                                "mi mamá me dio la mesada de 300 mil y pagué Netflix 26.900",
                                "vendí unos tenis en 80 mil y compré fotocopias por 3.500",
                            ],
                            inputs=texto, label="Prueba con un ejemplo",
                        )
                    with gr.Column(scale=2):
                        imagen = gr.Image(label="Foto del recibo (opcional)", type="filepath",
                                          sources=["upload", "webcam", "clipboard"], height=236)
                btn_analizar = gr.Button("✨ Analizar con IA", variant="primary", size="lg")
                info = gr.Markdown()
                with gr.Column(visible=False) as bloque_revision:  # se muestra después de analizar
                    pendientes_c = gr.Dataframe(
                        headers=COLUMNAS_TABLA, datatype=["str", "str", "str", "str", "number"],
                        interactive=True, label="Revisión: puedes editar cualquier celda antes de guardar",
                    )
                    gr.HTML(f'<div class="pf-hint"><b>Tipo:</b> Gasto o Ingreso · <b>Gastos:</b> '
                            f'{", ".join(CATEGORIAS)} · <b>Ingresos:</b> {", ".join(CATEGORIAS_INGRESO)}</div>')
                    boton_guardar = gr.Button("Guardar movimientos", variant="primary")

            with gr.Tab("Resumen"):
                with gr.Row(elem_id="pf-toolbar"):
                    mes_c = gr.Dropdown(label="Mes", choices=[], scale=2)
                    presupuesto_c = gr.Number(label="Presupuesto mensual de gastos (COP)", precision=0,
                                              minimum=0, scale=2)
                    btn_presupuesto = gr.Button("Guardar presupuesto", variant="secondary", scale=0,
                                                min_width=190, elem_id="pf-btn-presupuesto")
                tarjetas = gr.HTML(elem_id="pf-tarjetas")
                with gr.Row(equal_height=True):
                    graf_cat = gr.Plot(show_label=False, min_width=380)
                    graf_dias = gr.Plot(show_label=False, min_width=380)
                tabla = gr.Dataframe(label="Gastos del mes", interactive=False)
                tabla_ingresos = gr.Dataframe(label="Ingresos del mes", interactive=False, visible=False)
                with gr.Row(elem_id="pf-acciones"):
                    btn_csv = gr.DownloadButton("Descargar CSV", visible=False, variant="secondary", size="sm")
                    btn_deshacer = gr.Button("Eliminar último movimiento", variant="secondary", size="sm")
                    btn_borrar = gr.Button("Borrar todo", variant="stop", size="sm")
                    btn_confirmar = gr.Button("Confirmar: borrar todos mis datos", variant="stop", size="sm",
                                              visible=False)

            with gr.Tab("Consejos"):
                seccion("Consejos personalizados",
                        "El Parcero analiza tus gastos e ingresos del mes seleccionado en Resumen "
                        "y te propone cómo ahorrar, con un reto para esta semana.")
                btn_consejos = gr.Button("🎯 Generar consejos", variant="primary")
                salida_consejos = gr.Markdown(elem_classes="pf-output")

            with gr.Tab("¿Lo compro?"):
                seccion("¿Lo compro o no?",
                        "Antes de una compra por impulso, pídele una segunda opinión al Parcero.")
                with gr.Row():
                    producto = gr.Textbox(label="¿Qué quieres comprar?", placeholder="Ej: tenis Nike", scale=3)
                    precio = gr.Number(label="Precio (COP)", precision=0, minimum=0, scale=2)
                with gr.Row():
                    ingreso = gr.Number(label="Ingreso mensual (opcional)", precision=0, minimum=0,
                                        info="Si lo dejas vacío, uso los ingresos que registraste este mes.")
                    horas = gr.Number(label="Horas de trabajo por semana (opcional)", precision=0, minimum=0)
                motivo = gr.Textbox(label="¿Por qué lo quieres? (opcional)",
                                    placeholder="Ej: los míos están rotos / los vi en Instagram")
                btn_compra = gr.Button("🤔 Evaluar compra", variant="primary")
                salida_compra = gr.Markdown(elem_classes="pf-output")

    gr.HTML(estilos.PIE_HTML)

    # ------------------------------------------------ eventos
    VISTA = [sesion_c, pantalla_login, pantalla_app, login_msg, cabecera_c, btn_salir, btn_migrar,
             mes_c, presupuesto_c, tarjetas, graf_cat, graf_dias, tabla, tabla_ingresos, btn_csv]

    demo.load(inicio, [estado_c, sesion_c], VISTA)
    mes_c.input(cambiar_mes, [estado_c, sesion_c, mes_c], VISTA)

    btn_entrar.click(entrar, [email_in, clave_in, estado_c], VISTA + [clave_in])
    clave_in.submit(entrar, [email_in, clave_in, estado_c], VISTA + [clave_in])
    btn_registro.click(registrarse, [email_nuevo, clave_nueva, clave_nueva2, estado_c],
                       VISTA + [clave_nueva, clave_nueva2])
    btn_invitado.click(modo_invitado, [estado_c], VISTA)
    btn_salir.click(salir, [estado_c, sesion_c], VISTA)
    btn_migrar.click(migrar, [estado_c, sesion_c, mes_c], VISTA + [estado_c])

    btn_analizar.click(analizar, [texto, imagen], [pendientes_c, info, bloque_revision])
    texto.submit(analizar, [texto, imagen], [pendientes_c, info, bloque_revision])
    boton_guardar.click(guardar, [pendientes_c, estado_c, sesion_c],
                      VISTA + [estado_c, texto, imagen, info, pendientes_c, bloque_revision])

    btn_presupuesto.click(guardar_presupuesto, [presupuesto_c, estado_c, sesion_c, mes_c], VISTA + [estado_c])
    btn_deshacer.click(deshacer_ultimo, [estado_c, sesion_c, mes_c], VISTA + [estado_c])
    btn_borrar.click(lambda: gr.Button(visible=True), None, btn_confirmar)
    btn_confirmar.click(borrar_todo, [estado_c, sesion_c], VISTA + [estado_c, btn_confirmar])

    btn_consejos.click(consejos, [estado_c, sesion_c, mes_c], VISTA + [salida_consejos])
    btn_compra.click(evaluar_compra, [producto, precio, ingreso, horas, motivo, estado_c, sesion_c],
                     VISTA + [salida_compra])


if __name__ == "__main__":
    # En un servidor (Render) llega la variable PORT y hay que escuchar en todas las interfaces.
    en_servidor = "PORT" in os.environ
    demo.launch(theme=estilos.TEMA, css=estilos.CSS, head=estilos.HEAD, footer_links=[],
                server_name="0.0.0.0" if en_servidor else "127.0.0.1",
                server_port=int(os.getenv("PORT", "7860")))
