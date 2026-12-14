import json
from appium.webdriver.common.appiumby import AppiumBy
from base_page import BasePage, resource, text_resource, PACKAGE


class CatalogPage(BasePage):
    def wait_loaded(self):
        self.text_is(resource('productTV'), 'Products')
        self.visible(resource('productRV'))
        return self

    def open_product(self, name):
        selector = text_resource('titleTV', name)[1]
        scroll = 'new UiScrollable(new UiSelector().resourceId(' + json.dumps(PACKAGE + ':id/productRV') + ')).scrollIntoView(' + selector + ')'
        self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, scroll)
        self.visible(text_resource('titleTV', name))
        # The title is not clickable in native APK 2.3.0. Its sibling image is.
        # Scope by product title, rather than a fragile global index.
        selector = text_resource('titleTV', name)[1]
        selector += f'.fromParent(new UiSelector().resourceId("{PACKAGE}:id/productIV"))'
        self.click((AppiumBy.ANDROID_UIAUTOMATOR, selector))


