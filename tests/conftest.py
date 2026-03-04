import pytest
from utils.driver_factory import DriverFactory
from pages.login_page import LoginPage
from pages.secure_page import SecurePage
from config.config import Config
from utils.logger import Logger
from utils.report_plugin import ReportPlugin

logger = Logger.get_logger("conftest")


# Registrar el plugin de reportería

def pytest_configure(config):
    report_plugin = ReportPlugin()
    config.pluginmanager.register(report_plugin, "custom_report_plugin")
    logger.info("Plugin de reportería registrado correctamente")

# Fixture: WebDriver

@pytest.fixture(scope="function")
def driver():
    _driver = DriverFactory.create_driver()
    _driver.implicitly_wait(Config.IMPLICIT_WAIT)
    _driver.set_page_load_timeout(Config.PAGE_LOAD_TIMEOUT)

    yield _driver

    _driver.quit()


# Fixtures: Page Objects

@pytest.fixture
def login_page(driver) -> LoginPage:
    """Devuelve una instancia de LoginPage lista para usar."""
    page = LoginPage(driver)
    page.navigate()
    return page


@pytest.fixture
def secure_page(driver) -> SecurePage:
    """Devuelve una instancia de SecurePage (sin navegar)."""
    return SecurePage(driver)
