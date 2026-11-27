import re
from playwright.sync_api import Page, expect


class ProductPage:
    def __init__(self, page: Page):
        self.page = page
        self.search_input = page.get_by_placeholder(
            "Search for products"
        )
        self.search_type = page.get_by_role("combobox")
        self.search_button = page.get_by_role(
            "button", name="Search", exact=True
        )

    def search_product(self, product_name):
        self.search_type.select_option(label="Product")
        self.search_input.fill(product_name)
        self.search_button.click()

        expect(self.page).to_have_url(
            re.compile(r"/user/search")
        )
        expect(
            self.page.get_by_text(
                f"Product: {product_name}", exact=True
            )
        ).to_be_visible()

    def add_to_cart(self, product_name):
        self.search_product(product_name)

        product = self.page.get_by_role("listitem").filter(
            has=self.page.get_by_text(
                f"Product: {product_name}", exact=True
            )
        )

        product.get_by_role(
            "button", name="Add to Cart"
        ).click()

        expect(self.page).to_have_url(
            re.compile(r"/user/dashboard$")
        )

    def open_cart(self):
        self.page.get_by_role(
            "link", name="Cart", exact=True
        ).click()

        expect(self.page).to_have_url(
            re.compile(r"/user/cart/\d+$")
        )