"""Identidad visual del Parcero Financiero: tema, CSS y piezas HTML."""

import gradio as gr

# ------------------------------------------------------------------ colores
TINTA = "#0f172a"        # texto principal (azul noche)
TINTA_2 = "#475569"      # texto secundario
TINTA_3 = "#64748b"      # texto tenue
MARCA = "#047857"        # verde esmeralda (marca)
MARCA_OSCURA = "#065f46"
FONDO = "#f5f7fa"
BORDE = "#e2e8f0"
SERIE = "#257de0"        # color de los datos en las gráficas (una sola serie)
FUENTE = "Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"

TEMA = gr.themes.Base(
    primary_hue=gr.themes.colors.emerald,
    neutral_hue=gr.themes.colors.slate,
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
    font_mono=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
    radius_size=gr.themes.sizes.radius_md,
    spacing_size=gr.themes.sizes.spacing_md,
).set(
    body_background_fill=FONDO,
    body_text_color=TINTA,
    body_text_color_subdued=TINTA_3,
    block_background_fill="#ffffff",
    block_border_color=BORDE,
    block_border_width="1px",
    block_radius="14px",
    block_shadow="0 1px 2px rgba(15, 23, 42, 0.04)",
    block_label_text_color=TINTA_2,
    block_label_text_weight="500",
    block_title_text_color=TINTA_2,
    block_title_text_weight="500",
    input_background_fill="#ffffff",
    input_border_color="#cbd5e1",
    input_border_color_focus=MARCA,
    input_radius="10px",
    button_border_width="1px",
    button_secondary_shadow="none",
    button_large_radius="10px",
    button_small_radius="8px",
    button_primary_background_fill=MARCA,
    button_primary_background_fill_hover=MARCA_OSCURA,
    button_primary_text_color="#ffffff",
    button_primary_border_color=MARCA,
    button_secondary_background_fill="#ffffff",
    button_secondary_background_fill_hover="#f1f5f9",
    button_secondary_border_color="#cbd5e1",
    button_secondary_text_color=TINTA,
    button_cancel_background_fill="#ffffff",
    button_cancel_background_fill_hover="#fef2f2",
    button_cancel_border_color="#fecaca",
    button_cancel_text_color="#b42318",
)

# La app usa siempre el modo claro: se fija ?__theme=light antes de que Gradio arranque.
HEAD = """
<script>
(function () {
  var u = new URL(window.location.href);
  if (u.searchParams.get("__theme") !== "light") {
    u.searchParams.set("__theme", "light");
    window.history.replaceState(null, "", u.toString());
  }
})();
</script>
<meta name="theme-color" content="#047857">
"""

LOGO = """
<svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true">
  <defs><linearGradient id="pfg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#059669"/><stop offset="1" stop-color="#065f46"/></linearGradient></defs>
  <rect width="40" height="40" rx="11" fill="url(#pfg)"/>
  <path d="M10 26.5 L17 19.5 L21.5 24 L30 15.5" fill="none" stroke="#fff" stroke-width="2.6"
        stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M24.5 15.5 H30 V21" fill="none" stroke="#fff" stroke-width="2.6"
        stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

MARCA_HTML = f"""
<div class="pf-brand">
  {LOGO}
  <div>
    <div class="pf-brand-name">Parcero Financiero</div>
    <div class="pf-brand-tag">Finanzas personales con inteligencia artificial</div>
  </div>
</div>
"""


def _icono(path: str) -> str:
    return (f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')


ICONO_CHAT = _icono('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>')
ICONO_CANDADO = _icono('<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>')
ICONO_GRAFICA = _icono('<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>')

HERO_HTML = f"""
<div class="pf-hero">
  <span class="pf-eyebrow">Proyecto · Inteligencia Artificial</span>
  <h1>Tus finanzas, claras y bajo control.</h1>
  <p class="pf-hero-lead">Registra tus gastos e ingresos como le hablarías a un amigo. El Parcero los
  organiza, te muestra en qué se te va la plata y te ayuda a ahorrar.</p>
  <ul class="pf-features">
    <li><span class="pf-feat-icon">{ICONO_CHAT}</span><div><b>IA que entiende cómo hablas</b>
      <span>“Almuerzo 18 mil y bus 2.950” o la foto de un recibo: listo.</span></div></li>
    <li><span class="pf-feat-icon">{ICONO_GRAFICA}</span><div><b>Balance y consejos personalizados</b>
      <span>Ve cuánto ahorras cada mes y recibe recomendaciones concretas.</span></div></li>
    <li><span class="pf-feat-icon">{ICONO_CANDADO}</span><div><b>Tus datos, protegidos</b>
      <span>Cada cuenta solo puede ver su propia información.</span></div></li>
  </ul>
</div>
"""

PIE_HTML = """
<div class="pf-footer">
  Herramienta educativa creada para la clase de Inteligencia Artificial. No reemplaza la asesoría de un
  profesional financiero.
</div>
"""

CSS = f"""
.gradio-container {{ max-width: 1180px !important; margin: 0 auto !important; padding-top: 8px !important; }}
footer {{ display: none !important; }}
.modebar-container {{ display: none !important; }}

/* ---------- encabezado ---------- */
#pf-header {{ align-items: center; padding: 14px 4px 18px; border-bottom: 1px solid {BORDE};
  margin-bottom: 22px; gap: 12px; }}
#pf-header > div {{ background: transparent !important; border: 0 !important; box-shadow: none !important; }}
.pf-brand {{ display: flex; align-items: center; gap: 12px; }}
.pf-brand svg {{ flex: none; width: 40px; height: 40px; }}
.pf-brand-name {{ font-size: 19px; font-weight: 700; color: {TINTA}; letter-spacing: -0.01em; line-height: 1.2; }}
.pf-brand-tag {{ font-size: 13px; color: {TINTA_3}; }}
#pf-user {{ display: flex; justify-content: flex-end; }}
.pf-user-chip {{ display: inline-flex; align-items: center; gap: 8px; padding: 6px 12px;
  border: 1px solid {BORDE}; border-radius: 999px; background: #fff; font-size: 13px; color: {TINTA_2}; }}
.pf-user-chip b {{ color: {TINTA}; font-weight: 600; }}
.pf-dot {{ width: 8px; height: 8px; border-radius: 50%; background: #0aac23; }}
.pf-dot.guest {{ background: #94a3b8; }}
#pf-salir {{ max-width: 170px; }}

/* ---------- inicio de sesión ---------- */
#pf-login {{ gap: 48px; align-items: center; padding: 12px 0 28px; }}
.pf-hero h1 {{ font-size: 40px; line-height: 1.12; letter-spacing: -0.025em; color: {TINTA};
  margin: 14px 0 14px; font-weight: 750; }}
.pf-hero-lead {{ font-size: 16.5px; line-height: 1.6; color: {TINTA_2}; margin: 0 0 26px; max-width: 520px; }}
.pf-eyebrow {{ display: inline-block; font-size: 12px; font-weight: 600; letter-spacing: 0.06em;
  text-transform: uppercase; color: {MARCA}; background: #ecfdf5; border: 1px solid #a7f3d0;
  padding: 4px 10px; border-radius: 999px; }}
.pf-features {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 16px; }}
.pf-features li {{ display: flex; gap: 14px; align-items: flex-start; }}
.pf-features b {{ display: block; color: {TINTA}; font-size: 15px; margin-bottom: 2px; }}
.pf-features span {{ color: {TINTA_2}; font-size: 14px; line-height: 1.5; }}
.pf-feat-icon {{ flex: none; width: 40px; height: 40px; border-radius: 10px; background: #ecfdf5;
  color: {MARCA} !important; display: grid; place-items: center; }}
#pf-login-card {{ background: #fff; border: 1px solid {BORDE}; border-radius: 18px; padding: 28px !important;
  box-shadow: 0 10px 30px -12px rgba(15, 23, 42, 0.18); }}
#pf-login-card .block {{ box-shadow: none; }}
.pf-card-title {{ font-size: 20px; font-weight: 700; color: {TINTA}; margin: 0 0 4px; }}
.pf-card-sub {{ font-size: 14px; color: {TINTA_3}; margin: 0 0 6px; }}
.pf-sep {{ display: flex; align-items: center; gap: 12px; color: {TINTA_3}; font-size: 12.5px; margin: 4px 0; }}
.pf-sep::before, .pf-sep::after {{ content: ""; flex: 1; height: 1px; background: {BORDE}; }}
.pf-nota {{ font-size: 12.5px; color: {TINTA_3}; text-align: center; }}

/* ---------- pestañas ---------- */
#pf-tabs button[role="tab"] {{ font-size: 14.5px; font-weight: 500; color: {TINTA_2}; padding: 10px 16px; }}
#pf-tabs button[role="tab"].selected {{ color: {MARCA}; font-weight: 600; }}

/* ---------- títulos de sección ---------- */
.pf-section h3 {{ font-size: 17px; font-weight: 650; color: {TINTA}; margin: 4px 0 2px; }}
.pf-section p {{ font-size: 14px; color: {TINTA_3}; margin: 0; }}

/* ---------- tarjetas de indicadores ---------- */
.pf-kpis {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }}
@media (max-width: 860px) {{ .pf-kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  #pf-login {{ flex-direction: column; }} .pf-hero h1 {{ font-size: 30px; }} }}
.pf-kpi {{ background: #fff; border: 1px solid {BORDE}; border-radius: 14px; padding: 16px 18px;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04); }}
.pf-kpi-label {{ font-size: 13px; font-weight: 500; color: {TINTA_3}; }}
.pf-kpi-value {{ font-size: 26px; font-weight: 700; color: {TINTA}; letter-spacing: -0.02em; margin: 6px 0 4px;
  white-space: nowrap; }}
.pf-kpi-sub {{ font-size: 12.5px; color: {TINTA_3}; }}
.pf-pill {{ display: inline-flex; align-items: center; gap: 5px; font-size: 12px; font-weight: 600;
  padding: 2px 9px; border-radius: 999px; }}
.pf-good {{ color: #006c10; background: #e8f7ea; }}
.pf-warn {{ color: #8a5a00; background: #fff6dd; }}
.pf-crit {{ color: #b42318; background: #fdecec; }}
.pf-neutral {{ color: {TINTA_2}; background: #f1f5f9; }}

.pf-panel {{ background: #fff; border: 1px solid {BORDE}; border-radius: 14px; padding: 16px 18px;
  margin-top: 14px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04); }}
.pf-budget-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
  font-size: 14px; color: {TINTA_2}; margin-bottom: 10px; flex-wrap: wrap; }}
.pf-budget-head b {{ color: {TINTA}; font-weight: 600; }}
.pf-track {{ height: 10px; background: #eef2f6; border-radius: 999px; overflow: hidden; }}
.pf-fill {{ height: 100%; border-radius: 999px; }}
.pf-fill.pf-good {{ background: #0aac23; }} .pf-fill.pf-warn {{ background: #fbb315; }}
.pf-fill.pf-crit {{ background: #dc3c3d; }}
.pf-budget-foot {{ margin-top: 10px; }}
.pf-insights {{ display: flex; gap: 28px; flex-wrap: wrap; font-size: 14px; color: {TINTA_2}; }}
.pf-insights b {{ color: {TINTA}; font-weight: 600; }}
.pf-empty {{ text-align: center; padding: 34px 18px; }}
.pf-empty b {{ display: block; font-size: 16px; color: {TINTA}; margin-bottom: 6px; }}
.pf-empty span {{ font-size: 14px; color: {TINTA_3}; }}

/* ---------- salidas de la IA ---------- */
.pf-output {{ border: none !important; background: transparent !important; box-shadow: none !important;
  padding: 0 !important; }}
.pf-output h3 {{ font-size: 16px !important; margin-top: 14px !important; }}
.pf-modelo {{ font-size: 12.5px; color: {TINTA_3}; }}

/* ---------- campos y botones ---------- */
.gradio-container input[type="text"], .gradio-container input[type="email"],
.gradio-container input[type="password"], .gradio-container input[type="number"],
.gradio-container textarea {{ border: 1px solid #cbd5e1 !important; background: #fff !important;
  border-radius: 10px !important; }}
.gradio-container input:focus, .gradio-container textarea:focus {{ border-color: {MARCA} !important;
  box-shadow: 0 0 0 3px rgba(4, 120, 87, 0.12) !important; }}
button.secondary {{ border: 1px solid #cbd5e1 !important; background: #fff !important; }}
button.secondary:hover {{ background: #f1f5f9 !important; }}
button.stop {{ border: 1px solid #fecaca !important; background: #fff !important; color: #b42318 !important; }}
button.stop:hover {{ background: #fef2f2 !important; }}
#pf-tarjetas {{ padding: 0 !important; border: none !important; background: transparent !important;
  box-shadow: none !important; }}
#pf-toolbar {{ align-items: flex-end; }}
#pf-btn-presupuesto {{ height: 42px; align-self: flex-end; margin-bottom: 10px; white-space: nowrap; }}
#pf-tarjetas > div, #pf-tarjetas .prose {{ padding: 0 !important; margin: 0 !important; }}
.pf-brand-tag {{ white-space: nowrap; }}
@media (max-width: 640px) {{
  #pf-header {{ flex-wrap: wrap; }}
  #pf-user {{ justify-content: flex-start; }}
  .pf-brand-tag {{ white-space: normal; }}
  .pf-kpi-value {{ font-size: 21px; }}
  .pf-hero h1 {{ font-size: 28px; }}
  #pf-login-card {{ padding: 18px !important; }}
  #pf-login {{ gap: 20px; }}
  .pf-features, .pf-eyebrow {{ display: none; }}
  .pf-hero-lead {{ margin-bottom: 0; font-size: 15px; }}
}}
.gradio-container table td {{ font-variant-numeric: tabular-nums; }}

/* ---------- varios ---------- */
.pf-hint {{ font-size: 12.5px; color: {TINTA_3}; }}
#pf-acciones {{ gap: 10px; }}
#pf-acciones button {{ flex: none !important; width: auto !important; min-width: 0 !important; }}
.pf-footer {{ margin-top: 36px; padding: 18px 0 8px; border-top: 1px solid {BORDE}; text-align: center;
  font-size: 12.5px; color: {TINTA_3}; }}
"""


def _siempre_claro(tema):
    """Copia los valores claros en las variables *_dark: la app se ve igual con el sistema en modo oscuro."""
    for nombre in list(vars(tema)):
        if nombre.endswith("_dark") and hasattr(tema, nombre[:-5]):
            setattr(tema, nombre, getattr(tema, nombre[:-5]))
    return tema


TEMA = _siempre_claro(TEMA)
CSS += """
.dark, .dark body, .dark .gradio-container { color-scheme: light; }
"""
