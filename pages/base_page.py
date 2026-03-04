from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from config.config import Config


class BasePage:

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, Config.EXPLICIT_WAIT)

    # Navegación

    def open(self, url: str):
        self.driver.get(url)
        return self

    def get_current_url(self) -> str:
        return self.driver.current_url

    def get_title(self) -> str:
        return self.driver.title

    def refresh(self):
        self.driver.refresh()
        return self

    # Esperas explícitas

    def wait_for_element_visible(self, by: By, locator: str, timeout=None) -> WebElement:
        t = timeout or Config.EXPLICIT_WAIT
        return WebDriverWait(self.driver, t).until(
            EC.visibility_of_element_located((by, locator))
        )

    def wait_for_element_clickable(self, by: By, locator: str, timeout=None) -> WebElement:
        t = timeout or Config.EXPLICIT_WAIT
        return WebDriverWait(self.driver, t).until(
            EC.element_to_be_clickable((by, locator))
        )

    def wait_for_url_contains(self, fragment: str, timeout=None) -> bool:
        t = timeout or Config.EXPLICIT_WAIT
        return WebDriverWait(self.driver, t).until(
            EC.url_contains(fragment)
        )

    # Interacciones

    def click(self, element: WebElement):
        self.wait.until(EC.element_to_be_clickable(element))
        element.click()

    def type_text(self, element: WebElement, text: str):
        element.clear()
        element.send_keys(text)

    def get_text(self, element: WebElement) -> str:
        return element.text

    def is_element_displayed(self, by: By, locator: str) -> bool:
        try:
            self.wait.until(EC.visibility_of_element_located((by, locator)))
            return True
        except TimeoutException:
            return False

    # Capturas de pantalla

    def take_screenshot(self, filepath: str):
        self.driver.save_screenshot(filepath)
