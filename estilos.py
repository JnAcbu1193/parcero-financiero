"""Identidad visual del Parcero Financiero: tema oscuro "noche y menta", CSS y piezas HTML."""

import inspect

import gradio as gr

# ------------------------------------------------------------------ colores
FONDO = "#0b0f1f"        # azul noche profundo
SUPERFICIE = "#121833"   # tarjetas
SUPERFICIE_2 = "#1a2142" # campos / hover
BORDE = "rgba(255, 255, 255, 0.08)"
BORDE_FUERTE = "rgba(255, 255, 255, 0.14)"
TINTA = "#f1f4fb"        # texto principal
TINTA_2 = "#b6bfd8"      # texto secundario
TINTA_3 = "#8a94b3"      # texto tenue
MENTA = "#34d399"        # marca: menta brillante
MENTA_OSCURA = "#10b981"
ORO = "#fbbf24"          # acento cálido (plata, logros)
VIOLETA = "#a78bfa"      # acento juguetón
SERIE = "#10b981"        # color de datos en las gráficas (validado sobre SUPERFICIE)
FUENTE = "'Plus Jakarta Sans', Inter, system-ui, -apple-system, 'Segoe UI', sans-serif"

# Escala neutra azul-noche para que los valores por defecto del modo oscuro de Gradio combinen.
NOCHE = gr.themes.Color(
    c50="#f4f6fb", c100="#e6eaf4", c200="#c9d1e6", c300="#a3aecb", c400="#7a86a8", c500="#5a6587",
    c600="#3a4366", c700="#2a3254", c800="#1a2142", c900="#121833", c950="#0b0f1f", name="noche",
)

_VALORES = dict(
    body_background_fill=FONDO,
    body_text_color=TINTA,
    body_text_color_subdued=TINTA_3,
    background_fill_primary=SUPERFICIE,
    background_fill_secondary=SUPERFICIE_2,
    border_color_primary=BORDE,
    color_accent=MENTA,
    color_accent_soft="rgba(52, 211, 153, 0.12)",
    link_text_color=MENTA,
    link_text_color_hover=ORO,
    block_background_fill=SUPERFICIE,
    block_border_color=BORDE,
    block_border_width="1px",
    block_radius="18px",
    block_shadow="0 10px 30px -18px rgba(0, 0, 0, 0.7)",
    block_label_background_fill="transparent",
    block_label_text_color=TINTA_2,
    block_label_text_weight="600",
    block_title_text_color=TINTA_2,
    block_title_text_weight="600",
    panel_background_fill=SUPERFICIE,
    panel_border_color=BORDE,
    input_background_fill=SUPERFICIE_2,
    input_background_fill_focus=SUPERFICIE_2,
    input_border_color=BORDE_FUERTE,
    input_border_color_focus=MENTA,
    input_placeholder_color="#6b7596",
    input_radius="12px",
    table_even_background_fill=SUPERFICIE,
    table_odd_background_fill="#151c3a",
    table_border_color=BORDE,
    table_row_focus="rgba(52, 211, 153, 0.10)",
    checkbox_label_background_fill=SUPERFICIE_2,
    button_border_width="1px",
    button_large_radius="14px",
    button_small_radius="10px",
    button_primary_background_fill=f"linear-gradient(135deg, {MENTA} 0%, {MENTA_OSCURA} 100%)",
    button_primary_background_fill_hover=f"linear-gradient(135deg, #6ee7b7 0%, {MENTA} 100%)",
    button_primary_text_color="#04261a",
    button_primary_border_color="transparent",
    button_primary_shadow="0 8px 24px -8px rgba(52, 211, 153, 0.55)",
    button_secondary_background_fill="rgba(255, 255, 255, 0.04)",
    button_secondary_background_fill_hover="rgba(255, 255, 255, 0.09)",
    button_secondary_border_color=BORDE_FUERTE,
    button_secondary_text_color=TINTA,
    button_secondary_shadow="none",
    button_cancel_background_fill="rgba(248, 113, 113, 0.08)",
    button_cancel_background_fill_hover="rgba(248, 113, 113, 0.16)",
    button_cancel_border_color="rgba(248, 113, 113, 0.35)",
    button_cancel_text_color="#fca5a5",
)

# La app siempre se ve en modo oscuro: los mismos valores para *_dark y para el modo base.
TEMA = gr.themes.Base(
    primary_hue=gr.themes.colors.emerald,
    secondary_hue=gr.themes.colors.amber,
    neutral_hue=NOCHE,
    font=[gr.themes.GoogleFont("Plus Jakarta Sans"), "system-ui", "sans-serif"],
    font_mono=[gr.themes.GoogleFont("JetBrains Mono"), "monospace"],
    radius_size=gr.themes.sizes.radius_lg,
    spacing_size=gr.themes.sizes.spacing_md,
)
_PARAMS = inspect.signature(TEMA.set).parameters
TEMA = TEMA.set(**_VALORES, **{f"{k}_dark": v for k, v in _VALORES.items() if f"{k}_dark" in _PARAMS})

# Se fija ?__theme=dark antes de que Gradio arranque.
HEAD = """
<script>
(function () {
  var u = new URL(window.location.href);
  if (u.searchParams.get("__theme") !== "dark") {
    u.searchParams.set("__theme", "dark");
    window.history.replaceState(null, "", u.toString());
  }
})();
</script>
<meta name="theme-color" content="#0b0f1f">
"""

LOGO = """
<svg width="44" height="44" viewBox="0 0 44 44" aria-hidden="true">
  <defs><linearGradient id="pfg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#34d399"/><stop offset="1" stop-color="#0d9488"/></linearGradient></defs>
  <rect width="44" height="44" rx="13" fill="url(#pfg)"/>
  <path d="M11 29 L18.5 21.5 L23.5 26.5 L33 17" fill="none" stroke="#04261a" stroke-width="2.8"
        stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M27 17 H33 V23" fill="none" stroke="#04261a" stroke-width="2.8"
        stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="34" cy="10" r="4" fill="#fbbf24"/>
</svg>
"""

MARCA_HTML = f"""
<div class="pf-brand">
  {LOGO}
  <div>
    <div class="pf-brand-name">Parcero <span>Financiero</span></div>
    <div class="pf-brand-tag">Tu plata, clarita y con buena vibra</div>
  </div>
</div>
"""

HERO_HTML = """
<div class="pf-hero">
  <span class="pf-eyebrow">✨ Finanzas personales con IA</span>
  <h1>Ponle orden a tu plata <span class="pf-grad">sin morir en el intento.</span></h1>
  <p class="pf-hero-lead">Cuéntale al Parcero en qué gastaste, como le hablarías a un amigo. Él lo organiza,
  te muestra para dónde se va la plata y te reta a ahorrar más cada mes.</p>
  <ul class="pf-features">
    <li><span class="pf-feat-icon">💬</span><div><b>Habla normal, nosotros entendemos</b>
      <span>“Almuerzo 18 mil y bus 2.950” o la foto de un recibo: listo.</span></div></li>
    <li><span class="pf-feat-icon">📈</span><div><b>Tu balance, en un vistazo</b>
      <span>Cuánto entra, cuánto sale y cuánto estás ahorrando.</span></div></li>
    <li><span class="pf-feat-icon">🎯</span><div><b>Retos y consejos a tu medida</b>
      <span>Un reto semanal y una segunda opinión antes de comprar por impulso.</span></div></li>
  </ul>
  <div class="pf-hero-stats">
    <div><b>10 s</b><span>para registrar un gasto</span></div>
    <div><b>100 %</b><span>en pesos colombianos</span></div>
    <div><b>🔒</b><span>tus datos solo son tuyos</span></div>
  </div>
</div>
"""

PIE_HTML = """
<div class="pf-footer">
  Hecho con 💚 para la clase de Inteligencia Artificial · Herramienta educativa, no reemplaza la asesoría de un
  profesional financiero.
</div>
"""

CSS = f"""
/* ---------- base y fondo animado ---------- */
:root, .dark {{ color-scheme: dark; }}
html, body {{ overflow-x: hidden; }}
body, gradio-app {{ background: {FONDO} !important; }}
gradio-app::before {{ content: ""; position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background:
    radial-gradient(38vmax 38vmax at 12% 8%, rgba(52, 211, 153, 0.16), transparent 60%),
    radial-gradient(34vmax 34vmax at 92% 18%, rgba(167, 139, 250, 0.14), transparent 60%),
    radial-gradient(30vmax 30vmax at 60% 105%, rgba(251, 191, 36, 0.09), transparent 60%);
  animation: pf-flota 22s ease-in-out infinite alternate; }}
@keyframes pf-flota {{ from {{ transform: translate3d(0, 0, 0); }} to {{ transform: translate3d(-3vmax, 2vmax, 0) scale(1.05); }} }}
@keyframes pf-entra {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pf-brillo {{ from {{ background-position: -200% 0; }} to {{ background-position: 200% 0; }} }}
@media (prefers-reduced-motion: reduce) {{ *, *::before {{ animation: none !important; transition: none !important; }} }}

.gradio-container {{ max-width: 1180px !important; margin: 0 auto !important; padding-top: 8px !important;
  position: relative; z-index: 1; background: transparent !important; }}
footer {{ display: none !important; }}
.modebar-container {{ display: none !important; }}
::selection {{ background: rgba(52, 211, 153, 0.35); }}

/* ---------- encabezado ---------- */
#pf-header {{ align-items: center; padding: 14px 4px 18px; border-bottom: 1px solid {BORDE};
  margin-bottom: 26px; gap: 12px; }}
#pf-header > div {{ background: transparent !important; border: 0 !important; box-shadow: none !important; }}
.pf-brand {{ display: flex; align-items: center; gap: 12px; }}
.pf-brand svg {{ flex: none; width: 44px; height: 44px; filter: drop-shadow(0 6px 16px rgba(52, 211, 153, 0.35)); }}
.pf-brand-name {{ font-size: 20px; font-weight: 800; color: {TINTA}; letter-spacing: -0.02em; line-height: 1.2; }}
.pf-brand-name span {{ color: {MENTA}; }}
.pf-brand-tag {{ font-size: 13px; color: {TINTA_3}; white-space: nowrap; }}
#pf-user {{ display: flex; justify-content: flex-end; }}
.pf-user-chip {{ display: inline-flex; align-items: center; gap: 8px; padding: 7px 14px;
  border: 1px solid {BORDE_FUERTE}; border-radius: 999px; background: rgba(255, 255, 255, 0.04);
  backdrop-filter: blur(8px); font-size: 13px; color: {TINTA_2}; }}
.pf-user-chip b {{ color: {TINTA}; font-weight: 600; white-space: nowrap; }}
.pf-dot {{ width: 8px; height: 8px; border-radius: 50%; background: {MENTA};
  box-shadow: 0 0 0 4px rgba(52, 211, 153, 0.18); }}
.pf-dot.guest {{ background: {ORO}; box-shadow: 0 0 0 4px rgba(251, 191, 36, 0.18); }}
#pf-salir {{ max-width: 170px; }}

/* ---------- inicio de sesión ---------- */
#pf-login {{ gap: 56px; align-items: center; padding: 18px 0 32px; }}
.pf-hero {{ animation: pf-entra 0.6s ease both; }}
.pf-hero h1 {{ font-size: 46px; line-height: 1.08; letter-spacing: -0.035em; color: {TINTA};
  margin: 16px 0 16px; font-weight: 800; }}
.pf-grad {{ background: linear-gradient(100deg, {MENTA} 0%, #a7f3d0 40%, {ORO} 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent; }}
.pf-hero-lead {{ font-size: 17px; line-height: 1.65; color: {TINTA_2}; margin: 0 0 28px; max-width: 540px; }}
.pf-eyebrow {{ display: inline-block; font-size: 12.5px; font-weight: 700; letter-spacing: 0.04em;
  color: {MENTA}; background: rgba(52, 211, 153, 0.10); border: 1px solid rgba(52, 211, 153, 0.30);
  padding: 5px 12px; border-radius: 999px; }}
.pf-features {{ list-style: none; padding: 0; margin: 0; display: grid; gap: 18px; }}
.pf-features li {{ display: flex; gap: 14px; align-items: flex-start; }}
.pf-features b {{ display: block; color: {TINTA}; font-size: 15.5px; margin-bottom: 2px; }}
.pf-features span {{ color: {TINTA_2}; font-size: 14px; line-height: 1.5; }}
.pf-feat-icon {{ flex: none; width: 44px; height: 44px; border-radius: 14px; font-size: 21px;
  background: linear-gradient(135deg, rgba(52, 211, 153, 0.18), rgba(167, 139, 250, 0.14));
  border: 1px solid {BORDE_FUERTE}; display: grid; place-items: center; }}
.pf-hero-stats {{ display: flex; gap: 28px; margin-top: 30px; padding-top: 22px; border-top: 1px solid {BORDE};
  flex-wrap: wrap; }}
.pf-hero-stats b {{ display: block; font-size: 22px; font-weight: 800; color: {ORO}; letter-spacing: -0.02em; }}
.pf-hero-stats span {{ font-size: 12.5px; color: {TINTA_3}; }}
#pf-login-card {{ background: linear-gradient(180deg, rgba(26, 33, 66, 0.85), rgba(18, 24, 51, 0.85)) !important;
  border: 1px solid {BORDE_FUERTE}; border-radius: 24px; padding: 30px !important; backdrop-filter: blur(14px);
  box-shadow: 0 30px 80px -30px rgba(0, 0, 0, 0.8), inset 0 1px 0 rgba(255, 255, 255, 0.06);
  animation: pf-entra 0.6s 0.1s ease both; }}
#pf-login-card .block {{ box-shadow: none; background: transparent !important; border: 0 !important; }}
.pf-card-title {{ font-size: 24px; font-weight: 800; color: {TINTA}; margin: 0 0 4px; letter-spacing: -0.02em; }}
.pf-card-sub {{ font-size: 14px; color: {TINTA_3}; margin: 0 0 8px; }}
.pf-sep {{ display: flex; align-items: center; gap: 12px; color: {TINTA_3}; font-size: 12.5px; margin: 4px 0; }}
.pf-sep::before, .pf-sep::after {{ content: ""; flex: 1; height: 1px; background: {BORDE_FUERTE}; }}
.pf-nota {{ font-size: 12.5px; color: {TINTA_3}; text-align: center; }}

/* ---------- pestañas (estilo píldora) ---------- */
#pf-tabs > .tab-wrapper, #pf-tabs [role="tablist"] {{ border: 0 !important; }}
#pf-tabs [role="tablist"] {{ display: inline-flex; gap: 4px; padding: 5px; border-radius: 16px;
  background: rgba(255, 255, 255, 0.04); border: 1px solid {BORDE} !important; margin-bottom: 18px; }}
#pf-tabs button[role="tab"] {{ font-size: 14.5px; font-weight: 600; color: {TINTA_2}; padding: 9px 18px;
  border-radius: 12px !important; border: 0 !important; height: auto !important; line-height: 1.3;
  transition: background 0.2s, color 0.2s; }}
#pf-tabs button[role="tab"]:hover {{ color: {TINTA}; background: rgba(255, 255, 255, 0.05); }}
#pf-tabs button[role="tab"].selected {{ color: #04261a; background: linear-gradient(135deg, {MENTA}, {MENTA_OSCURA});
  box-shadow: 0 6px 18px -6px rgba(52, 211, 153, 0.6); }}
#pf-tabs button[role="tab"].selected::after {{ display: none !important; }}
.tabitem {{ animation: pf-entra 0.35s ease both; border: 0 !important; background: transparent !important; }}

/* ---------- títulos de sección ---------- */
.pf-section h3 {{ font-size: 21px; font-weight: 800; color: {TINTA}; margin: 4px 0 4px; letter-spacing: -0.02em; }}
.pf-section p {{ font-size: 14.5px; color: {TINTA_3}; margin: 0; }}

/* ---------- tarjetas de indicadores ---------- */
.pf-kpis {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }}
@media (max-width: 860px) {{ .pf-kpis {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  #pf-login {{ flex-direction: column; }} .pf-hero h1 {{ font-size: 34px; }} }}
.pf-kpi {{ position: relative; overflow: hidden; background: linear-gradient(180deg, #161d3d, {SUPERFICIE});
  border: 1px solid {BORDE}; border-radius: 18px; padding: 18px 18px 16px;
  transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
  animation: pf-entra 0.45s ease both; }}
.pf-kpi:nth-child(2) {{ animation-delay: 0.05s; }} .pf-kpi:nth-child(3) {{ animation-delay: 0.1s; }}
.pf-kpi:nth-child(4) {{ animation-delay: 0.15s; }}
.pf-kpi:hover {{ transform: translateY(-3px); border-color: rgba(52, 211, 153, 0.35);
  box-shadow: 0 18px 40px -20px rgba(52, 211, 153, 0.45); }}
.pf-kpi::before {{ content: ""; position: absolute; inset: 0 0 auto 0; height: 3px; background: var(--pf-acento, {MENTA}); opacity: 0.9; }}
.pf-kpi.ingresos {{ --pf-acento: {MENTA}; }} .pf-kpi.gastos {{ --pf-acento: #f87171; }}
.pf-kpi.balance {{ --pf-acento: {VIOLETA}; }} .pf-kpi.ahorro {{ --pf-acento: {ORO}; }}
.pf-kpi-top {{ display: flex; align-items: center; justify-content: space-between; }}
.pf-kpi-label {{ font-size: 13px; font-weight: 600; color: {TINTA_3}; text-transform: uppercase; letter-spacing: 0.05em; }}
.pf-kpi-emoji {{ font-size: 18px; width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center;
  background: rgba(255, 255, 255, 0.05); }}
.pf-kpi-value {{ font-size: 28px; font-weight: 800; color: {TINTA}; letter-spacing: -0.03em; margin: 8px 0 6px;
  white-space: nowrap; font-variant-numeric: tabular-nums; }}
.pf-kpi-sub {{ font-size: 12.5px; color: {TINTA_3}; }}
.pf-pill {{ display: inline-flex; align-items: center; gap: 5px; font-size: 12px; font-weight: 700;
  padding: 3px 10px; border-radius: 999px; }}
.pf-good {{ color: #6ee7b7; background: rgba(52, 211, 153, 0.14); }}
.pf-warn {{ color: #fcd34d; background: rgba(251, 191, 36, 0.14); }}
.pf-crit {{ color: #fca5a5; background: rgba(248, 113, 113, 0.14); }}
.pf-neutral {{ color: {TINTA_2}; background: rgba(255, 255, 255, 0.06); }}

/* ---------- mensaje del Parcero ---------- */
.pf-animo {{ display: flex; align-items: center; gap: 14px; margin-bottom: 14px; padding: 14px 18px;
  border-radius: 18px; border: 1px solid rgba(167, 139, 250, 0.28);
  background: linear-gradient(110deg, rgba(167, 139, 250, 0.14), rgba(52, 211, 153, 0.10));
  animation: pf-entra 0.4s ease both; }}
.pf-animo-emoji {{ font-size: 28px; line-height: 1; }}
.pf-animo b {{ display: block; color: {TINTA}; font-size: 15px; }}
.pf-animo span {{ color: {TINTA_2}; font-size: 13.5px; }}

.pf-panel {{ background: {SUPERFICIE}; border: 1px solid {BORDE}; border-radius: 18px; padding: 16px 18px;
  margin-top: 14px; }}
.pf-budget-head {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12px;
  font-size: 14px; color: {TINTA_2}; margin-bottom: 12px; flex-wrap: wrap; }}
.pf-budget-head b {{ color: {TINTA}; font-weight: 700; }}
.pf-track {{ height: 12px; background: rgba(255, 255, 255, 0.06); border-radius: 999px; overflow: hidden; }}
.pf-fill {{ height: 100%; border-radius: 999px; background-size: 200% 100% !important;
  animation: pf-brillo 3s linear infinite; }}
.pf-fill.pf-good {{ background: linear-gradient(90deg, {MENTA_OSCURA}, #6ee7b7, {MENTA_OSCURA}); }}
.pf-fill.pf-warn {{ background: linear-gradient(90deg, #f59e0b, #fde68a, #f59e0b); }}
.pf-fill.pf-crit {{ background: linear-gradient(90deg, #ef4444, #fca5a5, #ef4444); }}
.pf-budget-foot {{ margin-top: 12px; }}
.pf-insights {{ display: flex; gap: 28px; flex-wrap: wrap; font-size: 14px; color: {TINTA_2}; }}
.pf-insights b {{ color: {TINTA}; font-weight: 700; }}
.pf-empty {{ text-align: center; padding: 40px 18px; }}
.pf-empty .pf-empty-emoji {{ font-size: 40px; display: block; margin-bottom: 8px; }}
.pf-empty b {{ display: block; font-size: 17px; color: {TINTA}; margin-bottom: 6px; }}
.pf-empty span {{ font-size: 14px; color: {TINTA_3}; }}

/* ---------- salidas de la IA ---------- */
.pf-output {{ border: none !important; background: transparent !important; box-shadow: none !important;
  padding: 0 !important; }}
.pf-output .prose:not(:empty) {{ background: {SUPERFICIE};
  border: 1px solid {BORDE}; border-left: 3px solid {MENTA}; border-radius: 16px; padding: 18px 22px !important; }}
.pf-output h3 {{ font-size: 16px !important; margin-top: 14px !important; color: {ORO} !important; }}
.pf-modelo {{ font-size: 12.5px; color: {TINTA_3}; }}

/* ---------- campos y botones ---------- */
.gradio-container input[type="text"], .gradio-container input[type="email"],
.gradio-container input[type="password"], .gradio-container input[type="number"],
.gradio-container textarea {{ border: 1px solid {BORDE_FUERTE} !important; background: {SUPERFICIE_2} !important;
  border-radius: 12px !important; color: {TINTA} !important; }}
.gradio-container input:focus, .gradio-container textarea:focus {{ border-color: {MENTA} !important;
  box-shadow: 0 0 0 4px rgba(52, 211, 153, 0.15) !important; }}
button {{ transition: transform 0.15s ease, box-shadow 0.2s ease, background 0.2s ease !important; }}
button.primary {{ font-weight: 700 !important; }}
button.primary:hover {{ transform: translateY(-1px); box-shadow: 0 12px 30px -10px rgba(52, 211, 153, 0.7) !important; }}
button.primary:active, button.secondary:active {{ transform: translateY(0) scale(0.98); }}
button.secondary {{ border: 1px solid {BORDE_FUERTE} !important; background: rgba(255, 255, 255, 0.04) !important;
  color: {TINTA} !important; }}
button.secondary:hover {{ background: rgba(255, 255, 255, 0.09) !important; }}
button.stop {{ border: 1px solid rgba(248, 113, 113, 0.35) !important; background: rgba(248, 113, 113, 0.08) !important;
  color: #fca5a5 !important; }}
button.stop:hover {{ background: rgba(248, 113, 113, 0.16) !important; }}
#pf-tarjetas {{ padding: 0 !important; border: none !important; background: transparent !important;
  box-shadow: none !important; }}
#pf-toolbar {{ align-items: flex-end; }}
#pf-btn-presupuesto {{ height: 42px; align-self: flex-end; margin-bottom: 10px; white-space: nowrap; }}
#pf-tarjetas > div, #pf-tarjetas .prose {{ padding: 0 !important; margin: 0 !important; }}
.gradio-container table td {{ font-variant-numeric: tabular-nums; }}
.gradio-container .examples button, .gradio-container .gallery-item {{ border-radius: 999px !important;
  background: rgba(255, 255, 255, 0.04) !important; border: 1px solid {BORDE_FUERTE} !important; color: {TINTA_2} !important; }}
.gradio-container .examples button:hover, .gradio-container .gallery-item:hover {{
  border-color: {MENTA} !important; color: {TINTA} !important; }}

@media (max-width: 640px) {{
  #pf-header {{ flex-wrap: wrap !important; }}
  #pf-header > div {{ flex: 1 1 100% !important; min-width: 0 !important; }}
  #pf-header > button {{ flex: 0 0 auto !important; }}
  #pf-user {{ justify-content: flex-start; }}
  .pf-brand-tag {{ white-space: normal; }}
  .pf-kpi-value {{ font-size: 22px; }}
  .pf-hero h1 {{ font-size: 30px; }}
  #pf-login-card {{ padding: 20px !important; }}
  #pf-login {{ gap: 22px; }}
  .pf-features, .pf-eyebrow, .pf-hero-stats {{ display: none; }}
  .pf-hero-lead {{ margin-bottom: 0; font-size: 15px; }}
  #pf-tabs [role="tablist"] {{ display: flex; overflow-x: auto; }}
  #pf-tabs button[role="tab"] {{ padding: 8px 12px; font-size: 13.5px; white-space: nowrap; }}
}}

/* ---------- varios ---------- */
.pf-hint {{ font-size: 12.5px; color: {TINTA_3}; }}
#pf-acciones {{ gap: 10px; }}
#pf-acciones button {{ flex: none !important; width: auto !important; min-width: 0 !important; }}
.pf-footer {{ margin-top: 40px; padding: 20px 0 8px; border-top: 1px solid {BORDE}; text-align: center;
  font-size: 12.5px; color: {TINTA_3}; }}
"""
