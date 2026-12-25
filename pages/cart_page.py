"""Shopping Cart page object for validating cart items, quantities, totals, and removal."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    CART_ROWS = (By.CSS_SELECTOR, "#cart_info_table tbody tr")
    PRODUCT_NAMES = (By.CSS_SELECTOR, "#cart_info_table tbody td.cart_description h4 a")
    DELETE_BUTTONS = (By.CSS_SELECTOR, "#cart_info_table tbody td.cart_delete a.cart_quantity_delete")
    PROCEED_TO_CHECKOUT = (By.CSS_SELECTOR, "a.check_out")
    EMPTY_CART_MESSAGE = (By.ID, "empty_cart")
    CHECKOUT_MODAL_LOGIN = (By.CSS_SELECTOR, "#checkoutModal a[href='/login']")

    def load(self) -> "CartPage":
        self.open("/view_cart")
        return self

    def get_item_count(self) -> int:
        return len(self.find_all(self.CART_ROWS))

    def get_item_names(self) -> list[str]:
        return [el.text.strip() for el in self.find_all(self.PRODUCT_NAMES)]

    def get_item_quantity(self, index: int = 0) -> int:
        locator = (
            By.XPATH,
            f"(//table[@id='cart_info_table']//tbody//td[contains(@class,'cart_quantity')]/button)[{index + 1}]",
        )
        return int(self.get_text(locator))

    def get_item_price_text(self, index: int = 0) -> str:
        locator = (
            By.XPATH,
            f"(//table[@id='cart_info_table']//tbody//td[contains(@class,'cart_price')]/p)[{index + 1}]",
        )
        return self.get_text(locator)

    def get_item_total_text(self, index: int = 0) -> str:
        locator = (
            By.XPATH,
            f"(//table[@id='cart_info_table']//tbody//td[contains(@class,'cart_total')]/p)[{index + 1}]",
        )
        return self.get_text(locator)

    def remove_first_item(self) -> None:
        buttons = self.find_all(self.DELETE_BUTTONS)
        if buttons:
            self.driver.execute_script("arguments[0].click();", buttons[0])

    def is_cart_empty(self) -> bool:
        return self.is_visible(self.EMPTY_CART_MESSAGE, timeout=6)

    def proceed_to_checkout(self) -> None:
        self.click(self.PROCEED_TO_CHECKOUT)

    def is_login_modal_visible(self) -> bool:
        return self.is_visible(self.CHECKOUT_MODAL_LOGIN, timeout=5)
