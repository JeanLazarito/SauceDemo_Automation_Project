from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from config.config import BASE_URL
from pages.base_page import BasePage


class SideMenu(BasePage):
    SIDE_MENU = (By.ID, "react-burger-menu-btn")
    CLOSE_BTN = (By.ID, "react-burger-cross-btn")
    MENU_WRAP = (By.CLASS_NAME, "bm-menu-wrap")
    ITEM_LIST = (By.CLASS_NAME, "bm-item-list")

    MENU_LINKS = {
        "All Items": (By.ID, "inventory_sidebar_link"),
        "Dynamic Catalog": (By.ID, "dynamic_catalog_sidebar_link"),
        "About": (By.ID, "about_sidebar_link"),
        "Logout": (By.ID, "logout_sidebar_link"),
        "Reset App State": (By.ID, "reset_sidebar_link"),
    }

    SUBMENU_LINKS = {
        "Lazy Load": (By.ID, "dynamic_catalog_lazy_load_link"),
        "Spinner": (By.ID, "dynamic_catalog_spinner_link"),
        "Slider": (By.ID, "dynamic_catalog_slider_link"),
    }

    def open_side_menu(self):
        self.click_and_wait(
            self.SIDE_MENU,
            EC.text_to_be_present_in_element_attribute(self.MENU_WRAP, "aria-hidden", "false"),
        )
        # The menu's aria state changes before its slide animation finishes.
        self.wait_until(self._menu_link_in_view)

    def _menu_link_in_view(self, driver):
        link = driver.find_element(*self.MENU_LINKS["Logout"])
        return driver.execute_script("""
            const r = arguments[0].getBoundingClientRect();
            return r.left >= 0 && r.right <= innerWidth && r.width > 0;
        """, link)

    def close_side_menu(self):
        self.click_and_wait(
            self.CLOSE_BTN,
            EC.text_to_be_present_in_element_attribute(self.MENU_WRAP, "aria-hidden", "true"),
        )

    def is_menu_open(self):
        return self.wait_until(
            EC.text_to_be_present_in_element_attribute(
                self.MENU_WRAP, "aria-hidden", "false"
            )
        )

    def is_menu_closed(self):
        return self.wait_until(
            EC.text_to_be_present_in_element_attribute(
                self.MENU_WRAP, "aria-hidden", "true"
            )
        )

    def all_items(self):
        self.click(self.MENU_LINKS["All Items"])

    def dynamic_catalog(self):
        self.click_and_wait(
            self.MENU_LINKS["Dynamic Catalog"],
            EC.visibility_of_element_located(self.SUBMENU_LINKS["Lazy Load"]),
        )

    def about(self):
        self.click(self.MENU_LINKS["About"])

    def logout(self):
        self.click_and_wait(self.MENU_LINKS["Logout"], EC.url_to_be(BASE_URL))
        self.wait_for_element((By.ID, "user-name"))

    def reset_app_state(self):
        self.click_and_wait(
            self.MENU_LINKS["Reset App State"],
            EC.invisibility_of_element_located((By.CLASS_NAME, "shopping_cart_badge")),
        )

    def click_submenu_link(self, name):
        self.click(self.SUBMENU_LINKS[name])
