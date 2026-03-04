"""
report_generator.py – Genera reportes HTML autocontenidos y visualmente ricos.

Características:
  • Dashboard con métricas clave (total, passed, failed, skipped, duración)
  • Gráfico donut SVG con porcentajes
  • Tabla detallada de tests con filtros por estado
  • Screenshots embebidos en base64 (expandibles)
  • Tracebacks colapsables
  • Información del entorno de ejecución
  • 100% autocontenido (sin dependencias externas de CSS/JS)
"""

import os
import platform
from datetime import datetime
from jinja2 import Template
from config.config import Config
from utils.report_data import SuiteResult
from utils.logger import Logger

logger = Logger.get_logger("report_generator")

# ═══════════════════════════════════════════════════════════════
#  TEMPLATE HTML (Jinja2, embebido)
# ═══════════════════════════════════════════════════════════════

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{ suite.suite_name }} – Reporte de Pruebas</title>
<style>
  :root {
    --c-bg: #0f1117;
    --c-card: #1a1d27;
    --c-border: #2a2d3a;
    --c-text: #e4e6ef;
    --c-muted: #8b8fa3;
    --c-pass: #22c55e;
    --c-pass-bg: rgba(34,197,94,.12);
    --c-fail: #ef4444;
    --c-fail-bg: rgba(239,68,68,.12);
    --c-skip: #f59e0b;
    --c-skip-bg: rgba(245,158,11,.12);
    --c-error: #a855f7;
    --c-error-bg: rgba(168,85,247,.12);
    --c-accent: #6366f1;
    --radius: 10px;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  body { font-family:'Segoe UI',system-ui,-apple-system,sans-serif; background:var(--c-bg); color:var(--c-text); line-height:1.6; }

  /* ── Layout ─────────────────────────────── */
  .container { max-width:1200px; margin:0 auto; padding:24px 20px; }
  header { text-align:center; padding:32px 0 16px; }
  header h1 { font-size:1.8rem; font-weight:700; }
  header p { color:var(--c-muted); font-size:.9rem; margin-top:4px; }
  .badge { display:inline-block; padding:3px 14px; border-radius:20px; font-size:.8rem; font-weight:600; margin-top:10px; }
  .badge.passed { background:var(--c-pass-bg); color:var(--c-pass); }
  .badge.failed { background:var(--c-fail-bg); color:var(--c-fail); }

  /* ── Dashboard cards ────────────────────── */
  .dashboard { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); gap:14px; margin:24px 0; }
  .metric-card { background:var(--c-card); border:1px solid var(--c-border); border-radius:var(--radius); padding:18px; text-align:center; }
  .metric-card .value { font-size:2rem; font-weight:700; }
  .metric-card .label { font-size:.8rem; color:var(--c-muted); text-transform:uppercase; letter-spacing:.5px; margin-top:2px; }
  .metric-card.pass .value { color:var(--c-pass); }
  .metric-card.fail .value { color:var(--c-fail); }
  .metric-card.skip .value { color:var(--c-skip); }
  .metric-card.error .value { color:var(--c-error); }

  /* ── Donut chart ────────────────────────── */
  .chart-section { display:flex; justify-content:center; align-items:center; gap:32px; margin:28px 0; flex-wrap:wrap; }
  .donut-chart svg { width:180px; height:180px; }
  .chart-legend { display:flex; flex-direction:column; gap:8px; }
  .legend-item { display:flex; align-items:center; gap:8px; font-size:.85rem; }
  .legend-dot { width:12px; height:12px; border-radius:3px; }

  /* ── Filters ────────────────────────────── */
  .filters { display:flex; gap:8px; margin:20px 0; flex-wrap:wrap; }
  .filter-btn { background:var(--c-card); border:1px solid var(--c-border); color:var(--c-muted); padding:6px 16px; border-radius:20px; cursor:pointer; font-size:.82rem; transition:all .2s; }
  .filter-btn:hover, .filter-btn.active { background:var(--c-accent); color:#fff; border-color:var(--c-accent); }

  /* ── Test table ─────────────────────────── */
  .test-table { width:100%; border-collapse:separate; border-spacing:0; background:var(--c-card); border:1px solid var(--c-border); border-radius:var(--radius); overflow:hidden; margin-bottom:24px; }
  .test-table th { background:#14161f; padding:12px 16px; text-align:left; font-size:.78rem; text-transform:uppercase; letter-spacing:.5px; color:var(--c-muted); }
  .test-table td { padding:12px 16px; border-top:1px solid var(--c-border); font-size:.88rem; vertical-align:top; }
  .test-table tr.row-passed td:first-child { border-left:3px solid var(--c-pass); }
  .test-table tr.row-failed td:first-child { border-left:3px solid var(--c-fail); }
  .test-table tr.row-skipped td:first-child { border-left:3px solid var(--c-skip); }
  .test-table tr.row-error td:first-child { border-left:3px solid var(--c-error); }
  .status-pill { display:inline-block; padding:2px 10px; border-radius:12px; font-size:.75rem; font-weight:600; text-transform:uppercase; }
  .status-pill.passed { background:var(--c-pass-bg); color:var(--c-pass); }
  .status-pill.failed { background:var(--c-fail-bg); color:var(--c-fail); }
  .status-pill.skipped { background:var(--c-skip-bg); color:var(--c-skip); }
  .status-pill.error { background:var(--c-error-bg); color:var(--c-error); }
  .test-name { font-weight:500; }
  .test-class { font-size:.78rem; color:var(--c-muted); margin-top:2px; }
  .duration { font-variant-numeric:tabular-nums; color:var(--c-muted); white-space:nowrap; }
  .markers { display:flex; gap:4px; flex-wrap:wrap; }
  .marker-tag { background:rgba(99,102,241,.15); color:var(--c-accent); font-size:.7rem; padding:1px 8px; border-radius:10px; }

  /* ── Expandable details ─────────────────── */
  .detail-toggle { cursor:pointer; color:var(--c-accent); font-size:.8rem; display:inline-flex; align-items:center; gap:4px; }
  .detail-toggle:hover { text-decoration:underline; }
  .detail-content { display:none; margin-top:8px; }
  .detail-content.open { display:block; }
  .traceback-box { background:#11131a; border:1px solid var(--c-border); border-radius:6px; padding:12px; font-family:'Fira Code',monospace; font-size:.78rem; color:#f87171; overflow-x:auto; white-space:pre-wrap; word-break:break-word; max-height:300px; overflow-y:auto; margin-top:6px; }
  .screenshot-box { margin-top:8px; }
  .screenshot-box img { max-width:100%; border-radius:6px; border:1px solid var(--c-border); }

  /* ── Environment ────────────────────────── */
  .env-section { background:var(--c-card); border:1px solid var(--c-border); border-radius:var(--radius); padding:20px; margin-top:20px; }
  .env-section h3 { font-size:.9rem; margin-bottom:12px; color:var(--c-muted); }
  .env-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:8px; }
  .env-item { font-size:.83rem; }
  .env-item span { color:var(--c-muted); }

  /* ── Footer ─────────────────────────────── */
  footer { text-align:center; padding:28px 0 16px; color:var(--c-muted); font-size:.78rem; }

  /* ── Responsive ─────────────────────────── */
  @media(max-width:768px) {
    .dashboard { grid-template-columns:repeat(2,1fr); }
    .test-table { font-size:.82rem; }
  }
</style>
</head>
<body>
<div class="container">

  <!-- Header -->
  <header>
    <h1>📊 {{ suite.suite_name }}</h1>
    <p>Ejecutado: {{ suite.start_time.strftime('%d/%m/%Y a las %H:%M:%S') if suite.start_time else 'N/A' }}</p>
    <div class="badge {{ suite.status|lower }}">{{ suite.status }}</div>
  </header>

  <!-- Dashboard -->
  <div class="dashboard">
    <div class="metric-card">
      <div class="value">{{ suite.total }}</div>
      <div class="label">Total</div>
    </div>
    <div class="metric-card pass">
      <div class="value">{{ suite.passed }}</div>
      <div class="label">Pasaron</div>
    </div>
    <div class="metric-card fail">
      <div class="value">{{ suite.failed }}</div>
      <div class="label">Fallaron</div>
    </div>
    <div class="metric-card skip">
      <div class="value">{{ suite.skipped }}</div>
      <div class="label">Omitidos</div>
    </div>
    <div class="metric-card error">
      <div class="value">{{ suite.errors }}</div>
      <div class="label">Errores</div>
    </div>
    <div class="metric-card">
      <div class="value">{{ "%.1f"|format(suite.total_duration) }}s</div>
      <div class="label">Duración</div>
    </div>
  </div>

  <!-- Donut Chart -->
  <div class="chart-section">
    <div class="donut-chart">
      {% set total = suite.total if suite.total > 0 else 1 %}
      {% set p_pct = suite.passed / total %}
      {% set f_pct = suite.failed / total %}
      {% set s_pct = suite.skipped / total %}
      {% set e_pct = suite.errors / total %}
      {% set circumference = 282.74 %}
      {% set p_len = p_pct * circumference %}
      {% set f_len = f_pct * circumference %}
      {% set s_len = s_pct * circumference %}
      {% set e_len = e_pct * circumference %}
      <svg viewBox="0 0 100 100">
        <circle cx="50" cy="50" r="45" fill="none" stroke="var(--c-border)" stroke-width="10"/>
        <!-- Passed -->
        <circle cx="50" cy="50" r="45" fill="none" stroke="var(--c-pass)" stroke-width="10"
          stroke-dasharray="{{ p_len }} {{ circumference - p_len }}" stroke-dashoffset="0"
          transform="rotate(-90 50 50)" stroke-linecap="round"/>
        <!-- Failed -->
        <circle cx="50" cy="50" r="45" fill="none" stroke="var(--c-fail)" stroke-width="10"
          stroke-dasharray="{{ f_len }} {{ circumference - f_len }}" stroke-dashoffset="{{ -p_len }}"
          transform="rotate(-90 50 50)" stroke-linecap="round"/>
        <!-- Skipped -->
        <circle cx="50" cy="50" r="45" fill="none" stroke="var(--c-skip)" stroke-width="10"
          stroke-dasharray="{{ s_len }} {{ circumference - s_len }}" stroke-dashoffset="{{ -(p_len + f_len) }}"
          transform="rotate(-90 50 50)" stroke-linecap="round"/>
        <!-- Errors -->
        <circle cx="50" cy="50" r="45" fill="none" stroke="var(--c-error)" stroke-width="10"
          stroke-dasharray="{{ e_len }} {{ circumference - e_len }}" stroke-dashoffset="{{ -(p_len + f_len + s_len) }}"
          transform="rotate(-90 50 50)" stroke-linecap="round"/>
        <!-- Center text -->
        <text x="50" y="46" text-anchor="middle" font-size="16" font-weight="700" fill="var(--c-text)">{{ "%.0f"|format(suite.pass_rate) }}%</text>
        <text x="50" y="58" text-anchor="middle" font-size="6" fill="var(--c-muted)">PASS RATE</text>
      </svg>
    </div>
    <div class="chart-legend">
      <div class="legend-item"><div class="legend-dot" style="background:var(--c-pass)"></div> Pasaron ({{ suite.passed }})</div>
      <div class="legend-item"><div class="legend-dot" style="background:var(--c-fail)"></div> Fallaron ({{ suite.failed }})</div>
      <div class="legend-item"><div class="legend-dot" style="background:var(--c-skip)"></div> Omitidos ({{ suite.skipped }})</div>
      <div class="legend-item"><div class="legend-dot" style="background:var(--c-error)"></div> Errores ({{ suite.errors }})</div>
    </div>
  </div>

  <!-- Filters -->
  <div class="filters">
    <button class="filter-btn active" onclick="filterTests('all')">Todos ({{ suite.total }})</button>
    <button class="filter-btn" onclick="filterTests('passed')">✅ Pasaron ({{ suite.passed }})</button>
    <button class="filter-btn" onclick="filterTests('failed')">❌ Fallaron ({{ suite.failed }})</button>
    <button class="filter-btn" onclick="filterTests('skipped')">⏭ Omitidos ({{ suite.skipped }})</button>
    {% if suite.errors > 0 %}
    <button class="filter-btn" onclick="filterTests('error')">⚠️ Errores ({{ suite.errors }})</button>
    {% endif %}
  </div>

  <!-- Test Results Table -->
  <table class="test-table">
    <thead>
      <tr>
        <th style="width:5%">#</th>
        <th style="width:40%">Test</th>
        <th style="width:12%">Estado</th>
        <th style="width:10%">Duración</th>
        <th style="width:13%">Marcadores</th>
        <th style="width:20%">Detalles</th>
      </tr>
    </thead>
    <tbody>
      {% for test in suite.tests %}
      <tr class="test-row row-{{ test.status }}" data-status="{{ test.status }}">
        <td>{{ loop.index }}</td>
        <td>
          <div class="test-name">{{ test.name }}</div>
          <div class="test-class">{{ test.class_name }}</div>
        </td>
        <td><span class="status-pill {{ test.status }}">{{ test.status }}</span></td>
        <td class="duration">{{ "%.2f"|format(test.duration) }}s</td>
        <td>
          <div class="markers">
            {% for m in test.markers %}<span class="marker-tag">{{ m }}</span>{% endfor %}
          </div>
        </td>
        <td>
          {% if test.status in ['failed', 'error'] %}
          <span class="detail-toggle" onclick="toggleDetail('detail-{{ loop.index }}')">
            ▶ Ver error
          </span>
          <div id="detail-{{ loop.index }}" class="detail-content">
            {% if test.error_message %}
            <div style="color:var(--c-fail);font-size:.83rem;margin-bottom:4px;">{{ test.error_message }}</div>
            {% endif %}
            {% if test.traceback %}
            <div class="traceback-box">{{ test.traceback }}</div>
            {% endif %}
            {% if test.screenshot_base64 %}
            <div class="screenshot-box">
              <span class="detail-toggle" onclick="toggleDetail('ss-{{ loop.index }}')">📸 Ver screenshot</span>
              <div id="ss-{{ loop.index }}" class="detail-content">
                <img src="data:image/png;base64,{{ test.screenshot_base64 }}" alt="Screenshot del fallo"/>
              </div>
            </div>
            {% endif %}
          </div>
          {% elif test.screenshot_base64 %}
          <span class="detail-toggle" onclick="toggleDetail('ss-{{ loop.index }}')">📸 Screenshot</span>
          <div id="ss-{{ loop.index }}" class="detail-content">
            <img src="data:image/png;base64,{{ test.screenshot_base64 }}" alt="Screenshot"/>
          </div>
          {% else %}
          <span style="color:var(--c-muted);font-size:.8rem;">—</span>
          {% endif %}
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>

  <!-- Environment -->
  <div class="env-section">
    <h3>🖥 Entorno de ejecución</h3>
    <div class="env-grid">
      <div class="env-item"><span>SO: </span>{{ env.os }}</div>
      <div class="env-item"><span>Python: </span>{{ env.python }}</div>
      <div class="env-item"><span>Navegador: </span>{{ env.browser }}</div>
      <div class="env-item"><span>Selenium: </span>{{ env.selenium }}</div>
      <div class="env-item"><span>Headless: </span>{{ env.headless }}</div>
      <div class="env-item"><span>Base URL: </span>{{ env.base_url }}</div>
    </div>
  </div>

  <footer>
    Generado automáticamente por Automation Framework &bull;
    {{ suite.end_time.strftime('%d/%m/%Y %H:%M:%S') if suite.end_time else '' }}
  </footer>

</div>

<script>
function filterTests(status) {
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  event.target.classList.add('active');
  document.querySelectorAll('.test-row').forEach(row => {
    row.style.display = (status === 'all' || row.dataset.status === status) ? '' : 'none';
  });
}
function toggleDetail(id) {
  const el = document.getElementById(id);
  if (el) el.classList.toggle('open');
}
</script>
</body>
</html>"""


# ═══════════════════════════════════════════════════════════════
#  GENERADOR
# ═══════════════════════════════════════════════════════════════

class ReportGenerator:
    """Genera el reporte HTML a partir de un SuiteResult."""

    @staticmethod
    def generate(suite: SuiteResult, output_path: str = None) -> str:
        """
        Renderiza el template con los datos de la suite y escribe
        el archivo HTML. Devuelve la ruta absoluta del archivo generado.
        """
        import selenium
        output_path = output_path or os.path.join(
            Config.REPORTS_DIR, Config.REPORT_FILENAME
        )
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        env_info = {
            "os": f"{platform.system()} {platform.release()}",
            "python": platform.python_version(),
            "browser": Config.BROWSER.capitalize(),
            "selenium": selenium.__version__,
            "headless": "Sí" if Config.HEADLESS else "No",
            "base_url": Config.BASE_URL,
        }

        template = Template(HTML_TEMPLATE)
        html = template.render(suite=suite, env=env_info)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

        abs_path = os.path.abspath(output_path)
        logger.info(f"Reporte HTML generado: {abs_path}")
        return abs_path
