# Application URL
BASE_URL = "https://www.saucedemo.com/"
INVENTORY_URL = "https://www.saucedemo.com/inventory.html"
ITEM_DETAIL_URL = "https://www.saucedemo.com/inventory-item.html"
CART_URL = "https://www.saucedemo.com/cart.html"
CHECKOUT_STEP_ONE_URL = "https://www.saucedemo.com/checkout-step-one.html"
CHECKOUT_STEP_TWO_URL = "https://www.saucedemo.com/checkout-step-two.html"
CHECKOUT_COMPLETE_URL = "https://www.saucedemo.com/checkout-complete.html"

# Test Accounts
STANDARD_USER = "standard_user"
LOCKED_OUT_USER = "locked_out_user"
PROBLEM_USER = "problem_user"
PERFORMANCE_GLITCH_USER = "performance_glitch_user"
ERROR_USER = "error_user"
VISUAL_USER = "visual_user"

# Shared Password
PASSWORD = "secret_sauce"

# Fixed products
PRODUCTS = [
    "Sauce Labs Backpack",
    "Sauce Labs Bike Light",
    "Sauce Labs Bolt T-Shirt",
    "Sauce Labs Fleece Jacket",
    "Sauce Labs Onesie",
    "Test.allTheThings() T-Shirt (Red)",
]

# Fixed Menu
MENU_LINK_NAMES = ["All Items", "Dynamic Catalog", "About", "Logout", "Reset App State"]

# Fixed Submenu
SUBMENU_LINK_NAMES = ["Lazy Load", "Spinner", "Slider"]

# Sort Options
SORT_AZ = "Name (A to Z)"
SORT_ZA = "Name (Z to A)"
SORT_LOHI = "Price (low to high)"
SORT_HILO = "Price (high to low)"

# Checkout Test Data
FIRST_NAME = "Jean"
LAST_NAME = "Lazarito"
POSTAL_CODE = "1000"
TAX_RATE = 0.08

SPECIAL_USERS = {
    "problem-user": PROBLEM_USER,
    "error-user": ERROR_USER,
    "visual-user": VISUAL_USER,
    "performance-glitch-user": PERFORMANCE_GLITCH_USER
}

EXPECTED_PRICES = [29.99, 9.99, 15.99, 49.99, 7.99, 15.99]   # default order (Name A to Z)

# Selenium Settings
WAIT_TIMEOUT = 10
CHECKOUT_PAGE_TIMEOUT = 15
