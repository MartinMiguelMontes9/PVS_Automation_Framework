from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from pages.page_factory import PageElement
from config.config import Config


class LoginPage(BasePage):
    username_input = PageElement(By.ID, "username")
    password_input = PageElement(By.ID, "password")
    login_button = PageElement(By.CSS_SELECTOR, "button[type='submit']")
    successful_login = PageElement(By.ID, "flash")
    page_title = PageElement(By.TAG_NAME, "h2")
    _FLASH_LOCATOR = (By.ID, "flash")

    # Acciones

    def navigate(self):
        self.open(Config.LOGIN_URL)
        return self

    def enter_username(self, username: str):
        self.type_text(self.username_input, username)
        return self

    def enter_password(self, password: str):
        self.type_text(self.password_input, password)
        return self

    def click_login(self):
        self.click(self.login_button)
        return self

    def login(self, username: str, password: str):
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()
        self.wait_for_element_visible(By.ID, "flash")
        return self

    # Verificaciones

    def get_successful_login_message_text(self) -> str:
        return self.get_text(self.successful_login).strip()

    def is_successful_login_message_displayed(self) -> bool:
        return self.is_element_displayed(*self._FLASH_LOCATOR)

    def is_successful_login_error(self) -> bool:
        classes = self.successful_login.get_attribute("class") or ""
        return "error" in classes

    def is_successful_login(self) -> bool:
        classes = self.successful_login.get_attribute("class") or ""
        return "success" in classes

    def get_page_heading(self) -> str:
        return self.get_text(self.page_title)
