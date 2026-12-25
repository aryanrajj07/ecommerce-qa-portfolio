"""Home page object for navigation, header state, and featured items."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class HomePage(BasePage):
    LOGO = (By.CSS_SELECTOR, "div.logo a")
    SIGNUP_LOGIN_LINK = (By.CSS_SELECTOR, "a[href='/login']")
    LOGOUT_LINK = (By.CSS_SELECTOR, "a[href='/logout']")
    DELETE_ACCOUNT_LINK = (By.CSS_SELECTOR, "a[href='/delete_account']")
    PRODUCTS_LINK = (By.CSS_SELECTOR, "a[href='/products']")
    CART_LINK = (By.CSS_SELECTOR, "a[href='/view_cart']")
    LOGGED_IN_TEXT = (By.XPATH, "//a[contains(., 'Logged in as')]")
    FEATURED_ITEMS = (By.CSS_SELECTOR, ".features_items .product-image-wrapper")
    ACCOUNT_DELETED_HEADER = (By.CSS_SELECTOR, "h2[data-qa='account-deleted']")
    CONTINUE_BUTTON = (By.CSS_SELECTOR, "a[data-qa='continue-button']")
    SUBSCRIPTION_INPUT = (By.ID, "susbscribe_email")
    SUBSCRIPTION_BUTTON = (By.ID, "subscribe")
    SUBSCRIPTION_SUCCESS = (By.CSS_SELECTOR, "#success-subscribe .alert-success")

    def load(self) -> "HomePage":
        self.open("/")
        return self

    def is_loaded(self) -> bool:
        return self.is_visible(self.LOGO) and "Automation Exercise" in self.title()

    def go_to_login(self) -> None:
        self.click(self.SIGNUP_LOGIN_LINK)

    def go_to_products(self) -> None:
        self.click(self.PRODUCTS_LINK)

    def go_to_cart(self) -> None:
        self.click(self.CART_LINK)

    def logout(self) -> None:
        self.click(self.LOGOUT_LINK)

    def delete_account(self) -> None:
        self.click(self.DELETE_ACCOUNT_LINK)

    def is_account_deleted(self) -> bool:
        return self.is_visible(self.ACCOUNT_DELETED_HEADER)

    def click_continue(self) -> None:
        self.click(self.CONTINUE_BUTTON)

    def is_logged_in(self) -> bool:
        return self.is_visible(self.LOGGED_IN_TEXT)

    def get_logged_in_user_text(self) -> str:
        return self.get_text(self.LOGGED_IN_TEXT)

    def featured_product_count(self) -> int:
        return len(self.find_all(self.FEATURED_ITEMS))

    def subscribe_newsletter(self, email: str) -> str:
        self.type_text(self.SUBSCRIPTION_INPUT, email)
        self.click(self.SUBSCRIPTION_BUTTON)
        return self.get_text(self.SUBSCRIPTION_SUCCESS)
