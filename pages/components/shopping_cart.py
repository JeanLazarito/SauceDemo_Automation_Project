from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class ShoppingCart(BasePage):
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")

    def open_cart(self):
        self.click_and_wait(self.CART_LINK, EC.url_contains("/cart.html"))
        self.wait_for_element((By.CSS_SELECTOR, '[data-test="checkout"]'))

    def get_cart_count(self):
        return int(self.get_text(self.CART_BADGE)) if self.is_present(self.CART_BADGE) else 0
