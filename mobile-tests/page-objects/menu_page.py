from appium.webdriver.common.appiumby import AppiumBy
from base_page import BasePage


class MenuPage(BasePage):
    LOGIN = (AppiumBy.ACCESSIBILITY_ID, 'Login Menu Item')
    LOGOUT = (AppiumBy.ACCESSIBILITY_ID, 'Logout Menu Item')

    def wait_logged_out(self):
        self.visible(self.LOGIN)
        assert not self.driver.find_elements(*self.LOGOUT)
        return self

    def open_login(self):
        self.click(self.LOGIN)

    def wait_logged_in(self):
        self.visible(self.LOGOUT)
        assert not self.driver.find_elements(*self.LOGIN)
        return self
