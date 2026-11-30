"""Cerebro de IA del Parcero Financiero.

Incluye una CADENA DE RESPALDO (fallback): si un modelo falla (límite de cuota,
error del servidor, demora de más de TIMEOUT segundos o respuesta inválida),
se intenta automáticamente con el siguiente.
"""

from __future__ import annotations

import base64
import io
import json
import os
import re
from dataclasses import dataclass
from datetime import date, datetime

from dotenv import load_dotenv
from PIL import Image

import prompts

load_dotenv()

TIMEOUT = float(os.getenv("IA_TIMEOUT", "15"))  # segundos por modelo


@dataclass
class Modelo:
    proveedor: str  # "gemini", "groq" u "openrouter"
    nombre: str
    vision: bool  # ¿puede leer imágenes?

    @property
    def etiqueta(self) -> str:
        return f"{self.proveedor.capitalize()} · {self.nombre}"


def _lista_env(variable: str, por_defecto: str) -> list[str]:
    return [m.strip() for m in os.getenv(variable, por_defecto).split(",") if m.strip()]


def cadena_de_modelos() -> list[Modelo]:
    """Orden de los modelos. Se puede cambiar con variables de entorno sin tocar el código."""
    cadena: list[Modelo] = []
    if os.getenv("GEMINI_API_KEY"):
        for m in _lista_env("GEMINI_MODELOS", "gemini-3.5-flash,gemini-3.5-flash-lite"):
            cadena.append(Modelo("gemini", m, vision=True))
    if os.getenv("GROQ_API_KEY"):
        vision_groq = set(_lista_env("GROQ_MODELOS_VISION", "qwen/qwen3.8-27b"))
        for m in _lista_env("GROQ_MODELOS", "qwen/qwen3.8-27b,openai/gpt-oss-120b"):
            cadena.append(Modelo("groq", m, vision=m in vision_groq))
    if os.getenv("OPENROUTER_API_KEY"):
        vision_or = set(_lista_env("OPENROUTER_MODELOS_VISION", ""))
        for m in _lista_env("OPENROUTER_MODELOS", ""):  # ej: "nombre-del-modelo:free"
            cadena.append(Modelo("openrouter", m, vision=m in vision_or))
    return cadena


class SinRespuesta(Exception):
    """Ningún modelo de la cadena pudo responder."""


# ---------------------------------------------------------------- clientes ---

_clientes: dict[str, object] = {}


def _cliente(proveedor: str):
    if proveedor in _clientes:
        return _clientes[proveedor]
    if proveedor == "gemini":
        from google import genai
        from google.genai import types

        cliente = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY"),
            http_options=types.HttpOptions(
                timeout=int(TIMEOUT * 1000),
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        )
    else:
        from openai import OpenAI

        base = {
            "groq": "https://api.groq.com/openai/v1",
            "openrouter": "https://openrouter.ai/api/v1",
        }[proveedor]
        cliente = OpenAI(
            api_key=os.getenv(f"{proveedor.upper()}_API_KEY"),
            base_url=base,
            timeout=TIMEOUT,
            max_retries=0,
        )
    _clientes[proveedor] = cliente
    return cliente


def _preparar_imagen(ruta: str) -> bytes:
    """Abre la foto, la reduce (máx. 1600 px) y la convierte a JPEG para enviarla rápido."""
    img = Image.open(ruta)
    img = img.convert("RGB")
    img.thumbnail((1600, 1600))
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


def _limpiar(texto: str) -> str:
    """Quita los 'pensamientos' que algunos modelos agregan (<think>...</think>)."""
    texto = re.sub(r"<think>.*?</think>", "", texto or "", flags=re.DOTALL)
    return texto.strip()


def _llamar_modelo(modelo: Modelo, sistema: str, mensaje: str, imagen: bytes | None, json_mode: bool) -> str:
    cliente = _cliente(modelo.proveedor)
    if modelo.proveedor == "gemini":
        from google.genai import types

        partes: list = [mensaje]
        if imagen:
            partes.insert(0, types.Part.from_bytes(data=imagen, mime_type="image/jpeg"))
        config = types.GenerateContentConfig(
            system_instruction=sistema,
            response_mime_type="application/json" if json_mode else None,
        )
        respuesta = cliente.models.generate_content(model=modelo.nombre, contents=partes, config=config)
        return _limpiar(respuesta.text)

    contenido: list | str = mensaje
    if imagen:
        url = "data:image/jpeg;base64," + base64.b64encode(imagen).decode()
        contenido = [
            {"type": "text", "text": mensaje},
            {"type": "image_url", "image_url": {"url": url}},
        ]
    respuesta = cliente.chat.completions.create(
        model=modelo.nombre,
        messages=[{"role": "system", "content": sistema}, {"role": "user", "content": contenido}],
    )
    return _limpiar(respuesta.choices[0].message.content)


def llamar_ia(sistema: str, mensaje: str, imagen: bytes | None = None, validar=None, json_mode=False):
    """Prueba los modelos en orden hasta que uno dé una respuesta válida.

    `validar` es una función opcional que recibe el texto y devuelve el resultado
    ya procesado, o lanza una excepción si la respuesta no sirve.
    Devuelve (resultado, modelo_que_respondio, lista_de_fallos).
    """
    fallos: list[str] = []
    candidatos = [m for m in cadena_de_modelos() if m.vision or imagen is None]
    if not candidatos:
        raise SinRespuesta("No hay modelos configurados. Revisa las claves en el archivo .env.")
    for modelo in candidatos:
        try:
            texto = _llamar_modelo(modelo, sistema, mensaje, imagen, json_mode)
            if not texto:
                raise ValueError("respuesta vacía")
            resultado = validar(texto) if validar else texto
            return resultado, modelo, fallos
        except Exception as error:  # cualquier fallo -> siguiente modelo
            fallos.append(f"{modelo.etiqueta}: {type(error).__name__}")
            print(f"[fallback] {modelo.etiqueta} falló: {type(error).__name__}: {str(error)[:200]}")
    raise SinRespuesta("Todos los modelos fallaron: " + "; ".join(fallos))


# ------------------------------------------------------- extraer gastos ---

def _extraer_json(texto: str) -> dict:
    texto = re.sub(r"^```(?:json)?|```$", "", texto.strip(), flags=re.MULTILINE).strip()
    inicio, fin = texto.find("{"), texto.rfind("}")
    if inicio == -1 or fin == -1:
        raise ValueError("no hay JSON en la respuesta")
    return json.loads(texto[inicio : fin + 1])


def _a_monto(valor) -> int:
    if isinstance(valor, (int, float)):
        return int(round(valor))
    digitos = re.sub(r"[^\d]", "", str(valor))
    if not digitos:
        raise ValueError(f"monto inválido: {valor!r}")
    return int(digitos)


def _a_fecha(valor, hoy: date) -> str:
    try:
        return datetime.strptime(str(valor)[:10], "%Y-%m-%d").date().isoformat()
    except ValueError:
        return hoy.isoformat()


def _sin_tildes(texto: str) -> str:
    import unicodedata

    return "".join(c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn").lower()


def normalizar_categoria(valor, tipo: str) -> str:
    """Acepta 'educacion', 'EDUCACIÓN', etc. y devuelve la categoría oficial."""
    opciones = prompts.CATEGORIAS_INGRESO if tipo == "ingreso" else prompts.CATEGORIAS
    buscado = _sin_tildes(str(valor or "").strip())
    for opcion in opciones:
        if _sin_tildes(opcion) == buscado:
            return opcion
    return opciones[-1]  # "Otros" u "Otros ingresos"


def normalizar_tipo(valor) -> str:
    return "ingreso" if _sin_tildes(str(valor or "")).startswith("ingreso") else "gasto"


def _validar_movimientos(hoy: date):
    def validar(texto: str) -> list[dict]:
        datos = _extraer_json(texto)
        movimientos = []
        for m in datos.get("movimientos", datos.get("gastos", [])):
            monto = _a_monto(m.get("monto"))
            if monto <= 0:
                continue
            tipo = normalizar_tipo(m.get("tipo"))
            movimientos.append(
                {
                    "tipo": tipo,
                    "fecha": _a_fecha(m.get("fecha"), hoy),
                    "descripcion": str(m.get("descripcion", "")).strip()[:60] or tipo.capitalize(),
                    "categoria": normalizar_categoria(m.get("categoria"), tipo),
                    "monto": monto,
                }
            )
        return movimientos

    return validar


DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def extraer_movimientos(texto: str = "", ruta_imagen: str | None = None, hoy: date | None = None):
    """Convierte texto libre y/o la foto de un recibo en una lista de gastos e ingresos."""
    hoy = hoy or date.today()
    imagen = _preparar_imagen(ruta_imagen) if ruta_imagen else None
    mensaje = f"Fecha de hoy: {hoy.isoformat()} ({DIAS[hoy.weekday()]}).\n"
    if texto.strip():
        mensaje += f"Lo que escribió el usuario: {texto.strip()}\n"
    if imagen:
        mensaje += "Adjunto la foto de un recibo o factura."
    return llamar_ia(prompts.EXTRAER_GASTOS, mensaje, imagen, validar=_validar_movimientos(hoy), json_mode=True)


def dar_consejos(resumen: str):
    return llamar_ia(prompts.CONSEJOS, resumen)


def lo_compro(contexto: str):
    return llamar_ia(prompts.LO_COMPRO, contexto)
