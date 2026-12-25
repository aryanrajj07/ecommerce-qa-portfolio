"""API automation tests using Python Requests against Fake Store API.

NOTE: Fake Store API (https://fakestoreapi.com) is an independent public REST API
practice service used to demonstrate full CRUD testing. It is NOT the backend
of automationexercise.com.
"""

from __future__ import annotations

import allure
import jsonschema
import pytest

PRODUCT_SCHEMA = {
    "type": "object",
    "required": ["id", "title", "price", "description", "category", "image"],
    "properties": {
        "id": {"type": "integer"},
        "title": {"type": "string", "minLength": 1},
        "price": {"type": "number", "minimum": 0},
        "description": {"type": "string"},
        "category": {"type": "string"},
        "image": {"type": "string"},
    },
}


@allure.feature("API - Fake Store Practice Service")
@pytest.mark.api
class TestFakeStoreAPI:
    @allure.story("GET All Products & Schema Validation")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_get_all_products_valid_schema(self, fakestore_client):
        res = fakestore_client.get("/products")
        assert res.status_code == 200
        assert res.elapsed.total_seconds() < 5.0, "API response exceeded 5s SLA"
        data = res.json()
        assert isinstance(data, list) and len(data) >= 10
        jsonschema.validate(instance=data[0], schema=PRODUCT_SCHEMA)

    @allure.story("GET Single Product")
    @pytest.mark.smoke
    def test_get_single_product_by_id(self, fakestore_client):
        res = fakestore_client.get("/products/1")
        assert res.status_code == 200
        body = res.json()
        assert body["id"] == 1
        jsonschema.validate(instance=body, schema=PRODUCT_SCHEMA)

    @allure.story("GET Product Categories")
    @pytest.mark.regression
    def test_get_categories_and_filter(self, fakestore_client):
        res = fakestore_client.get("/products/categories")
        assert res.status_code == 200
        categories = res.json()
        assert isinstance(categories, list) and len(categories) > 0

        cat_res = fakestore_client.get(f"/products/category/{categories[0]}")
        assert cat_res.status_code == 200
        items = cat_res.json()
        assert len(items) > 0
        assert all(item["category"] == categories[0] for item in items)

    @allure.story("GET Limit & Sort Query Params")
    @pytest.mark.regression
    def test_get_products_with_limit_and_sort(self, fakestore_client):
        res = fakestore_client.get("/products", params={"limit": 5, "sort": "desc"})
        assert res.status_code == 200
        items = res.json()
        assert len(items) == 5
        ids = [item["id"] for item in items]
        assert ids == sorted(ids, reverse=True)

    @allure.story("POST Create Product")
    @pytest.mark.regression
    def test_create_product_post(self, fakestore_client):
        payload = {
            "title": "QA Automated Wireless Mouse",
            "price": 29.99,
            "description": "Created via Pytest Requests automation suite",
            "image": "https://example.com/mouse.png",
            "category": "electronics",
        }
        res = fakestore_client.post("/products", json_body=payload)
        assert res.status_code in {200, 201}
        body = res.json()
        assert "id" in body
        assert body["title"] == payload["title"]

    @allure.story("PUT Update Product")
    @pytest.mark.regression
    def test_update_product_put(self, fakestore_client):
        payload = {
            "title": "Updated QA Product",
            "price": 45.5,
            "description": "Updated description",
            "image": "https://example.com/updated.png",
            "category": "electronics",
        }
        res = fakestore_client.put("/products/7", json_body=payload)
        assert res.status_code == 200
        assert res.json()["title"] == payload["title"]

    @allure.story("PATCH Partially Update Product")
    @pytest.mark.regression
    def test_partial_update_product_patch(self, fakestore_client):
        res = fakestore_client.patch("/products/7", json_body={"price": 19.95})
        assert res.status_code == 200
        assert res.json()["price"] == 19.95

    @allure.story("DELETE Product")
    @pytest.mark.regression
    def test_delete_product(self, fakestore_client):
        res = fakestore_client.delete("/products/6")
        assert res.status_code == 200
        assert res.json()["id"] == 6

    @allure.story("GET Carts")
    @pytest.mark.regression
    def test_get_carts_list(self, fakestore_client):
        res = fakestore_client.get("/carts")
        assert res.status_code == 200
        carts = res.json()
        assert isinstance(carts, list) and len(carts) > 0
        assert {"id", "userId", "products"}.issubset(carts[0].keys())

    @allure.story("Negative - Invalid Login Credentials")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_auth_login_invalid_credentials_rejected(self, fakestore_client):
        res = fakestore_client.post(
            "/auth/login",
            json_body={"username": "invalid_qa_user", "password": "wrong_password"},
        )
        assert res.status_code in {400, 401, 403}

    @allure.story("Negative - Non-Existent Product")
    @pytest.mark.negative
    def test_get_nonexistent_product(self, fakestore_client):
        res = fakestore_client.get("/products/999999")
        # Fake Store returns 200 with empty body or null/empty JSON for unknown IDs (documented quirk!)
        assert res.status_code in {200, 404}
        if res.status_code == 200:
            assert res.text.strip() in {"", "null", "{}"}
