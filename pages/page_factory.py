from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from config.config import Config


class PageElement:
    def __init__(self, by, locator, timeout=None):
        self.by = by
        self.locator = locator
        self.timeout = timeout or Config.EXPLICIT_WAIT

    def __set_name__(self, owner, name):
        self.name = name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        driver = instance.driver
        wait = WebDriverWait(driver, self.timeout)
        return wait.until(
            EC.visibility_of_element_located((self.by, self.locator))
        )

    def __set__(self, instance, value):
        raise AttributeError(
            f"No se puede asignar directamente al PageElement '{self.name}'. "
            "Usa element.send_keys() o element.click() en su lugar."
        )


# class PageElements:
#
#     def __init__(self, by, locator, timeout=None):
#         self.by = by
#         self.locator = locator
#         self.timeout = timeout or Config.EXPLICIT_WAIT
#
#     def __set_name__(self, owner, name):
#         self.name = name
#
#     def __get__(self, instance, owner):
#         if instance is None:
#             return self
#         driver = instance.driver
#         wait = WebDriverWait(driver, self.timeout)
#         wait.until(
#             EC.presence_of_all_elements_located((self.by, self.locator))
#         )
#         return driver.find_elements(self.by, self.locator)
