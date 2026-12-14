from base_page import BasePage, resource, text_resource


class CartPage(BasePage):
    def wait_product(self, name, quantity):
        self.text_is(resource('productTV'), 'My Cart')
        self.visible(text_resource('titleTV', name))
        self.text_is(resource('noTV'), str(quantity))
        assert self.cart_count() == quantity
        return self
