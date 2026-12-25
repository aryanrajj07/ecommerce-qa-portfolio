"""UI tests for Shopping Cart operations: add, quantity math, remove, and guest checkout gate."""

from __future__ import annotations

import re
import allure
import pytest

from pages.cart_page import CartPage
from pages.product_detail_page import ProductDetailPage
from pages.products_page import ProductsPage


def _parse_amount(text: str) -> int:
    digits = re.sub(r"[^\d]", "", text)
    return int(digits) if digits else 0


@allure.feature("Shopping Cart")
@pytest.mark.ui
@pytest.mark.cart
class TestShoppingCart:
    @allure.story("Add Multiple Products")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_add_multiple_products_to_cart(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.add_product_to_cart_by_index(0, go_to_cart=False)
        products.add_product_to_cart_by_index(1, go_to_cart=True)

        cart = CartPage(driver, base_url)
        assert cart.get_item_count() == 2, "Cart should contain 2 distinct products"
        assert cart.get_item_quantity(0) == 1
        assert cart.get_item_quantity(1) == 1

    @allure.story("Custom Quantity & Line Total Calculation")
    @pytest.mark.regression
    def test_add_product_with_custom_quantity_calculates_total(self, driver, base_url):
        qty = 4
        products = ProductsPage(driver, base_url).load()
        products.open_product_detail_by_index(0)

        detail = ProductDetailPage(driver, base_url)
        detail.set_quantity_and_add_to_cart(qty, go_to_cart=True)

        cart = CartPage(driver, base_url)
        assert cart.get_item_count() == 1
        assert cart.get_item_quantity(0) == qty

        unit_price = _parse_amount(cart.get_item_price_text(0))
        line_total = _parse_amount(cart.get_item_total_text(0))
        assert unit_price > 0
        assert line_total == unit_price * qty, (
            f"Expected line total {unit_price * qty}, got {line_total}"
        )

    @allure.story("Remove From Cart")
    @pytest.mark.regression
    def test_remove_product_empties_cart(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.add_product_to_cart_by_index(0, go_to_cart=True)

        cart = CartPage(driver, base_url)
        assert cart.get_item_count() == 1
        cart.remove_first_item()
        assert cart.is_cart_empty(), "Cart should show empty message after removing last item"

    @allure.story("Guest Checkout Prompt")
    @pytest.mark.regression
    def test_guest_checkout_prompts_login_or_register(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.add_product_to_cart_by_index(0, go_to_cart=True)

        cart = CartPage(driver, base_url)
        cart.proceed_to_checkout()
        assert cart.is_login_modal_visible(), "Guest checkout should display login/register modal"
