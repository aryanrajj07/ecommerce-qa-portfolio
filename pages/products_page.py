"""Products catalog page object supporting search, category/brand filtering, and add to cart."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductsPage(BasePage):
    HEADING = (By.CSS_SELECTOR, ".features_items h2.title")
    SEARCH_INPUT = (By.ID, "search_product")
    SEARCH_BUTTON = (By.ID, "submit_search")
    PRODUCT_CARDS = (By.CSS_SELECTOR, ".features_items .product-image-wrapper")
    PRODUCT_NAMES = (By.CSS_SELECTOR, ".features_items .productinfo p")
    CATEGORY_WOMEN = (By.CSS_SELECTOR, "a[href='#Women']")
    CATEGORY_MEN = (By.CSS_SELECTOR, "a[href='#Men']")
    WOMEN_DRESS_SUBCAT = (By.XPATH, "//div[@id='Women']//a[contains(., 'Dress')]")
    MEN_TSHIRTS_SUBCAT = (By.XPATH, "//div[@id='Men']//a[contains(., 'Tshirts')]")
    BRAND_LINKS = (By.CSS_SELECTOR, ".brands-name ul li a")
    MODAL_CONTINUE = (By.CSS_SELECTOR, "#cartModal button.close-modal")
    MODAL_VIEW_CART = (By.CSS_SELECTOR, "#cartModal a[href='/view_cart']")

    def load(self) -> "ProductsPage":
        self.open("/products")
        return self

    def get_heading(self) -> str:
        return self.get_text(self.HEADING)

    def search_product(self, keyword: str) -> None:
        self.type_text(self.SEARCH_INPUT, keyword)
        self.click(self.SEARCH_BUTTON)

    def get_product_names(self) -> list[str]:
        return [el.text.strip() for el in self.find_all(self.PRODUCT_NAMES) if el.text.strip()]

    def product_count(self) -> int:
        return len(self.find_all(self.PRODUCT_CARDS))

    def open_product_detail_by_index(self, index: int = 0) -> None:
        locator = (
            By.XPATH,
            f"(//div[contains(@class,'features_items')]//a[contains(@href,'/product_details/')])[{index + 1}]",
        )
        self.click(locator)

    def filter_women_dress(self) -> None:
        self.click(self.CATEGORY_WOMEN)
        self.click(self.WOMEN_DRESS_SUBCAT)

    def filter_men_tshirts(self) -> None:
        self.click(self.CATEGORY_MEN)
        self.click(self.MEN_TSHIRTS_SUBCAT)

    def filter_by_brand(self, brand_name: str) -> None:
        locator = (By.XPATH, f"//div[contains(@class,'brands-name')]//a[contains(., '{brand_name}')]")
        self.click(locator)

    def add_product_to_cart_by_index(self, index: int = 0, go_to_cart: bool = False) -> None:
        add_btn = (
            By.XPATH,
            f"(//div[contains(@class,'features_items')]//div[contains(@class,'productinfo')]//a[contains(@class,'add-to-cart')])[{index + 1}]",
        )
        self.click(add_btn)
        if go_to_cart:
            self.click(self.MODAL_VIEW_CART)
        else:
            self.click(self.MODAL_CONTINUE)
