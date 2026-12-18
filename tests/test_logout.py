import pytest

from config.config import (
    BASE_URL,
    CART_URL,
    CHECKOUT_STEP_ONE_URL,
    INVENTORY_URL,
)
from pages.login_page import LoginPage


def _logout_user(side_menu):
    side_menu.open_side_menu()
    side_menu.logout()


@pytest.mark.regression
def test_TC_LOGOUT_001_logout_from_application(side_menu):
    _logout_user(side_menu)

    assert side_menu.wait_for_url(BASE_URL), (
        "Logout did not return the user to the login page."
    )


@pytest.mark.parametrize(
    "protected_url",
    [
        pytest.param(INVENTORY_URL, id="TC-LOGOUT-002-inventory-after-logout"),
        pytest.param(CART_URL, id="TC-LOGOUT-003-cart-after-logout"),
        pytest.param(CHECKOUT_STEP_ONE_URL, id="TC-LOGOUT-004-checkout-after-logout"),
    ],
)
def test_access_protected_pages_after_logout(side_menu, protected_url):
    _logout_user(side_menu)
    assert side_menu.wait_for_url(BASE_URL), "Logout failed before access check."

    side_menu.open_url(protected_url)

    login = LoginPage(side_menu.driver)
    assert login.wait_for_url(BASE_URL), (
        f"Unauthenticated access to {protected_url} was not redirected to login."
    )
    assert "when you are logged in" in login.get_error_message(), (
        "Expected access-denied error message was not displayed."
    )


def test_TC_LOGOUT_005_browser_back_after_logout_denied(side_menu):
    _logout_user(side_menu)
    assert side_menu.wait_for_url(BASE_URL), "Logout failed."

    side_menu.go_back()

    login = LoginPage(side_menu.driver)
    assert login.wait_for_url(BASE_URL), (
        "Browser back after logout should not grant access to inventory."
    )
