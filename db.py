"""Base de datos en la nube (Supabase): cuentas de usuario y gastos.

Cada usuario tiene su propia sesión (tokens) que se guarda cifrada en su navegador.
Para cada operación se crea un cliente con el token de ESE usuario, así la base de
datos aplica las reglas de seguridad (Row Level Security) y nadie ve datos ajenos.
"""

from __future__ import annotations

import os
import time

from dotenv import load_dotenv

load_dotenv()

def _url_base(url: str) -> str:
    """Deja solo https://xxxx.supabase.co aunque se haya pegado con /rest/v1/ u otra ruta."""
    from urllib.parse import urlsplit

    partes = urlsplit(url.strip())
    return f"{partes.scheme}://{partes.netloc}" if partes.scheme and partes.netloc else ""


URL = _url_base(os.getenv("SUPABASE_URL", ""))
CLAVE = os.getenv("SUPABASE_ANON_KEY", "").strip()


class ErrorNube(Exception):
    """Error que se puede mostrar al usuario tal cual."""


class SesionVencida(ErrorNube):
    """La sesión ya no es válida: hay que volver a iniciar sesión."""


def disponible() -> bool:
    return bool(URL and CLAVE)


def _cliente(token: str | None = None):
    from supabase import ClientOptions, create_client

    cliente = create_client(
        URL, CLAVE,
        options=ClientOptions(auto_refresh_token=False, persist_session=False,
                              postgrest_client_timeout=10),
    )
    if token:
        cliente.postgrest.auth(token)
    return cliente


MENSAJES = {
    "invalid login credentials": "Correo o contraseña incorrectos.",
    "user already registered": "Ya existe una cuenta con ese correo. Usa la pestaña **Entrar**.",
    "email not confirmed": "Primero confirma tu correo: revisa tu bandeja de entrada (y el spam).",
    "password should be at least": "La contraseña debe tener al menos 6 caracteres.",
    "unable to validate email": "Ese correo no parece válido.",
    "invalid format": "Ese correo no parece válido.",
    "is invalid": "Ese correo no es válido. Usa un correo real.",
    "rate limit": "Demasiados intentos seguidos. Espera unos minutos e inténtalo de nuevo.",
    "could not find the table": "Falta crear la tabla de ingresos en Supabase: ejecuta supabase_ingresos.sql en el SQL Editor.",
    "for security purposes": "Demasiados intentos seguidos. Espera un momento e inténtalo de nuevo.",
}


def _traducir(error: Exception) -> ErrorNube:
    texto = str(error).lower()
    for clave, mensaje in MENSAJES.items():
        if clave in texto:
            return ErrorNube(mensaje)
    print(f"[nube] {type(error).__name__}: {str(error)[:300]}")
    return ErrorNube("No pude conectar con la nube. Si el problema sigue, usa el **modo invitado**.")


def _a_sesion(session, email: str) -> dict:
    return {
        "modo": "nube",
        "email": email,
        "user_id": session.user.id,
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
        "expira": int(session.expires_at or time.time() + 3600),
    }


# ------------------------------------------------------------- cuentas ---

def iniciar_sesion(email: str, clave: str) -> dict:
    try:
        r = _cliente().auth.sign_in_with_password({"email": email.strip(), "password": clave})
    except Exception as error:
        raise _traducir(error) from error
    return _a_sesion(r.session, email.strip())


def crear_cuenta(email: str, clave: str) -> dict | None:
    """Devuelve la sesión, o None si Supabase pide confirmar el correo primero."""
    try:
        r = _cliente().auth.sign_up({"email": email.strip(), "password": clave})
    except Exception as error:
        raise _traducir(error) from error
    if r.session is None:
        return None
    return _a_sesion(r.session, email.strip())


def asegurar_sesion(sesion: dict) -> dict:
    """Renueva el token si está por vencer (duran ~1 hora)."""
    if sesion.get("expira", 0) - time.time() > 120:
        return sesion
    try:
        r = _cliente().auth.refresh_session(sesion["refresh_token"])
    except Exception as error:
        print(f"[nube] no se pudo renovar la sesión: {error}")
        raise SesionVencida("Tu sesión expiró. Vuelve a iniciar sesión.") from error
    return _a_sesion(r.session, sesion["email"])


def cerrar_sesion(sesion: dict) -> None:
    try:
        cliente = _cliente()
        cliente.auth.set_session(sesion["access_token"], sesion["refresh_token"])
        cliente.auth.sign_out()
    except Exception:
        pass  # si falla, igual se borra la sesión del navegador


# -------------------------------------------------------------- gastos ---

def _ejecutar(sesion: dict, operacion):
    try:
        return operacion(_cliente(sesion["access_token"]))
    except Exception as error:
        if "jwt" in str(error).lower():
            raise SesionVencida("Tu sesión expiró. Vuelve a iniciar sesión.") from error
        raise _traducir(error) from error


TABLAS = {"gasto": "gastos", "ingreso": "ingresos"}


def _tabla_falta(error: Exception) -> bool:
    texto = str(error).lower()
    return "pgrst205" in texto or "does not exist" in texto or "could not find the table" in texto


def cargar(sesion: dict) -> tuple[list[dict], list[dict], int]:
    """Devuelve (gastos, ingresos, presupuesto) del usuario."""
    columnas = "id,fecha,descripcion,categoria,monto,creado_en"

    def op(c):
        gastos = c.table("gastos").select(columnas).order("id").limit(5000).execute().data
        try:
            ingresos = c.table("ingresos").select(columnas).order("id").limit(5000).execute().data
        except Exception as error:
            if not _tabla_falta(error):
                raise
            print("[nube] falta la tabla 'ingresos': ejecuta supabase_ingresos.sql en el SQL Editor")
            ingresos = []
        perfil = c.table("perfiles").select("presupuesto").execute().data
        return gastos, ingresos, (perfil[0]["presupuesto"] if perfil else 0)

    gastos, ingresos, presupuesto = _ejecutar(sesion, op)
    for m in gastos + ingresos:
        m["fecha"] = str(m["fecha"])[:10]
        m["monto"] = int(m["monto"])
    return gastos, ingresos, int(presupuesto or 0)


def agregar(sesion: dict, movimientos: list[dict]) -> None:
    """Guarda gastos e ingresos (cada uno con su campo 'tipo')."""
    for tipo, tabla in TABLAS.items():
        filas = [{k: m[k] for k in ("fecha", "descripcion", "categoria", "monto")}
                 for m in movimientos if m.get("tipo", "gasto") == tipo]
        if filas:
            _ejecutar(sesion, lambda c, t=tabla, f=filas: c.table(t).insert(f).execute())


def guardar_presupuesto(sesion: dict, valor: int) -> None:
    from datetime import datetime, timezone

    fila = {"user_id": sesion["user_id"], "presupuesto": int(valor),
            "actualizado": datetime.now(timezone.utc).isoformat()}
    _ejecutar(sesion, lambda c: c.table("perfiles").upsert(fila).execute())


def borrar(sesion: dict, tipo: str, movimiento_id: int) -> None:
    tabla = TABLAS[tipo]
    _ejecutar(sesion, lambda c: c.table(tabla).delete().eq("id", movimiento_id).execute())


def borrar_todo(sesion: dict) -> None:
    # Las reglas de seguridad limitan el borrado a los datos del propio usuario.
    _ejecutar(sesion, lambda c: c.table("gastos").delete().eq("user_id", sesion["user_id"]).execute())
    try:
        _ejecutar(sesion, lambda c: c.table("ingresos").delete().eq("user_id", sesion["user_id"]).execute())
    except ErrorNube:
        pass  # la tabla de ingresos puede no existir todavía
