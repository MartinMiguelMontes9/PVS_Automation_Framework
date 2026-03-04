"""
Configuración global del framework de automatización.
"""


class Config:
    """Parámetros de configuración centralizados."""

    # URL base
    BASE_URL = "https://the-internet.herokuapp.com"
    LOGIN_URL = f"{BASE_URL}/login"

    # Credenciales de prueba
    VALID_USERNAME = "tomsmith"
    VALID_PASSWORD = "SuperSecretPassword!"

    # Timeouts (segundos)
    IMPLICIT_WAIT = 10
    EXPLICIT_WAIT = 15
    PAGE_LOAD_TIMEOUT = 30

    # Navegador
    BROWSER = "chrome"

    # Opciones de ejecución
    HEADLESS = True
    WINDOW_WIDTH = 1920
    WINDOW_HEIGHT = 1080

    # Reportería
    REPORTS_DIR = "reports"
    SCREENSHOTS_DIR = "reports/screenshots"
    LOGS_DIR = "reports/logs"
    REPORT_FILENAME = "test_report.html"
    LOG_LEVEL = "INFO"
    SCREENSHOT_ON_FAILURE = True
    SCREENSHOT_ON_PASS = False