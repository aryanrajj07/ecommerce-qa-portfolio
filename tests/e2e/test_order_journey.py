"""End-to-end checkout, payment, order placement, and invoice link verification."""

from __future__ import annotations

import allure
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.login_signup_page import LoginSignupPage
from pages.products_page import ProductsPage
from utils.data_generator import generate_payment_details, generate_user_profile


@allure.feature("End-to-End Purchase Flow")
@pytest.mark.ui
@pytest.mark.e2e
@pytest.mark.checkout
class TestOrderJourney:
    @allure.story("Register -> Search -> Cart -> Checkout -> Place Order -> Invoice -> Cleanup")
    @pytest.mark.regression
    def test_complete_ecommerce_order_placement(self, driver, base_url):
        user = generate_user_profile("e2e")
        payment = generate_payment_details(user.name)
        home = HomePage(driver, base_url).load()

        with allure.step("1. Register a new shopper account"):
            home.go_to_login()
            auth = LoginSignupPage(driver, base_url)
            auth.register_user(user)
            assert auth.is_account_created()
            auth.click_continue()
            assert home.is_logged_in()

        try:
            with allure.step("2. Search catalog and add item to cart"):
                home.go_to_products()
                products = ProductsPage(driver, base_url)
                products.search_product("Top")
                assert products.product_count() > 0
                products.add_product_to_cart_by_index(0, go_to_cart=True)

            with allure.step("3. Review cart and proceed to checkout"):
                cart = CartPage(driver, base_url)
                assert cart.get_item_count() == 1
                cart.proceed_to_checkout()

            with allure.step("4. Verify delivery & billing addresses and add order comment"):
                checkout = CheckoutPage(driver, base_url)
                delivery = checkout.get_delivery_address_text()
                billing = checkout.get_billing_address_text()
                assert user.address1 in delivery
                assert user.city in delivery
                assert user.address1 in billing
                checkout.add_order_comment("QA automated E2E verification order")
                checkout.click_place_order()

            with allure.step("5. Submit payment and verify order confirmation & invoice link"):
                checkout.submit_payment(payment)
                assert checkout.is_order_placed(), "ORDER PLACED confirmation did not display"
                assert checkout.has_download_invoice_link(), (
                    "Download Invoice link should be available after order placement"
                )
                checkout.click_continue()
        finally:
            with allure.step("6. Delete temporary test account"):
                if home.is_logged_in():
                    home.delete_account()
                    assert home.is_account_deleted()
