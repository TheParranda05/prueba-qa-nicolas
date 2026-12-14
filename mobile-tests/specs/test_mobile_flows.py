"""Cuatro escenarios independientes. Leer primero este archivo para estudiar móvil."""
import pytest
from catalog_page import CatalogPage
from menu_page import MenuPage
from login_page import LoginPage
from detail_page import DetailPage
from cart_page import CartPage

pytestmark = pytest.mark.mobile


def test_tc01_valid_login(driver, mobile_data, capture):
    """Acceso válido: el catálogo y Log Out confirman pantalla y sesión."""
    catalog = CatalogPage(driver).wait_loaded()
    capture('catalogo-sin-sesion')
    catalog.open_menu()
    menu = MenuPage(driver).wait_logged_out()
    menu.open_login()
    login = LoginPage(driver).wait_loaded()
    user = mobile_data['users']['valid']
    login.fill(user['username'], user['password'])
    capture('credenciales-validas')
    login.submit()
    catalog.wait_loaded()
    capture('catalogo-tras-login')
    catalog.open_menu()
    MenuPage(driver).wait_logged_in()
    capture('sesion-confirmada-log-out')


def test_tc02_empty_password(driver, mobile_data, capture):
    """Campo obligatorio vacío: error exacto y permanencia sin autenticar."""
    catalog = CatalogPage(driver).wait_loaded()
    catalog.open_menu()
    MenuPage(driver).wait_logged_out().open_login()
    login = LoginPage(driver).wait_loaded()
    user = mobile_data['users']['empty_password']
    login.fill(user['username'], user['password'])
    capture('contrasena-vacia')
    login.submit()
    login.wait_password_error(user['expected_error'])
    capture('error-enter-password')
    login.open_menu()
    MenuPage(driver).wait_logged_out()
    capture('acceso-rechazado')


def test_tc03_catalog_to_detail(driver, mobile_data, capture):
    """Seleccionar por nombre y comprobar la identidad del detalle."""
    name = mobile_data['products']['product_name']
    catalog = CatalogPage(driver).wait_loaded()
    capture('catalogo')
    catalog.open_product(name)
    DetailPage(driver).wait_product(name)
    capture('detalle-producto-correcto')


def test_tc04_add_product_to_cart(driver, mobile_data, capture):
    """Observar 0 -> 1 y comprobar nombre y cantidad dentro del carrito."""
    product = mobile_data['products']
    catalog = CatalogPage(driver).wait_loaded()
    assert catalog.cart_count() == 0, 'Each test must start with an empty cart'
    capture('carrito-cero')
    catalog.open_product(product['product_name'])
    detail = DetailPage(driver).wait_product(product['product_name'])
    capture('detalle-antes-de-agregar')
    assert detail.add_one() == product['quantity']
    capture('contador-uno')
    detail.open_cart()
    CartPage(driver).wait_product(product['product_name'], product['quantity'])
    capture('producto-en-carrito')
