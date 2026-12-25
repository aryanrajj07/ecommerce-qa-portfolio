"""Product Detail page object for verifying specifications, pricing, quantity, and reviews."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductDetailPage(BasePage):
    PRODUCT_NAME = (By.CSS_SELECTOR, ".product-information h2")
    CATEGORY = (By.XPATH, "//div[@class='product-information']/p[contains(., 'Category:')]")
    PRICE = (By.CSS_SELECTOR, ".product-information span span")
    AVAILABILITY = (By.XPATH, "//div[@class='product-information']/p[contains(., 'Availability:')]")
    CONDITION = (By.XPATH, "//div[@class='product-information']/p[contains(., 'Condition:')]")
    BRAND = (By.XPATH, "//div[@class='product-information']/p[contains(., 'Brand:')]")
    QUANTITY_INPUT = (By.ID, "quantity")
    ADD_TO_CART_BUTTON = (By.CSS_SELECTOR, "button.cart")
    MODAL_VIEW_CART = (By.CSS_SELECTOR, "#cartModal a[href='/view_cart']")
    MODAL_CONTINUE = (By.CSS_SELECTOR, "#cartModal button.close-modal")

    def get_details(self) -> dict[str, str]:
        return {
            "name": self.get_text(self.PRODUCT_NAME),
            "category": self.get_text(self.CATEGORY),
            "price": self.get_text(self.PRICE),
            "availability": self.get_text(self.AVAILABILITY),
            "condition": self.get_text(self.CONDITION),
            "brand": self.get_text(self.BRAND),
        }

    def set_quantity_and_add_to_cart(self, quantity: int, go_to_cart: bool = True) -> None:
        self.type_text(self.QUANTITY_INPUT, str(quantity), clear=True)
        self.click(self.ADD_TO_CART_BUTTON)
        if go_to_cart:
            self.click(self.MODAL_VIEW_CART)
        else:
            self.click(self.MODAL_CONTINUE)
