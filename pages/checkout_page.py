"""Checkout and Payment page object covering address review, payment submission, and order confirmation."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.data_generator import PaymentDetails


class CheckoutPage(BasePage):
    DELIVERY_ADDRESS = (By.ID, "address_delivery")
    BILLING_ADDRESS = (By.ID, "address_invoice")
    COMMENT_TEXTAREA = (By.NAME, "message")
    PLACE_ORDER_BUTTON = (By.CSS_SELECTOR, "a[href='/payment']")

    # Payment page
    NAME_ON_CARD = (By.CSS_SELECTOR, "input[data-qa='name-on-card']")
    CARD_NUMBER = (By.CSS_SELECTOR, "input[data-qa='card-number']")
    CVC = (By.CSS_SELECTOR, "input[data-qa='cvc']")
    EXPIRY_MONTH = (By.CSS_SELECTOR, "input[data-qa='expiry-month']")
    EXPIRY_YEAR = (By.CSS_SELECTOR, "input[data-qa='expiry-year']")
    PAY_BUTTON = (By.CSS_SELECTOR, "button[data-qa='pay-button']")

    # Order Confirmation
    ORDER_PLACED_HEADER = (By.CSS_SELECTOR, "h2[data-qa='order-placed']")
    ORDER_CONFIRMED_TEXT = (By.XPATH, "//p[contains(., 'Your order has been confirmed!')]")
    DOWNLOAD_INVOICE_LINK = (By.CSS_SELECTOR, "a.check_out[href*='/download_invoice/']")
    CONTINUE_BUTTON = (By.CSS_SELECTOR, "a[data-qa='continue-button']")

    def get_delivery_address_text(self) -> str:
        return self.get_text(self.DELIVERY_ADDRESS)

    def get_billing_address_text(self) -> str:
        return self.get_text(self.BILLING_ADDRESS)

    def add_order_comment(self, comment: str) -> None:
        self.type_text(self.COMMENT_TEXTAREA, comment)

    def click_place_order(self) -> None:
        self.click(self.PLACE_ORDER_BUTTON)

    def submit_payment(self, payment: PaymentDetails) -> None:
        self.type_text(self.NAME_ON_CARD, payment.name_on_card)
        self.type_text(self.CARD_NUMBER, payment.card_number)
        self.type_text(self.CVC, payment.cvc)
        self.type_text(self.EXPIRY_MONTH, payment.expiry_month)
        self.type_text(self.EXPIRY_YEAR, payment.expiry_year)
        self.click(self.PAY_BUTTON)

    def is_order_placed(self) -> bool:
        return self.is_visible(self.ORDER_PLACED_HEADER, timeout=10)

    def has_download_invoice_link(self) -> bool:
        return self.is_visible(self.DOWNLOAD_INVOICE_LINK, timeout=5)

    def click_continue(self) -> None:
        self.click(self.CONTINUE_BUTTON)
