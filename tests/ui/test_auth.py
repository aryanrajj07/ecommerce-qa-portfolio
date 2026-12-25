"""UI tests for User Registration, Login, Logout, and negative auth flows."""

from __future__ import annotations

import allure
import pytest

from pages.home_page import HomePage
from pages.login_signup_page import LoginSignupPage
from utils.data_generator import generate_user_profile


@allure.feature("Authentication")
@pytest.mark.ui
@pytest.mark.auth
class TestAuthentication:
    @allure.story("User Registration & Cleanup")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_register_login_logout_and_delete_user(self, driver, base_url):
        """Register a brand-new user, log out, log back in, and delete the test account."""
        user = generate_user_profile("reg")
        home = HomePage(driver, base_url).load()
        assert home.is_loaded(), "Home page did not load correctly"

        with allure.step("Navigate to Signup/Login page and register"):
            home.go_to_login()
            auth_page = LoginSignupPage(driver, base_url)
            assert auth_page.is_loaded(), "Login/Signup page should display both forms"
            auth_page.register_user(user)
            assert auth_page.is_account_created(), "ACCOUNT CREATED banner should appear"
            auth_page.click_continue()

        with allure.step("Verify user is logged in and log out"):
            assert home.is_logged_in(), "Header should show Logged in as user"
            assert user.name in home.get_logged_in_user_text()
            home.logout()
            assert "/login" in auth_page.current_url()

        with allure.step("Log back in with the newly registered credentials"):
            auth_page.login(user.email, user.password)
            assert home.is_logged_in(), "User should be able to log back in"

        with allure.step("Clean up by deleting test account"):
            home.delete_account()
            assert home.is_account_deleted(), "ACCOUNT DELETED confirmation should appear"
            home.click_continue()

    @allure.story("Negative Login")
    @pytest.mark.negative
    @pytest.mark.regression
    @pytest.mark.parametrize(
        "email,password",
        [
            ("nonexistent_user_qa@example.test", "WrongPass123!"),
            ("invalid_account_qa@example.test", "Invalid@999"),
        ],
    )
    def test_login_with_invalid_credentials(self, driver, base_url, email, password):
        """Verify proper error message for unregistered/incorrect credentials."""
        auth_page = LoginSignupPage(driver, base_url).load()
        auth_page.login(email, password)
        error_text = auth_page.get_login_error()
        assert "incorrect" in error_text.lower(), f"Unexpected login error message: {error_text}"

    @allure.story("Duplicate Registration Validation")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_register_with_existing_email_shows_error(self, driver, base_url):
        """Create a user, log out, attempt duplicate signup, then clean up."""
        user = generate_user_profile("dup")
        home = HomePage(driver, base_url).load()
        home.go_to_login()
        auth_page = LoginSignupPage(driver, base_url)
        auth_page.register_user(user)
        assert auth_page.is_account_created()
        auth_page.click_continue()
        home.logout()

        try:
            auth_page.start_signup(user.name, user.email)
            err = auth_page.get_signup_error()
            assert "already exist" in err.lower(), f"Expected duplicate email error, got: {err}"
        finally:
            auth_page.login(user.email, user.password)
            if home.is_logged_in():
                home.delete_account()
