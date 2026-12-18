import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from config.config import (
    BASE_URL,
    ERROR_USER,
    EXPECTED_PRICES,
    INVENTORY_URL,
    ITEM_DETAIL_URL,
    PROBLEM_USER,
    PRODUCTS,
    SORT_AZ,
    SORT_HILO,
    SORT_LOHI,
    SORT_ZA,
    VISUAL_USER,
)


@pytest.mark.regression
def test_TC_PROD_001_verify_inventory_page_loading(inventory_page):
    assert inventory_page.wait_for_url(INVENTORY_URL), "Inventory URL did not load."
    assert inventory_page.get_page_heading() == "Products", (
        "Inventory page heading does not match 'Products'."
    )


def test_TC_PROD_002_verify_product_count(inventory_page):
    assert inventory_page.get_product_count() == len(PRODUCTS), (
        f"Expected {len(PRODUCTS)} products to be displayed."
    )


def test_TC_PROD_003_verify_product_names(inventory_page):
    names = inventory_page.get_product_names()
    assert names == PRODUCTS, "Displayed product names do not match expected catalog."


def test_TC_PROD_004_verify_product_prices(inventory_page):
    prices = inventory_page.get_product_prices()
    assert len(prices) == len(PRODUCTS), "Price count does not match product count."
    assert all(price > 0 for price in prices), "All product prices must be positive."


def test_TC_PROD_005_verify_product_descriptions_and_images(inventory_page):
    descriptions = inventory_page.get_product_descriptions()
    assert len(descriptions) == len(PRODUCTS), "Description count mismatch."
    assert all(desc.strip() != "" for desc in descriptions), (
        "Every product should have a non-empty description."
    )
    assert inventory_page.are_product_images_displayed(), (
        "Not all product images are displayed."
    )


@pytest.mark.regression
def test_TC_PROD_006_add_one_product_to_cart(inventory_page):
    inventory_page.add_to_cart(PRODUCTS[0])

    assert inventory_page.cart.get_cart_count() == 1, (
        "Cart badge should display 1 after adding one product."
    )
    assert inventory_page.is_remove_displayed(PRODUCTS[0]), (
        "Button did not switch to 'Remove' after adding product."
    )


def test_TC_PROD_007_add_multiple_products_to_cart(inventory_page):
    selected = PRODUCTS[:3]
    for product in selected:
        inventory_page.add_to_cart(product)

    assert inventory_page.cart.get_cart_count() == len(selected), (
        f"Cart badge should display {len(selected)}."
    )


@pytest.mark.regression
def test_TC_PROD_008_remove_product_from_inventory(inventory_page):
    inventory_page.add_to_cart(PRODUCTS[0])
    assert inventory_page.cart.get_cart_count() == 1

    inventory_page.remove_from_cart(PRODUCTS[0])

    assert inventory_page.cart.get_cart_count() == 0, (
        "Cart badge should clear after removing product."
    )
    assert inventory_page.is_add_displayed(PRODUCTS[0]), (
        "Button did not revert to 'Add to cart'."
    )


@pytest.mark.parametrize(
    "sort_option,is_price,reverse",
    [
        pytest.param(SORT_AZ, False, False, id="TC-PROD-009-sort-az"),
        pytest.param(SORT_ZA, False, True, id="TC-PROD-010-sort-za"),
        pytest.param(SORT_LOHI, True, False, id="TC-PROD-011-sort-price-low-high"),
        pytest.param(SORT_HILO, True, True, id="TC-PROD-012-sort-price-high-low"),
    ],
)
def test_sort_products(inventory_page, sort_option, is_price, reverse):
    inventory_page.sort_by(sort_option)

    values = (
        inventory_page.get_product_prices()
        if is_price
        else inventory_page.get_product_names()
    )
    assert values == sorted(values, reverse=reverse), (
        f"Products were not sorted correctly for '{sort_option}'."
    )


def test_TC_PROD_013_product_detail_page_and_back(inventory_page):
    expected_name = PRODUCTS[0]
    expected_price = inventory_page.get_product_prices()[0]

    inventory_page.open_product_details(expected_name)

    assert inventory_page.wait_for_url_contains(ITEM_DETAIL_URL), (
        "Product detail page did not open."
    )
    assert inventory_page.get_detail_name() == expected_name, (
        "Detail name does not match selected product."
    )
    assert inventory_page.get_detail_price() == expected_price, (
        "Detail price does not match selected product."
    )

    inventory_page.back_to_products()
    assert inventory_page.wait_for_url(INVENTORY_URL), (
        "Back to products did not return to inventory page."
    )

@pytest.mark.parametrize(
    "username",
    [
        pytest.param(PROBLEM_USER, id="TC-PROD-014-problem-user"),
        pytest.param(ERROR_USER, id="TC-PROD-015-error-user"),
        pytest.param(
            VISUAL_USER,
            id="TC-PROD-016-visual-user",
            marks=pytest.mark.xfail(reason="visual_user displays incorrect product prices"),
        ),
    ],
)
def test_special_prices(open_inventory, username):
    prices = open_inventory(username).get_product_prices()

    assert prices == EXPECTED_PRICES, f"Prices differ for {username}: {prices}"

@pytest.mark.parametrize(
    "username",
    [
        pytest.param(
            PROBLEM_USER,
            id="TC-PROD-017-problem-user",
            marks=pytest.mark.xfail(reason="problem_user cannot add certain products to cart"),
        ),
        pytest.param(
            ERROR_USER,
            id="TC-PROD-018-error-user",
            marks=pytest.mark.xfail(reason="error_user fails to add certain products to cart"),
        ),
        pytest.param(
            VISUAL_USER,
            id="TC-PROD-019-visual-user",
            marks=pytest.mark.xfail(
                reason="visual_user fails to add some products to the cart"
            ),
        ),
    ],
)
def test_special_add_every_product(open_inventory, username):
    inventory = open_inventory(username)
    failed = []

    for product in PRODUCTS:
        inventory.add_to_cart(product)

        if not inventory.is_remove_displayed(product):
            failed.append(product)

    assert not failed, f"Add to cart did not work for: {failed}"
    assert inventory.cart.get_cart_count() == len(PRODUCTS), (
        "Cart badge count is wrong."
    )


@pytest.mark.parametrize(
    "username",
    [
        pytest.param(
            PROBLEM_USER,
            id="TC-PROD-020-problem-user",
            marks=pytest.mark.xfail(reason="problem_user cannot remove products from inventory"),
        ),
        pytest.param(
            ERROR_USER,
            id="TC-PROD-021-error-user",
            marks=pytest.mark.xfail(reason="error_user fails to remove products from inventory"),
        ),
        pytest.param(
            VISUAL_USER,
            id="TC-PROD-022-visual-user",
            marks=pytest.mark.xfail(
                reason="visual_user fails to remove some products from the cart"
            ),
        ),
    ],
)
def test_special_remove_every_product(open_inventory, username):
    inventory = open_inventory(username)

    for product in PRODUCTS:
        inventory.add_to_cart(product)

    failed = []

    for product in PRODUCTS:
        inventory.remove_from_cart(product)

        if not inventory.is_add_displayed(product):
            failed.append(product)

    assert not failed, f"Remove did not work for: {failed}"
    assert inventory.cart.get_cart_count() == 0, "Cart badge was not cleared."


@pytest.mark.parametrize(
    "username",
    [
        pytest.param(PROBLEM_USER, id="TC-PROD-023-problem-user"),
        pytest.param(
            ERROR_USER,
            id="TC-PROD-024-error-user",
            marks=pytest.mark.xfail(
                reason="error_user triggers an error when changing sort order"
            ),
        ),
        pytest.param(VISUAL_USER, id="TC-PROD-025-visual-user"),
    ],
)
def test_special_user_sort_az(open_inventory, username):
    inventory = open_inventory(username)
    inventory.sort_by(SORT_ZA)
    inventory.sort_by(SORT_AZ)

    names = inventory.get_product_names()
    assert names == sorted(names), f"Names are not sorted A to Z for {username}."


@pytest.mark.parametrize(
    "username",
    [
        pytest.param(
            PROBLEM_USER,
            id="TC-PROD-026-problem-user",
            marks=pytest.mark.xfail(reason="problem_user sorting is broken"),
        ),
        pytest.param(
            ERROR_USER,
            id="TC-PROD-027-error-user",
            marks=pytest.mark.xfail(reason="error_user triggers an error when sorting"),
        ),
        pytest.param(
            VISUAL_USER,
            id="TC-PROD-028-visual-user",
            marks=pytest.mark.xfail(reason="visual_user displays scrambled prices"),
        ),
    ],
)
def test_special_sort_price_low_high(open_inventory, username):
    inventory = open_inventory(username)
    inventory.sort_by(SORT_LOHI)

    prices = inventory.get_product_prices()
    assert prices == sorted(prices), f"Prices are not ascending for {username}."

@pytest.mark.parametrize(
    "username",
    [
        pytest.param(
            PROBLEM_USER,
            id="TC-PROD-029-problem-user",
            marks=pytest.mark.xfail(reason="problem_user shows duplicate image for all products"),
        ),
        pytest.param(ERROR_USER, id="TC-PROD-030-error-user"),
        pytest.param(VISUAL_USER, id="TC-PROD-031-visual-user"),
    ],
)
def test_special_images_are_unique(open_inventory, username):
    sources = open_inventory(username).get_product_image_sources()

    assert len(set(sources)) == len(sources), (
        f"Products share the same image for {username}."
    )


@pytest.mark.parametrize(
    "username",
    [
        pytest.param(
            PROBLEM_USER,
            id="TC-PROD-032-problem-user",
            marks=pytest.mark.xfail(reason="problem_user opens wrong product detail page"),
        ),
        pytest.param(
            ERROR_USER,
            id="TC-PROD-033-error-user",
            marks=pytest.mark.xfail(
                reason="error_user does not return to inventory after product details"
            ),
        ),
        pytest.param(
            VISUAL_USER,
            id="TC-PROD-034-visual-user",
            marks=pytest.mark.xfail(reason="visual_user detail price may differ from inventory"),
        ),
    ],
)
def test_special_product_detail(open_inventory, username):
    inventory = open_inventory(username)
    name = PRODUCTS[0]
    price = inventory.get_product_prices()[0]

    inventory.open_product_details(name)

    assert inventory.get_detail_name() == name, "Detail name does not match."
    assert inventory.get_detail_price() == price, "Detail price does not match."

    inventory.back_to_products()

    assert inventory.wait_for_url(INVENTORY_URL), (
        "Back did not return to the inventory."
    )

@pytest.mark.refresh
def test_TC_PROD_035_cart_survives_refresh(inventory_page):
    inventory_page.add_to_cart(PRODUCTS[0])
    inventory_page.driver.refresh()
    assert inventory_page.cart.get_cart_count() == 1, "Cart cleared after refresh."

def test_TC_PROD_036_browser_back_from_detail(inventory_page):
    inventory_page.open_product_details(PRODUCTS[0])
    inventory_page.driver.back()
    assert inventory_page.wait_for_url(INVENTORY_URL), "Browser back failed."

def test_TC_PROD_037_inventory_requires_login(login_page):
    login_page.open_url(INVENTORY_URL)
    assert login_page.wait_for_url(BASE_URL), "Unauthenticated access was not blocked."


