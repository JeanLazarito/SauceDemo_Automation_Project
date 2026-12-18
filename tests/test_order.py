import pytest

from config.config import CHECKOUT_COMPLETE_URL, INVENTORY_URL


@pytest.mark.regression
def test_TC_ORD_001_complete_successful_transaction(completed_order_page):
    assert completed_order_page.wait_for_url(CHECKOUT_COMPLETE_URL), (
        "Order confirmation URL did not load."
    )
    assert completed_order_page.get_page_heading() == "Checkout: Complete!", (
        "Confirmation page heading does not match 'Checkout: Complete!'."
    )


def test_TC_ORD_002_verify_success_message_and_image(completed_order_page):
    assert completed_order_page.get_complete_header() == "Thank you for your order!", (
        "Order confirmation header mismatch."
    )
    assert "dispatched" in completed_order_page.get_complete_text().lower(), (
        "Order confirmation message text is missing."
    )
    assert completed_order_page.is_confirmation_image_displayed(), (
        "Order confirmation checkmark image is not displayed."
    )


def test_TC_ORD_003_click_back_home_returns_to_inventory(completed_order_page):
    completed_order_page.back_home()

    assert completed_order_page.wait_for_url(INVENTORY_URL), (
        "Back Home did not return to the inventory page."
    )
    assert completed_order_page.cart.get_cart_count() == 0, (
        "Cart should be empty after completing an order."
    )
