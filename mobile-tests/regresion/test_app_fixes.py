"""Regresión de los fallos corregidos en la APK 2.3.0-qa.1."""
import io
import time
import pytest
from PIL import Image
from appium.webdriver.common.appiumby import AppiumBy
from base_page import resource, BasePage
from catalog_page import CatalogPage
from detail_page import DetailPage
from login_page import LoginPage
from menu_page import MenuPage

pytestmark = pytest.mark.mobile

def backpack(driver):
    CatalogPage(driver).wait_loaded().open_product('Sauce Labs Backpack')
    return DetailPage(driver).wait_product('Sauce Labs Backpack')

def choose(page, color):
    locator = (AppiumBy.ACCESSIBILITY_ID, color + ' color')
    page.click(locator)
    page.wait.until(lambda d: d.find_element(*locator).get_attribute('selected') == 'true')
    assert page.visible(resource('colorRV')).get_attribute('content-desc') == 'Selected color: ' + color

@pytest.mark.parametrize('color', ['Blue', 'Gray', 'Green', 'Black'])
def test_color_changes_photo(driver, capture, color):
    page = backpack(driver)
    choose(page, 'Black')
    before = page.visible(resource('productIV')).screenshot_as_png
    choose(page, color)
    after = page.visible(resource('productIV')).screenshot_as_png
    if color != 'Black':
        assert before != after, 'La foto debe cambiar con el color'
    if color == 'Blue':
        pixels = list(Image.open(io.BytesIO(after)).convert('RGB').get_flattened_data())
        blue = sum(b > r * 1.35 and b > g * 1.05 and b > 100 and r < 150 for r,g,b in pixels)
        assert blue / len(pixels) > .08, 'La maleta debe verse azul'
    capture('maleta-' + color.lower())

def test_blue_backpack_in_cart(driver, capture):
    page = backpack(driver)
    choose(page, 'Blue')
    page.add_one()
    page.open_cart()
    page.visible((AppiumBy.ACCESSIBILITY_ID, 'Color: Blue'))
    pixels = list(Image.open(io.BytesIO(page.visible(resource('productIV')).screenshot_as_png)).convert('RGB').get_flattened_data())
    assert sum(b > r*1.35 and b > g*1.05 and b > 100 and r < 150 for r,g,b in pixels) / len(pixels) > .08
    capture('maleta-azul-en-carrito')

def test_shirt_quantity(driver, capture):
    CatalogPage(driver).wait_loaded().open_product('Sauce Labs Bolt T-Shirt')
    page = DetailPage(driver).wait_product('Sauce Labs Bolt T-Shirt')
    page.click(resource('plusIV'))
    page.click(resource('plusIV'))
    page.text_is(resource('noTV'), '3')
    page.click((AppiumBy.ACCESSIBILITY_ID, 'Tap to add product to cart'))
    page.wait.until(lambda _: page.cart_count() == 3)
    page.open_cart()
    page.text_is(resource('noTV'), '3')
    capture('tres-camisetas')

def test_second_product_opens(driver, capture):
    CatalogPage(driver).wait_loaded().open_product('Sauce Labs Backpack (green)')
    DetailPage(driver).wait_product('Sauce Labs Backpack (green)')
    capture('segundo-producto-sin-cierre')

def test_wrong_password_rejected(driver, mobile_data, capture):
    page = CatalogPage(driver).wait_loaded()
    page.open_menu()
    MenuPage(driver).wait_logged_out().open_login()
    login = LoginPage(driver).wait_loaded()
    login.fill(mobile_data['users']['wrong_password']['username'], mobile_data['users']['wrong_password']['password'])
    login.submit()
    login.wait_password_error('Invalid username or password')
    capture('contrasena-incorrecta-rechazada')
    login.open_menu()
    MenuPage(driver).wait_logged_out()

def test_remove_without_freeze(driver, capture):
    page = backpack(driver)
    page.add_one()
    page.open_cart()
    page.visible(resource('removeBt'))
    started = time.monotonic()
    page.click(resource('removeBt'))
    page.visible(resource('noItemCL'))
    assert time.monotonic() - started < 4, 'Eliminar no debe bloquear la interfaz cinco segundos'
    assert page.cart_count() == 0
    capture('carrito-vacio-sin-bloqueo')
