import pytest

from config.config import (
    CART_URL,
    CHECKOUT_STEP_ONE_URL,
    ERROR_USER,
    INVENTORY_URL,
    PERFORMANCE_GLITCH_USER,
    PROBLEM_USER,
    PRODUCTS,
    VISUAL_USER,
)
from pages.cart_page import CartPage


def _open_cart(inventory, *products):
    for product in products:
        inventory.add_to_cart(product)
    inventory.cart.open_cart()
    return CartPage(inventory.driver)


def test_TC_CART_001_open_shopping_cart(inventory_page, cart_page):
    inventory_page.cart.open_cart()

    cart = CartPage(inventory_page.driver)
    cart.wait_until_loaded()
    assert cart.wait_for_url(CART_URL), "Cart URL did not open."
    assert cart.get_page_heading() == "Your Cart", (
        "Cart page heading does not match 'Your Cart'."
    )


def test_TC_CART_002_verify_selected_product(inventory_page):
    cart = _open_cart(inventory_page, PRODUCTS[0])
    assert cart.get_item_names() == [PRODUCTS[0]], (
        "Selected product is missing or incorrect in cart."
    )


def test_TC_CART_003_verify_product_price_and_quantity(inventory_page):
    expected_price = inventory_page.get_product_prices()[0]
    cart = _open_cart(inventory_page, PRODUCTS[0])
    assert cart.get_item_prices() == [expected_price], (
        "Cart item price does not match inventory price."
    )
    assert cart.get_item_quantities() == [1], "Cart item quantity should be 1."

def test_TC_CART_004_remove_product_from_cart(inventory_page):
    cart = _open_cart(inventory_page, *PRODUCTS[:2])
    cart.remove_item(PRODUCTS[0])

    assert cart.get_item_names() == [PRODUCTS[1]], (
        "Removed item should no longer appear in the cart."
    )
    assert cart.cart.get_cart_count() == 1, "Cart badge should update to 1."


def test_TC_CART_005_remove_all_products(inventory_page):
    cart = _open_cart(inventory_page, *PRODUCTS[:2])
    cart.remove_all_items()

    assert cart.get_item_count() == 0, "Cart should be empty after removing all items."
    assert cart.cart.get_cart_count() == 0, "Cart badge should disappear when empty."


def test_TC_CART_006_continue_shopping(cart_page):
    cart_page.continue_shopping()

    assert cart_page.wait_for_url(INVENTORY_URL), (
        "Continue Shopping did not return to the inventory page."
    )


@pytest.mark.regression
def test_TC_CART_007_proceed_to_checkout(inventory_page):
    cart = _open_cart(inventory_page, PRODUCTS[0])
    cart.checkout()

    assert cart.wait_for_url(CHECKOUT_STEP_ONE_URL), (
        "Proceeding to checkout did not open Checkout Information page."
    )

def test_TC_CART_008_empty_cart_shows_no_items(cart_page):
    assert cart_page.get_item_count() == 0, "New cart should contain 0 items."
    assert cart_page.cart.get_cart_count() == 0, "Empty cart should have no badge count."


def test_TC_CART_009_verify_selected_product_is_displayed_in_cart(inventory_page):
    cart = _open_cart(inventory_page, PRODUCTS[0])
    assert cart.get_item_names() == [PRODUCTS[0]], (
        "Selected product should be displayed in the cart."
    )
    assert cart.get_item_quantities() == [1], (
        "Selected product quantity should be 1."
    )


@pytest.mark.parametrize(
    "username",
    [
        pytest.param(PROBLEM_USER, id="TC-CART-010-problem-user"),
        pytest.param(ERROR_USER, id="TC-CART-011-error-user"),
        pytest.param(VISUAL_USER, id="TC-CART-012-visual-user"),
        pytest.param(PERFORMANCE_GLITCH_USER, id="TC-CART-013-performance-glitch-user"),
    ],
)
def test_special_selected_product(open_inventory, username):
    inventory = open_inventory(username)
    cart = _open_cart(inventory, PRODUCTS[0])

    assert cart.get_item_names() == [PRODUCTS[0]], (
        "Cart does not contain the selected product."
    )

