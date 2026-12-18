import pytest

from config.config import (
    CHECKOUT_COMPLETE_URL,
    FIRST_NAME,
    INVENTORY_URL,
    LAST_NAME,
    POSTAL_CODE,
    PRODUCTS,
    TAX_RATE,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.overview_page import OverviewPage
from utilities.helpers import calculate_subtotal, calculate_total


def test_TC_OVR_001_verify_checkout_item_list_and_summary(overview_page):
    assert overview_page.get_page_heading() == "Checkout: Overview", (
        "Overview heading mismatch."
    )
    assert overview_page.get_item_names() == [PRODUCTS[0]], (
        "Overview does not list the selected product."
    )
    assert overview_page.get_payment_info() != "", "Payment info should be displayed."
    assert overview_page.get_shipping_info() != "", "Shipping info should be displayed."


def test_TC_OVR_002_verify_item_total_calculation(inventory_page):
    inventory_page.add_to_cart(PRODUCTS[0])
    inventory_page.add_to_cart(PRODUCTS[1])
    inventory_page.cart.open_cart()

    CartPage(inventory_page.driver).checkout()
    CheckoutPage(inventory_page.driver).submit_customer_info(
        FIRST_NAME, LAST_NAME, POSTAL_CODE
    )

    overview = OverviewPage(inventory_page.driver)
    expected_subtotal = calculate_subtotal(overview.get_item_prices())

    assert overview.get_subtotal() == round(expected_subtotal, 2), (
        "Overview item total does not match sum of item prices."
    )


def test_TC_OVR_003_verify_tax_calculation(overview_page):
    subtotal = overview_page.get_subtotal()
    expected_tax = round(subtotal * TAX_RATE, 2)

    assert overview_page.get_tax() == expected_tax, (
        "Overview tax calculation does not match expected 8% rate."
    )


def test_TC_OVR_004_verify_final_total(overview_page):
    subtotal = overview_page.get_subtotal()
    tax = overview_page.get_tax()

    assert overview_page.get_total() == calculate_total(subtotal, tax), (
        "Final total does not equal subtotal plus tax."
    )


def test_TC_OVR_005_cancel_overview_returns_to_inventory(overview_page):
    overview_page.cancel()

    assert overview_page.wait_for_url(INVENTORY_URL), (
        "Cancel on Checkout Overview did not return to Inventory."
    )


@pytest.mark.regression
def test_TC_OVR_006_finish_order_completes_checkout(overview_page):
    overview_page.finish()

    assert overview_page.wait_for_url(CHECKOUT_COMPLETE_URL), (
        "Finish did not navigate to Checkout Complete page."
    )
