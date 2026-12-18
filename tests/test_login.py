import pytest

from config.config import (
    BASE_URL,
    ERROR_USER,
    INVENTORY_URL,
    LOCKED_OUT_USER,
    PASSWORD,
    PERFORMANCE_GLITCH_USER,
    PROBLEM_USER,
    STANDARD_USER,
    VISUAL_USER,
)

INVALID_LOGINS = [
    pytest.param("invalid_user", PASSWORD, "do not match any user", id="TC-LOGIN-002-bad-user"),
    pytest.param(STANDARD_USER, "wrong", "do not match any user", id="TC-LOGIN-003-bad-pass"),
    pytest.param("", PASSWORD, "Username is required", id="TC-LOGIN-004-empty-user"),
    pytest.param(STANDARD_USER, "", "Password is required", id="TC-LOGIN-005-empty-pass"),
    pytest.param(LOCKED_OUT_USER, PASSWORD, "locked out", id="TC-LOGIN-006-locked"),
    pytest.param("", "", "Username is required", id="TC-LOGIN-007-both-empty"),
]

@pytest.mark.regression
def test_TC_LOGIN_001_valid_login(login_page):
    login_page.login(STANDARD_USER, PASSWORD)

    assert login_page.wait_for_url(INVENTORY_URL), "User was not redirected to the inventory page."

@pytest.mark.parametrize("username,password,expected", INVALID_LOGINS)
def test_invalid_login(login_page, username, password, expected):
    login_page.login(username, password)

    assert login_page.is_displayed(login_page.ERROR_MSG), "Error message was not displayed."

    assert expected in login_page.get_error_message(), f"Expected error message: {expected}"

def test_TC_LOGIN_008_close_error_msg(login_page):
    login_page.login("", "")

    login_page.close_error_msg()

    assert login_page.is_not_displayed(login_page.ERROR_MSG), "Error message was not successfully closed."

def test_TC_LOGIN_009_password_field_masking(login_page):
    login_page.type_text(login_page.PASSWORD_FLD, "test_password")

    assert login_page.is_password_masked(), "Password field is not masked."

@pytest.mark.parametrize("username", [
    pytest.param(PROBLEM_USER, id="TC-LOGIN-010-problem-user"),
    pytest.param(PERFORMANCE_GLITCH_USER, id="TC-LOGIN-011-performance-glitch-user"),
    pytest.param(ERROR_USER, id="TC-LOGIN-012-error-user"),
    pytest.param(VISUAL_USER, id="TC-LOGIN-013-visual-user"),
])
def test_special_user_login(login_page, username):
    login_page.login(username, PASSWORD)

    assert login_page.wait_for_url(INVENTORY_URL), f"{username} was not redirected to the inventory page."

def test_TC_LOGIN_014_browser_back_and_forward(login_page):
    login_page.login(STANDARD_USER, PASSWORD)
    assert login_page.wait_for_url(INVENTORY_URL), "User was not redirected to the inventory page."

    login_page.go_back()
    assert login_page.wait_for_url(BASE_URL), "Back did not return to the login page."

    login_page.go_forward()
    assert login_page.wait_for_url(INVENTORY_URL), "Forward did not return to the inventory page without asking for credentials."