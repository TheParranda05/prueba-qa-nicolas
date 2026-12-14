from base_page import BasePage, resource


class LoginPage(BasePage):
    def wait_loaded(self):
        self.visible(resource('nameET'))
        self.visible(resource('passwordET'))
        return self

    def fill(self, username, password):
        for name, value in [('nameET', username), ('passwordET', password)]:
            field = self.visible(resource(name))
            field.clear()
            if value:
                field.send_keys(value)
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()

    def submit(self):
        self.click(resource('loginBtn'))

    def wait_password_error(self, message):
        self.text_is(resource('passwordErrorTV'), message)
        self.visible(resource('loginBtn'))
        return self
