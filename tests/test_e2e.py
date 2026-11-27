from uuid import uuid4
from pages.auth_page import AuthPage
from pages.product_page import ProductPage
from playwright.sync_api import expect
from pages.checkout_page import CheckoutPage


def create_user(auth):
    email = f"user_{uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"

    auth.register(
        name="Maria",
        email=email,
        phone="9876543210",
        password=password,
        address="Test Street 15"
    )

    return email, password


def test_registration(page):
    auth = AuthPage(page)
    create_user(auth)


def test_login(page):
    auth = AuthPage(page)
    email, password = create_user(auth)

    auth.logout()
    auth.login(email, password)


def test_logout(page):
    auth = AuthPage(page)
    create_user(auth)

    auth.logout()

def test_product_search(page):
    auth = AuthPage(page)
    product = ProductPage(page)

    create_user(auth)
    product.search_product("p2")

def test_add_to_cart(page):
    auth = AuthPage(page)
    product = ProductPage(page)

    create_user(auth)
    product.add_to_cart("p2")
    product.open_cart()

    page.screenshot(path="cart_result.png")

    expect(
        page.get_by_text("p2", exact=True)
    ).to_be_visible()

def test_checkout(page):
    auth = AuthPage(page)
    product = ProductPage(page)
    checkout = CheckoutPage(page)

    create_user(auth)

    product.add_to_cart("p2")
    product.open_cart()

    expect(
        page.get_by_text("p2", exact=True)
    ).to_be_visible()

    checkout.checkout()
    checkout.check_empty_cart()

    page.screenshot(path="checkout_result.png")