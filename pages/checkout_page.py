import re
from playwright.sync_api import Page, expect


class CheckoutPage:
    def __init__(self, page: Page):
        self.page = page
        self.buy_button = page.get_by_role(
            "button", name="Buy All"
        )

    def checkout(self):
        expect(self.buy_button).to_be_visible()
        self.buy_button.click()

        expect(self.page).to_have_url(
            re.compile(r"/user/dashboard$")
        )

    def check_empty_cart(self):
        self.page.get_by_role(
            "link", name="Cart", exact=True
        ).click()

        expect(
            self.page.get_by_role("cell", name="p2", exact=True)
        ).to_have_count(0)

        expect(self.buy_button).not_to_be_visible()