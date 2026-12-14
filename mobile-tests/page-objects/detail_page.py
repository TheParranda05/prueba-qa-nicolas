from appium.webdriver.common.appiumby import AppiumBy
from base_page import BasePage, resource


class DetailPage(BasePage):
    def wait_product(self, name):
        self.text_is(resource('productTV'), name)
        self.visible((AppiumBy.ACCESSIBILITY_ID, 'Displays selected product'))
        self.visible(resource('cartBt'))
        return self

    def add_one(self):
        self.text_is(resource('noTV'), '1')
        before = self.cart_count()
        self.click((AppiumBy.ACCESSIBILITY_ID, 'Tap to add product to cart'))
        self.wait.until(lambda _: self.cart_count() == before + 1)
        return self.cart_count()
