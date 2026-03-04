from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from pages.page_factory import PageElement


class SecurePage(BasePage):
    page_title = PageElement(By.TAG_NAME, "h2")
    successful_login = PageElement(By.ID, "flash")
    logout_button = PageElement(By.CSS_SELECTOR, "a.button[href='/logout']")
    sub_header = PageElement(By.TAG_NAME, "h4")

    _FLASH_LOCATOR = (By.ID, "flash")
    _LOGOUT_LOCATOR = (By.CSS_SELECTOR, "a.button[href='/logout']")

    # Acciones

    def click_logout(self):
        """Pulsa el botón de Logout."""
        self.click(self.logout_button)
        return self

    # Verificaciones

    def get_page_heading(self) -> str:
        return self.get_text(self.page_title)

    def get_successful_login_message_text(self) -> str:
        return self.get_text(self.successful_login).strip()

    def is_login_success(self) -> bool:
        classes = self.successful_login.get_attribute("class") or ""
        return "success" in classes

    def is_logout_button_displayed(self) -> bool:
        return self.is_element_displayed(*self._LOGOUT_LOCATOR)

    def get_sub_header_text(self) -> str:
        return self.get_text(self.sub_header)

    def is_on_secure_page(self) -> bool:
        """Confirma que la URL actual es /secure."""
        return "/secure" in self.get_current_url()
