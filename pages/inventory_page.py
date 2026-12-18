from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import INVENTORY_URL
from pages.base_page import BasePage
from pages.components.footer import Footer
from pages.components.shopping_cart import ShoppingCart
from pages.components.side_menu import SideMenu
from utilities.helpers import format_price


class InventoryPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)
        self.cart = ShoppingCart(driver)
        self.side_menu = SideMenu(driver)
        self.footer = Footer(driver)

    # Main inventory page
    ADD_TO_CART_BTNS = (By.CSS_SELECTOR, 'button[data-test^="add-to-cart-"]')
    INVENTORY_ITEMS = (By.CSS_SELECTOR, 'div[data-test="inventory-item"]')
    INVENTORY_ITEM_NAMES = (By.CSS_SELECTOR, 'div[data-test="inventory-item-name"]')
    INVENTORY_ITEM_DESCS = (By.CSS_SELECTOR, 'div[data-test="inventory-item-desc"]')
    INVENTORY_ITEM_IMGS = (By.CSS_SELECTOR, "img.inventory_item_img")
    INVENTORY_ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    PRODUCT_SORTER = (By.CLASS_NAME, "product_sort_container")

    # Single inventory item page
    BACK_TO_PRODUCTS_BTN = (By.ID, "back-to-products")
    DETAIL_ADD_TO_CART_BTN = (By.CSS_SELECTOR, 'button[data-test="add-to-cart"]')
    DETAIL_REMOVE_BTN = (By.CSS_SELECTOR, 'button[data-test="remove"]')
    DETAIL_ITEM_NAME = (By.CLASS_NAME, "inventory_details_name")
    DETAIL_ITEM_DESC = (By.CLASS_NAME, "inventory_details_desc")
    DETAIL_ITEM_IMG = (By.CLASS_NAME, "inventory_details_img")
    DETAIL_ITEM_PRICE = (By.CLASS_NAME, "inventory_details_price")

    def _cart_btn(self, action, product_name):
        slug = product_name.lower().replace(" ", "-")
        return (By.CSS_SELECTOR, f'button[data-test="{action}-{slug}"]')

    def open(self):
        self.open_url(INVENTORY_URL)

    def _click_and_confirm(self, click_locator, expected_locator, attempts=2):
        for _ in range(attempts):
            # A slow earlier click may already have worked; don't click again.
            if self.is_present(expected_locator):
                return
            self.click(click_locator)
            try:
                WebDriverWait(self.driver, 5).until(
                    EC.visibility_of_element_located(expected_locator)
                )
                return
            except TimeoutException:
                continue
        raise TimeoutException(
            f"Cart action was not confirmed. Expected element: {expected_locator}"
        )

    def add_to_cart(self, product_name):
        self._click_and_confirm(
            self._cart_btn("add-to-cart", product_name),
            self._cart_btn("remove", product_name),
        )

    def remove_from_cart(self, product_name):
        self._click_and_confirm(
            self._cart_btn("remove", product_name),
            self._cart_btn("add-to-cart", product_name),
        )

    def is_add_displayed(self, product_name):
        return self.is_displayed(self._cart_btn("add-to-cart", product_name))

    def is_remove_displayed(self, product_name):
        return self.is_displayed(self._cart_btn("remove", product_name))

    def get_product_count(self):
        return len(self.find_elements(self.INVENTORY_ITEMS))

    def get_product_names(self):
        return self.get_texts(self.INVENTORY_ITEM_NAMES)

    def get_product_descriptions(self):
        return self.get_texts(self.INVENTORY_ITEM_DESCS)

    def get_product_prices(self):
        return [format_price(p) for p in self.get_texts(self.INVENTORY_ITEM_PRICES)]

    def are_product_images_displayed(self):
        images = self.find_elements(self.INVENTORY_ITEM_IMGS)
        return all(
            img.is_displayed() and bool(img.get_attribute("src")) for img in images
        )

    def sort_by(self, option):
        self.select_dropdown(self.PRODUCT_SORTER, option)

    def open_product_details(self, product_name):
        self.click(
            (
                By.XPATH,
                f'//div[@data-test="inventory-item-name" and text()="{product_name}"]',
            )
        )

    def get_detail_name(self):
        return self.get_text(self.DETAIL_ITEM_NAME)

    def get_detail_price(self):
        return format_price(self.get_text(self.DETAIL_ITEM_PRICE))

    def get_detail_description(self):
        return self.get_text(self.DETAIL_ITEM_DESC)

    def back_to_products(self):
        self.click(self.BACK_TO_PRODUCTS_BTN)

    def get_product_image_sources(self):
        return [
            image.get_attribute("src") for image in self.find_elements(self.INVENTORY_ITEM_IMGS)
        ]
