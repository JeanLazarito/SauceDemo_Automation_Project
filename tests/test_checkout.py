import pytest

from config.config import (
    CART_URL,
    CHECKOUT_STEP_TWO_URL,
    FIRST_NAME,
    LAST_NAME,
    POSTAL_CODE,
    PRODUCTS,
    TAX_RATE,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.overview_page import OverviewPage
from utilities.helpers import calculate_subtotal, calculate_total

BLANK = "   "
LONG = "a" * 256

INVALID_CHECKOUT_INPUTS = [
    pytest.param(
        "",
        LAST_NAME,
        POSTAL_CODE,
        "First Name is required",
        id="TC-CHK-002-empty-first-name",
    ),
    pytest.param(
        FIRST_NAME,
        "",
        POSTAL_CODE,
        "Last Name is required",
        id="TC-CHK-003-empty-last-name",
    ),
    pytest.param(
        FIRST_NAME,
        LAST_NAME,
        "",
        "Postal Code is required",
        id="TC-CHK-004-empty-postal-code",
    ),
    pytest.param("", "", "", "First Name is required", id="TC-CHK-005-all-empty"),
]


@pytest.mark.regression
def test_TC_CHK_001_submit_valid_customer_info(checkout_page):
    checkout_page.submit_customer_info(FIRST_NAME, LAST_NAME, POSTAL_CODE)

    assert checkout_page.wait_for_url(CHECKOUT_STEP_TWO_URL), (
        "Valid checkout information did not proceed to Checkout Overview."
    )


@pytest.mark.parametrize(
    "first_name,last_name,postal_code,expected_error",
    INVALID_CHECKOUT_INPUTS,
)
def test_invalid_customer_info(
    checkout_page, first_name, last_name, postal_code, expected_error
):
    checkout_page.submit_customer_info(first_name, last_name, postal_code)

    assert checkout_page.is_displayed(checkout_page.ERROR_MSG), (
        "Validation error message was not displayed."
    )
    assert expected_error in checkout_page.get_error_message(), (
        f"Expected '{expected_error}' in checkout error message."
    )


def test_TC_CHK_006_numeric_postal_code_accepted(checkout_page):
    checkout_page.submit_customer_info(FIRST_NAME, LAST_NAME, "90210")

    assert checkout_page.wait_for_url(CHECKOUT_STEP_TWO_URL), (
        "Numeric postal code was not accepted."
    )


def test_TC_CHK_007_cancel_checkout_info_returns_to_cart(checkout_page):
    checkout_page.click_cancel()

    assert checkout_page.wait_for_url(CART_URL), (
        "Cancel on Checkout Information did not return to Cart."
    )


def test_TC_CHK_008_close_checkout_error_message(checkout_page):
    checkout_page.submit_customer_info("", "", "")
    checkout_page.close_error_msg()

    assert checkout_page.is_not_displayed(checkout_page.ERROR_MSG), (
        "Checkout error message was not closed."
    )

@pytest.mark.parametrize("first,last,postal,expected", [
    pytest.param(BLANK, "Doe", "12345", "First Name is required", id="TC-CHK-009-whitespace-first-name"),
    pytest.param("John", BLANK, "12345", "Last Name is required", id="TC-CHK-010-whitespace-last-name"),
    pytest.param("John", "Doe", BLANK, "Postal Code is required", id="TC-CHK-011-whitespace-postal-code"),
])
def test_whitespace_only_input(checkout_page, first, last, postal, expected):
    checkout_page.submit_customer_info(first, last, postal)

    assert checkout_page.is_displayed(checkout_page.ERROR_MSG), "Whitespace-only input was accepted."
    assert expected in checkout_page.get_error_message()


@pytest.mark.parametrize("first,last,postal", [
    pytest.param("A", "B", "1", id="TC-CHK-012-minimum-length"),
    pytest.param(LONG, LONG, LONG, id="TC-CHK-013-very-long-input"),
    pytest.param("O'Brien", "Ñandú-Müller", "#12-34/B", id="TC-CHK-014-special-characters"),
])
def test_boundary_input_accepted(checkout_page, first, last, postal):
    checkout_page.submit_customer_info(first, last, postal)

    assert checkout_page.wait_for_url(CHECKOUT_STEP_TWO_URL), "Valid boundary input was not accepted."



def test_TC_CHK_015_overview_totals_multiple_products(inventory_page):
    for product in PRODUCTS[:3]:
        inventory_page.add_to_cart(product)

    inventory_page.cart.open_cart()
    CartPage(inventory_page.driver).checkout()
    CheckoutPage(inventory_page.driver).submit_customer_info(
        FIRST_NAME, LAST_NAME, POSTAL_CODE
    )

    overview = OverviewPage(inventory_page.driver)
    assert overview.wait_for_url(CHECKOUT_STEP_TWO_URL), "Overview page did not load."

    item_prices = overview.get_item_prices()
    subtotal = overview.get_subtotal()
    tax = overview.get_tax()
    total = overview.get_total()

    assert len(item_prices) == 3, "Overview should list the 3 selected products."
    assert subtotal == round(calculate_subtotal(item_prices), 2), (
        "Subtotal does not equal the sum of the item prices."
    )
    assert tax == round(subtotal * TAX_RATE, 2), "Tax is not 8% of the subtotal."
    assert total == calculate_total(subtotal, tax), (
        "Total does not equal subtotal plus tax."
    )