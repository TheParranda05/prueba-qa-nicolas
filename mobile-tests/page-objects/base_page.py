"""Acciones compartidas: localizar, esperar e interactuar con controles nativos."""
import json
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import settings

PACKAGE = 'com.saucelabs.mydemoapp.android'


def resource(name):
    return (AppiumBy.ID, f'{PACKAGE}:id/{name}')


def text_resource(name, text):
    # Native selector: match both stable resource ID and data-driven visible text.
    selector = f'new UiSelector().resourceId({json.dumps(PACKAGE + ":id/" + name)}).text({json.dumps(text)})'
    return (AppiumBy.ANDROID_UIAUTOMATOR, selector)


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        # Durante una transición Android puede reemplazar un elemento del árbol.
        self.wait = WebDriverWait(
            driver, settings.MOBILE_WAIT_SECONDS,
            ignored_exceptions=(NoSuchElementException, StaleElementReferenceException),
        )

    def visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def text_is(self, locator, expected):
        """Esperar texto exacto sin anidar dos esperas con el mismo timeout."""
        def matches(driver):
            element = driver.find_element(*locator)
            return element.is_displayed() and element.text == expected
        self.wait.until(matches)
        return self

    def open_menu(self):
        self.click((AppiumBy.ACCESSIBILITY_ID, 'View menu'))

    def open_cart(self):
        self.click((AppiumBy.ACCESSIBILITY_ID, 'View cart'))

    def cart_count(self):
        elements = self.driver.find_elements(*resource('cartTV'))
        # En esta APK el badge no existe cuando el carrito está vacío.
        text = elements[0].text.strip() if elements else ''
        return int(text) if text else 0
