---
title: Parcero Financiero
emoji: 💰
colorFrom: green
colorTo: yellow
sdk: gradio
sdk_version: 6.32.0
python_version: "3.12"
app_file: app.py
pinned: false
---

# 🧾💰 Parcero Financiero

Aplicación web con inteligencia artificial que ayuda a estudiantes y jóvenes en Colombia a **saber en qué se les va la plata y ahorrar más**.
Proyecto para la clase de Inteligencia Artificial.

## ¿Qué hace?
| Función | Cómo usa la IA |
|---|---|
| 📝 **Registrar gastos e ingresos** escribiendo como a un amigo (*"me pagaron 1,2 millones y almorcé 18 mil"*) | Extracción estructurada: texto libre → JSON (tipo, monto, categoría, fecha) |
| 📷 **Leer fotos de recibos** | IA multimodal (visión) |
| 📊 **Tablero** con balance, % de ahorro, gráficas y presupuesto mensual | — (cálculos con pandas y Plotly) |
| 💡 **Consejos de ahorro** y reto semanal personalizados | Razonamiento sobre los datos reales del usuario |
| 🤔 **¿Lo compro o no?** | Análisis de una compra en horas de trabajo y % del presupuesto |
| ⬇️ Exportar a CSV (Excel) | — |

## Arquitectura
```
Navegador ──► Gradio (app.py) ──► ia.py ──► Cadena de respaldo de modelos
   ▲                                          1. Gemini 3.5 Flash
   │                                          2. Gemini 3.5 Flash-Lite
   │                                          3. Groq · Qwen 3.8 27B (texto + visión)
   │                                          4. Groq · GPT-OSS 120B (solo texto)
                                              5. OpenRouter (opcional)
```
- **Fallback:** si un modelo falla (límite de cuota, error, más de 15 s o JSON inválido) se usa el siguiente automáticamente. Cada respuesta muestra qué modelo respondió.
- **Validación:** la respuesta de la IA se valida (montos, categorías, fechas) y el usuario la revisa antes de guardar.
- **Dos modos de uso:**
  - ☁️ **Con cuenta:** inicio de sesión y gastos guardados en **Supabase** (PostgreSQL). Con *Row Level Security* cada usuario solo puede leer y modificar sus propios gastos, incluso si alguien usa la API directamente.
  - 👤 **Modo invitado:** sin registro; los gastos se guardan cifrados en el navegador. Al crear una cuenta se pueden subir a la nube con un clic.
- Si Supabase no está configurado o no responde, la app sigue funcionando en modo invitado.

## Archivos
| Archivo | Contenido |
|---|---|
| `app.py` | Interfaz (pestañas, botones, eventos) |
| `ia.py` | Llamadas a los modelos y cadena de respaldo |
| `prompts.py` | Instrucciones y personalidad del Parcero |
| `finanzas.py` | Cálculos, gráficas y exportación |
| `db.py` | Cuentas de usuario y gastos en Supabase |
| `supabase_schema.sql` | Tablas y reglas de seguridad de la base de datos |
| `supabase_ingresos.sql` | Solo la tabla de ingresos (para proyectos creados antes de esa función) |

## Ejecutar en tu computador
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # y pon tus claves
python app.py                   # abre http://127.0.0.1:7860
```
Base de datos (opcional): crear un proyecto en [Supabase](https://supabase.com), ejecutar `supabase_schema.sql` en el *SQL Editor* (incluye gastos, ingresos y perfiles) y poner `SUPABASE_URL` y `SUPABASE_ANON_KEY` en `.env`.

Claves gratuitas: [Google AI Studio](https://aistudio.google.com) (Gemini) · [Groq](https://console.groq.com) · [OpenRouter](https://openrouter.ai) (opcional).

## Publicar en Hugging Face Spaces
Crear un Space con SDK **Gradio**, subir los archivos (sin `.env`) y en *Settings → Variables and secrets* agregar `GEMINI_API_KEY`, `GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_ANON_KEY` y `APP_SECRET` (una frase cualquiera, para cifrar los datos del navegador).

> ⚠️ Herramienta educativa. No reemplaza la asesoría de un profesional financiero.
