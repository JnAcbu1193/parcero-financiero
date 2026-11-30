# Plan: Parcero Financiero 🧾💰

App web de IA que registra gastos (texto o foto de recibo), los clasifica,
muestra gráficas y da consejos de ahorro en tono colombiano.

## Funciones
- Base: registrar gastos e ingresos (texto / foto), clasificación automática, resumen con gráficas, consejos con IA.
- Extras: "¿Lo compro o no?", presupuesto y retos, exportar CSV.

## Arquitectura
Gradio (interfaz) → Python → IA con cadena de respaldo → datos en Supabase (con cuenta) o en el navegador (modo invitado).

### Cadena de respaldo de modelos (fallback)
Modelos verificados en el plan gratuito (29-nov-2026):

| Orden | Proveedor | Modelo | Texto | Foto | Tiempo de prueba |
|---|---|---|---|---|---|
| 1 | Gemini | gemini-3.5-flash | ✅ | ✅ (leyó recibo de prueba) | ~1 s |
| 2 | Gemini | gemini-3.5-flash-lite | ✅ | se asume (misma familia) | ~0,6 s |
| 3 | Groq | qwen/qwen3.8-27b | ✅ | ✅ (leyó un recibo de prueba) | ~2 s |
| 4 | Groq | openai/gpt-oss-120b | ✅ | ❌ | ~1 s |
| 5 | OpenRouter | (modelo `:free`, opcional) | ✅ | según modelo | — |
| — | Mensaje amable si todos fallan | | | | |

Descartados: gemini-3.8-flash (tardó casi 6 minutos en responder), gemini-2.5-flash (ya no disponible).
Cada llamada tiene un límite de 15 s; si se pasa, se salta al siguiente modelo.

Se pasa al siguiente ante: límite de cuota (429), error del servidor, timeout o respuesta inválida.
Para fotos solo se usan modelos con visión; si ninguno funciona se pide escribir el gasto.
Cada respuesta muestra qué modelo respondió. Los modelos son configurables por variables de entorno.

## Tecnologías
Python 3.12 · Gradio · google-genai · openai (para Groq/OpenRouter) · pandas · Plotly · Hugging Face Spaces · GitHub

## Fases
| Fase | Qué se hace | Estado |
|---|---|---|
| 0. Preparación | Python, entorno, librerías, claves, cuentas | ✅ |
| 1. Cerebro de IA | Extracción de gastos + cadena de respaldo | ✅ |
| 2. Interfaz | Pestañas Registrar / Mis gastos / Consejos | ✅ |
| 3. Análisis | Gráficas, totales, consejos | ✅ |
| 4. Extras | ¿Lo compro o no?, presupuesto, exportar | ✅ |
| 4c. Ingresos | Registrar ingresos, balance y % de ahorro; tabla `ingresos` en Supabase | ✅ probado con el proyecto real |
| 4b. Base de datos | Supabase: cuentas, gastos en la nube, RLS + modo invitado | ✅ probado con el proyecto real |
| 5. Publicación | Render (gratis; HF Spaces ahora exige PRO para Gradio) | 🔄 |
| 6. Entrega | README, capturas, demo | ⏳ |

## Riesgos
- IA lee mal un recibo → el usuario confirma/corrige antes de guardar.
- Límites gratuitos → cadena de respaldo.
- Filtración de claves → .env local y Secrets en Hugging Face.
- Consejos financieros → aviso de herramienta educativa.
