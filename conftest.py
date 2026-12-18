import base64
from datetime import datetime
from html import escape
from pathlib import Path

import pytest
from pytest_html import extras
from selenium import webdriver

from config.config import (
    BASE_URL,
    CART_URL,
    CHECKOUT_COMPLETE_URL,
    CHECKOUT_PAGE_TIMEOUT,
    CHECKOUT_STEP_ONE_URL,
    CHECKOUT_STEP_TWO_URL,
    ERROR_USER,
    FIRST_NAME,
    INVENTORY_URL,
    LAST_NAME,
    PASSWORD,
    POSTAL_CODE,
    PROBLEM_USER,
    PRODUCTS,
    STANDARD_USER,
    VISUAL_USER,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.overview_page import OverviewPage
from utilities.screenshot import generate_screenshot_name


def pytest_addoption(parser):
    parser.addoption(
        "--slow",
        action="store",
        default="0",
        help="Seconds to pause after each action (demo mode)",
    )
    parser.addoption("--browser", action="store", default="chrome")
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run browser in headless mode",
    )


def pytest_configure(config):
    if (
        config.option.htmlpath
        or config.option.collectonly
        or hasattr(config, "workerinput")
    ):
        return

    target = Path(config.args[0]) if config.args else Path("all")
    name = "all" if target.is_dir() else target.stem.replace("test_", "")

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    config.option.htmlpath = str(
        config.rootpath / "reports" / f"{name}_{timestamp}.html"
    )


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    expected_failure = (
        report.when == "call" and report.skipped and hasattr(report, "wasxfail")
    )
    if report.when in ("setup", "call") and (report.failed or expected_failure):
        driver = item.funcargs.get("driver")

        if driver:
            module_name = item.path.stem.replace("test_", "")
            folder = item.config.rootpath / "screenshots" / module_name

            filename = generate_screenshot_name(item.name)
            folder.mkdir(parents=True, exist_ok=True)

            screenshot_path = folder / filename
            driver.save_screenshot(str(screenshot_path))

            # Embed the failure image in pytest-html so it remains visible in
            # self-contained reports without relying on a separate file path.
            image_data = base64.b64encode(screenshot_path.read_bytes()).decode("ascii")
            report.extras = getattr(report, "extras", [])
            label = escape(f"Failure screenshot: {item.name}", quote=True)
            report.extras.append(
                extras.html(
                    f'<div>{label}</div><img alt="{label}" '
                    f'src="data:image/png;base64,{image_data}">'
                )
            )

@pytest.fixture
def driver(request):
    browser = request.config.getoption("--browser")
    headless = request.config.getoption("--headless")

    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("--headless")
        driver = webdriver.Firefox(options=options)
    else:
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
            options.add_argument("--window-size=1920,1080")
        driver = webdriver.Chrome(options=options)

    if not headless:
        driver.maximize_window()
    else:
        driver.set_window_size(1920, 1080)

    driver.demo_delay = float(request.config.getoption("--slow"))
    yield driver
    driver.quit()

@pytest.fixture
def login_page(driver):
    page = LoginPage(driver)

    page.open()

    assert page.wait_for_url(BASE_URL), "Login page failed to load."

    return page


@pytest.fixture
def inventory_page(login_page):
    login_page.login(STANDARD_USER, PASSWORD)

    page = InventoryPage(login_page.driver)

    assert page.wait_for_url(INVENTORY_URL), (
        "Inventory page failed to load after login."
    )

    return page


@pytest.fixture
def open_inventory(login_page):
    def _open_inventory(username):
        login_page.login(username, PASSWORD)

        page = InventoryPage(login_page.driver)

        assert page.wait_for_url(INVENTORY_URL), (
            f"{username} failed to load the Inventory page."
        )

        return page

    return _open_inventory


@pytest.fixture
def shopping_cart(inventory_page):
    return inventory_page.cart


@pytest.fixture
def footer(inventory_page):
    return inventory_page.footer


@pytest.fixture
def side_menu(inventory_page):
    return inventory_page.side_menu


@pytest.fixture
def cart_page(inventory_page):
    inventory_page.cart.open_cart()

    page = CartPage(inventory_page.driver)
    assert page.wait_for_url(CART_URL), "Cart page failed to load."

    return page


@pytest.fixture
def checkout_page(inventory_page):
    inventory_page.add_to_cart(PRODUCTS[0])
    inventory_page.cart.open_cart()

    CartPage(inventory_page.driver).checkout()

    page = CheckoutPage(inventory_page.driver)
    assert page.wait_for_url(CHECKOUT_STEP_ONE_URL, timeout=CHECKOUT_PAGE_TIMEOUT), (
        "Checkout information page failed to load."
    )

    return page


@pytest.fixture
def overview_page(checkout_page):
    checkout_page.submit_customer_info(FIRST_NAME, LAST_NAME, POSTAL_CODE)

    page = OverviewPage(checkout_page.driver)
    assert page.wait_for_url(CHECKOUT_STEP_TWO_URL), (
        "Checkout overview page failed to load."
    )

    return page


@pytest.fixture
def completed_order_page(overview_page):
    overview_page.finish()

    assert overview_page.wait_for_url(CHECKOUT_COMPLETE_URL), (
        "Checkout complete page failed to load."
    )

    return overview_page
