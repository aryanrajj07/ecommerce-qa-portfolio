"""UI tests for Product Catalog, Search, Category/Brand Filtering, and Product Details."""

from __future__ import annotations

import allure
import pytest

from pages.home_page import HomePage
from pages.product_detail_page import ProductDetailPage
from pages.products_page import ProductsPage


@allure.feature("Product Catalog")
@pytest.mark.ui
@pytest.mark.catalog
class TestProductsCatalog:
    @allure.story("Home Page Load")
    @pytest.mark.smoke
    def test_home_page_displays_featured_products(self, driver, base_url):
        home = HomePage(driver, base_url).load()
        assert home.is_loaded(), "Automation Exercise home page failed to load"
        assert home.featured_product_count() > 0, "Expected featured products on home page"

    @allure.story("All Products List")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_all_products_page_loads(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        assert "ALL PRODUCTS" in products.get_heading().upper()
        assert products.product_count() >= 10, "Expected full catalog of products"

    @allure.story("Product Search")
    @pytest.mark.smoke
    @pytest.mark.regression
    @pytest.mark.parametrize("keyword", ["Top", "Dress", "Jeans"])
    def test_search_product_returns_matching_results(self, driver, base_url, keyword):
        products = ProductsPage(driver, base_url).load()
        products.search_product(keyword)
        assert "SEARCHED PRODUCTS" in products.get_heading().upper()
        names = products.get_product_names()
        assert len(names) > 0, f"No search results found for '{keyword}'"

    @allure.story("Negative Search")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_search_with_nonsense_keyword_returns_empty(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.search_product("zzzxxyyqq_nonexistent_product_999")
        assert "SEARCHED PRODUCTS" in products.get_heading().upper()
        assert products.product_count() == 0, "Expected 0 results for nonsense search term"

    @allure.story("Category Filtering")
    @pytest.mark.regression
    def test_filter_products_by_women_dress_category(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.filter_women_dress()
        heading = products.get_heading().upper()
        assert "WOMEN" in heading and "DRESS" in heading
        assert products.product_count() > 0

    @allure.story("Brand Filtering")
    @pytest.mark.regression
    def test_filter_products_by_brand(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.filter_by_brand("Polo")
        heading = products.get_heading().upper()
        assert "POLO" in heading
        assert products.product_count() > 0

    @allure.story("Product Details")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_product_detail_page_shows_complete_metadata(self, driver, base_url):
        products = ProductsPage(driver, base_url).load()
        products.open_product_detail_by_index(0)
        detail = ProductDetailPage(driver, base_url).get_details()
        assert detail["name"], "Product name should not be empty"
        assert "Category:" in detail["category"]
        assert "Rs." in detail["price"]
        assert "Availability:" in detail["availability"]
        assert "Condition:" in detail["condition"]
        assert "Brand:" in detail["brand"]
