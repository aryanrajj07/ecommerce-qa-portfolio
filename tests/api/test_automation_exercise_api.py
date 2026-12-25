"""API automation tests against Automation Exercise's public REST API endpoints."""

from __future__ import annotations

import allure
import pytest

from utils.data_generator import generate_user_profile


@allure.feature("API - Automation Exercise Backend")
@pytest.mark.api
class TestAutomationExerciseAPI:
    @allure.story("GET All Products List")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_get_all_products_list(self, ae_api_client):
        res = ae_api_client.get("/productsList")
        assert res.status_code == 200
        body = res.json()
        assert body["responseCode"] == 200
        assert isinstance(body["products"], list) and len(body["products"]) > 0
        sample = body["products"][0]
        assert {"id", "name", "price", "brand", "category"}.issubset(sample.keys())

    @allure.story("Negative - POST to Products List Not Supported")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_post_products_list_returns_405_in_body(self, ae_api_client):
        res = ae_api_client.post("/productsList")
        assert res.status_code == 200  # AE returns HTTP 200 with JSON responseCode 405 (documented API quirk)
        body = res.json()
        assert body["responseCode"] == 405
        assert "not supported" in body["message"].lower()

    @allure.story("GET All Brands List")
    @pytest.mark.smoke
    def test_get_all_brands_list(self, ae_api_client):
        res = ae_api_client.get("/brandsList")
        assert res.status_code == 200
        body = res.json()
        assert body["responseCode"] == 200
        assert len(body["brands"]) > 0

    @allure.story("POST Search Product")
    @pytest.mark.regression
    @pytest.mark.parametrize("keyword", ["top", "tshirt", "jean"])
    def test_search_product_api(self, ae_api_client, keyword):
        res = ae_api_client.post("/searchProduct", data={"search_product": keyword})
        assert res.status_code == 200
        body = res.json()
        assert body["responseCode"] == 200
        assert len(body["products"]) > 0

    @allure.story("Negative - Search Product Without Parameter")
    @pytest.mark.negative
    def test_search_product_missing_param_returns_400(self, ae_api_client):
        res = ae_api_client.post("/searchProduct")
        assert res.status_code == 200
        body = res.json()
        assert body["responseCode"] == 400
        assert "search_product" in body["message"]

    @allure.story("Negative - Verify Login Invalid Credentials")
    @pytest.mark.negative
    def test_verify_login_invalid_user(self, ae_api_client):
        res = ae_api_client.post(
            "/verifyLogin",
            data={"email": "no_such_user_qa@example.test", "password": "wrong"},
        )
        assert res.status_code == 200
        body = res.json()
        assert body["responseCode"] == 404
        assert "not found" in body["message"].lower()

    @allure.story("Negative - Verify Login Missing Email")
    @pytest.mark.negative
    def test_verify_login_missing_params(self, ae_api_client):
        res = ae_api_client.post("/verifyLogin", data={"password": "onlypassword"})
        assert res.status_code == 200
        body = res.json()
        assert body["responseCode"] == 400

    @allure.story("Full Account API Lifecycle: Create -> Verify -> Get -> Update -> Delete")
    @pytest.mark.e2e
    @pytest.mark.regression
    def test_user_account_api_crud_lifecycle(self, ae_api_client):
        user = generate_user_profile("apilife")
        create_payload = {
            "name": user.name,
            "email": user.email,
            "password": user.password,
            "title": user.title,
            "birth_date": user.birth_date,
            "birth_month": user.birth_month,
            "birth_year": user.birth_year,
            "firstname": user.first_name,
            "lastname": user.last_name,
            "company": user.company,
            "address1": user.address1,
            "address2": user.address2,
            "country": user.country,
            "zipcode": user.zipcode,
            "state": user.state,
            "city": user.city,
            "mobile_number": user.mobile_number,
        }

        create_res = ae_api_client.post("/createAccount", data=create_payload)
        assert create_res.json()["responseCode"] == 201

        try:
            # Verify Login
            login_res = ae_api_client.post(
                "/verifyLogin", data={"email": user.email, "password": user.password}
            )
            assert login_res.json()["responseCode"] == 200

            # Get User Detail
            detail_res = ae_api_client.get("/getUserDetailByEmail", params={"email": user.email})
            detail_body = detail_res.json()
            assert detail_body["responseCode"] == 200
            assert detail_body["user"]["email"] == user.email

            # Update User Detail
            update_payload = dict(create_payload)
            update_payload["city"] = "Austin"
            update_res = ae_api_client.put("/updateAccount", data=update_payload)
            assert update_res.json()["responseCode"] == 200
        finally:
            # Always clean up synthetic account
            del_res = ae_api_client.delete(
                "/deleteAccount", data={"email": user.email, "password": user.password}
            )
            assert del_res.json()["responseCode"] == 200
