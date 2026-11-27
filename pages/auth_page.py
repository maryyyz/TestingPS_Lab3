import re
from playwright.sync_api import Page, expect


class AuthPage:
    def __init__(self, page: Page):
        self.page = page
        self.name = page.get_by_placeholder("Name", exact=True)
        self.email = page.get_by_placeholder("Email")
        self.phone = page.get_by_placeholder("Phone Number")
        self.password = page.get_by_placeholder("Password")
        self.address = page.get_by_placeholder("Address")
        self.gender = page.locator('select[name="gender"]')
        self.signup_button = page.get_by_role(
            "button", name="Sign Up"
        )
        self.signin_button = page.get_by_role(
            "button", name="Sign In"
        )

    def register(self, name, email, phone, password, address):
        self.page.goto("/signup")
        self.name.fill(name)
        self.email.fill(email)
        self.phone.fill(phone)
        self.password.fill(password)
        self.address.fill(address)
        self.gender.select_option(index=1)
        self.signup_button.click()

        expect(self.page).to_have_url(
        re.compile(r"/user/dashboard$")
        )

    def login(self, email, password):
        self.page.goto("/login")
        self.email.fill(email)
        self.password.fill(password)
        self.signin_button.click()

        expect(self.page).to_have_url(
        re.compile(r"/user/dashboard$")
        )

    def logout(self):
        self.page.get_by_role("link", name="Logout").click()
        
        expect(self.page).to_have_url(
            re.compile(r"/login$")
        )