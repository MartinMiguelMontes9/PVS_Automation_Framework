"""
report_plugin.py – Plugin de pytest para recolectar resultados y generar reporte.

Se registra como plugin en conftest.py y se engancha al ciclo de vida
de pytest para capturar estado, duración, errores y screenshots de cada test.
"""

import base64
import os
import traceback
from datetime import datetime

import pytest

from config.config import Config
from utils.report_data import TestResult, SuiteResult
from utils.report_generator import ReportGenerator
from utils.logger import Logger

logger = Logger.get_logger("report_plugin")


class ReportPlugin:
    """
    Plugin de pytest que recolecta datos de cada test y genera
    un reporte HTML al finalizar la sesión.
    """

    def __init__(self):
        self.suite = SuiteResult(suite_name="Login Automation Suite")
        self._current_driver = None

    # ── Hooks de sesión ─────────────────────────────────────────

    def pytest_sessionstart(self, session):
        """Se invoca al inicio de la sesión de pytest."""
        self.suite.start_time = datetime.now()
        logger.info("═" * 60)
        logger.info("  INICIO DE LA SESIÓN DE PRUEBAS")
        logger.info(f"  Fecha: {self.suite.start_time.strftime('%d/%m/%Y %H:%M:%S')}")
        logger.info("═" * 60)

    def pytest_sessionfinish(self, session, exitstatus):
        """Se invoca al finalizar la sesión; genera el reporte."""
        self.suite.end_time = datetime.now()
        logger.info("═" * 60)
        logger.info("  FIN DE LA SESIÓN DE PRUEBAS")
        logger.info(f"  Total: {self.suite.total}  |  "
                     f"Pasaron: {self.suite.passed}  |  "
                     f"Fallaron: {self.suite.failed}  |  "
                     f"Omitidos: {self.suite.skipped}")
        logger.info(f"  Duración: {self.suite.total_duration:.2f}s  |  "
                     f"Pass rate: {self.suite.pass_rate:.1f}%")
        logger.info("═" * 60)

        # Generar reporte HTML
        try:
            path = ReportGenerator.generate(self.suite)
            logger.info(f"📊 Reporte generado en: {path}")
        except Exception as e:
            logger.error(f"Error al generar reporte: {e}")

    # ── Hook por cada test ──────────────────────────────────────

    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_makereport(self, item, call):
        """Captura el resultado de cada fase (setup, call, teardown)."""
        outcome = yield
        report = outcome.get_result()

        # Adjuntar reporte al nodo para uso en fixtures
        setattr(item, f"rep_{report.when}", report)

        # Solo procesar la fase 'call' (la ejecución real del test)
        if report.when != "call":
            return

        # Extraer info del test
        markers = [m.name for m in item.iter_markers()
                    if m.name not in ("usefixtures", "filterwarnings")]
        class_name = item.cls.__name__ if item.cls else ""
        test_name = item.name

        # Determinar estado
        if report.passed:
            status = "passed"
        elif report.failed:
            status = "failed"
        elif report.skipped:
            status = "skipped"
        else:
            status = "error"

        # Construir resultado
        result = TestResult(
            node_id=item.nodeid,
            name=test_name,
            class_name=class_name,
            status=status,
            duration=report.duration or 0.0,
            markers=markers,
        )

        # Capturar error y traceback si falló
        if status in ("failed", "error") and report.longrepr:
            result.error_message = self._extract_error_message(report)
            result.traceback = self._extract_traceback(report)

        # Capturar screenshot
        screenshot_b64 = self._capture_screenshot(item, status)
        if screenshot_b64:
            result.screenshot_base64 = screenshot_b64

        self.suite.tests.append(result)

        # Log del resultado
        icon = {"passed": "✅", "failed": "❌", "skipped": "⏭", "error": "⚠️"}.get(status, "?")
        logger.info(f"{icon} {class_name}::{test_name} → {status.upper()} ({report.duration:.2f}s)")

    # ── Captura de screenshots ──────────────────────────────────

    def _capture_screenshot(self, item, status: str) -> str:
        """
        Captura screenshot como base64.
        Lo hace siempre en fallo, y opcionalmente en éxito.
        """
        should_capture = (
            (status in ("failed", "error") and Config.SCREENSHOT_ON_FAILURE) or
            (status == "passed" and Config.SCREENSHOT_ON_PASS)
        )
        if not should_capture:
            return ""

        # Obtener el driver del fixture
        driver = item.funcargs.get("driver")
        if driver is None:
            return ""

        try:
            png_bytes = driver.get_screenshot_as_png()
            b64 = base64.b64encode(png_bytes).decode("utf-8")

            # También guardar archivo en disco
            os.makedirs(Config.SCREENSHOTS_DIR, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{item.name}_{status}_{timestamp}.png"
            filepath = os.path.join(Config.SCREENSHOTS_DIR, filename)
            with open(filepath, "wb") as f:
                f.write(png_bytes)

            logger.debug(f"📸 Screenshot guardado: {filepath}")
            return b64
        except Exception as e:
            logger.warning(f"No se pudo capturar screenshot: {e}")
            return ""

    # ── Utilidades ──────────────────────────────────────────────

    @staticmethod
    def _extract_error_message(report) -> str:
        """Extrae el mensaje corto del error."""
        try:
            if hasattr(report.longrepr, "reprcrash"):
                return str(report.longrepr.reprcrash.message)
            return str(report.longrepr).split("\n")[-1]
        except Exception:
            return "Error desconocido"

    @staticmethod
    def _extract_traceback(report) -> str:
        """Extrae el traceback completo como texto."""
        try:
            return str(report.longrepr)
        except Exception:
            return ""
