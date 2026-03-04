"""
DriverFactory – crea y configura la instancia de WebDriver.

Soporta Chrome y Firefox. Utiliza webdriver-manager para
descargar automáticamente el driver adecuado.
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from config.config import Config


class DriverFactory:
    """Crea instancias de WebDriver según la configuración."""

    @staticmethod
    def create_driver(browser: str = None) -> webdriver.Remote:
        browser = (browser or Config.BROWSER).lower()

        if browser == "chrome":
            return DriverFactory._create_chrome()
        elif browser == "firefox":
            return DriverFactory._create_firefox()
        else:
            raise ValueError(
                f"Navegador '{browser}' no soportado. Usa: chrome, firefox"
            )

    @staticmethod
    def _create_chrome() -> webdriver.Chrome:
        options = ChromeOptions()
        if Config.HEADLESS:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={Config.WINDOW_WIDTH},{Config.WINDOW_HEIGHT}")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")

        try:
            from webdriver_manager.chrome import ChromeDriverManager
            service = ChromeService(ChromeDriverManager().install())
            return webdriver.Chrome(service=service, options=options)
        except Exception:
            return webdriver.Chrome(options=options)

    @staticmethod
    def _create_firefox() -> webdriver.Firefox:
        options = FirefoxOptions()
        if Config.HEADLESS:
            options.add_argument("--headless")
        options.add_argument(f"--width={Config.WINDOW_WIDTH}")
        options.add_argument(f"--height={Config.WINDOW_HEIGHT}")

        try:
            from webdriver_manager.firefox import GeckoDriverManager
            service = FirefoxService(GeckoDriverManager().install())
            return webdriver.Firefox(service=service, options=options)
        except Exception:
            return webdriver.Firefox(options=options)
