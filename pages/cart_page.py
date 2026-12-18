from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from config.config import CART_URL, CHECKOUT_STEP_ONE_URL
from pages.base_page import BasePage
from pages.components.footer import Footer
from pages.components.shopping_cart import ShoppingCart
from pages.components.side_menu import SideMenu
from utilities.helpers import format_price


class CartPage(BasePage):
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    ITEM_NAMES = (By.CSS_SELECTOR, '[data-test="inventory-item-name"]')
    ITEM_PRICES = (By.CSS_SELECTOR, '[data-test="inventory-item-price"]')
    ITEM_QUANTITIES = (By.CSS_SELECTOR, '[data-test="item-quantity"]')
    REMOVE_BTNS = (By.CSS_SELECTOR, 'button[data-test^="remove-"]')
    CONTINUE_SHOPPING_BTN = (By.ID, "continue-shopping")
    CHECKOUT_BTN = (By.CSS_SELECTOR, '[data-test="checkout"]')

    def __init__(self, driver):
        super().__init__(driver)
        self.cart = ShoppingCart(driver)
        self.side_menu = SideMenu(driver)
        self.footer = Footer(driver)

    def open(self):
        self.open_url(CART_URL)
        self.wait_until_loaded()

    def wait_until_loaded(self):
        if not self.wait_for_url_contains("/cart.html"):
            raise TimeoutException(
                f"Cart page did not load. Current URL: {self.driver.current_url}"
            )
        self.wait_for_element(self.CHECKOUT_BTN)

    def get_item_count(self):
        self.wait_until_loaded()
        return len(self.driver.find_elements(*self.CART_ITEMS))

    def get_item_names(self):
        return self.get_texts(self.ITEM_NAMES) if self.get_item_count() else []

    def get_item_prices(self):
        if not self.get_item_count():
            return []
        return [format_price(p) for p in self.get_texts(self.ITEM_PRICES)]

    def get_item_quantities(self):
        if not self.get_item_count():
            return []
        return [int(q) for q in self.get_texts(self.ITEM_QUANTITIES)]

    def remove_item(self, product_name):
        self.wait_until_loaded()
        slug = product_name.lower().replace(" ", "-")
        remove_button = (By.CSS_SELECTOR, f'button[data-test="remove-{slug}"]')
        item_row = (
            By.XPATH,
            '//div[contains(@class, "cart_item")]'
            f'[.//div[@data-test="inventory-item-name" and normalize-space()="{product_name}"]]'
        )
        self.wait_for_element(item_row)
        self.click(remove_button)
        self.wait_until(EC.invisibility_of_element_located(item_row))

    def remove_all_items(self):
        self.wait_until_loaded()
        while self.is_present(self.REMOVE_BTNS):
            self.click(self.REMOVE_BTNS)

    def continue_shopping(self):
        self.click(self.CONTINUE_SHOPPING_BTN)

    def checkout(self):
        self.click_and_wait(self.CHECKOUT_BTN, EC.url_to_be(CHECKOUT_STEP_ONE_URL))
        self.wait_for_element((By.NAME, "firstName"))
