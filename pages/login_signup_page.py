"""Login and User Registration page object for Automation Exercise."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.data_generator import UserProfile


class LoginSignupPage(BasePage):
    # Login section
    LOGIN_HEADER = (By.XPATH, "//h2[contains(., 'Login to your account')]")
    LOGIN_EMAIL = (By.CSS_SELECTOR, "input[data-qa='login-email']")
    LOGIN_PASSWORD = (By.CSS_SELECTOR, "input[data-qa='login-password']")
    LOGIN_BUTTON = (By.CSS_SELECTOR, "button[data-qa='login-button']")
    LOGIN_ERROR = (By.XPATH, "//form[@action='/login']//p[contains(., 'incorrect')]")

    # Initial Signup section
    SIGNUP_HEADER = (By.XPATH, "//h2[contains(., 'New User Signup!')]")
    SIGNUP_NAME = (By.CSS_SELECTOR, "input[data-qa='signup-name']")
    SIGNUP_EMAIL = (By.CSS_SELECTOR, "input[data-qa='signup-email']")
    SIGNUP_BUTTON = (By.CSS_SELECTOR, "button[data-qa='signup-button']")
    SIGNUP_ERROR = (By.XPATH, "//form[@action='/signup']//p[contains(., 'already exist')]")

    # Registration Details form
    ENTER_ACCOUNT_HEADER = (By.XPATH, "//b[contains(., 'Enter Account Information')]")
    TITLE_MR = (By.ID, "id_gender1")
    TITLE_MRS = (By.ID, "id_gender2")
    REG_PASSWORD = (By.CSS_SELECTOR, "input[data-qa='password']")
    DAYS = (By.CSS_SELECTOR, "select[data-qa='days']")
    MONTHS = (By.CSS_SELECTOR, "select[data-qa='months']")
    YEARS = (By.CSS_SELECTOR, "select[data-qa='years']")
    NEWSLETTER = (By.ID, "newsletter")
    OFFERS = (By.ID, "optin")
    FIRST_NAME = (By.CSS_SELECTOR, "input[data-qa='first_name']")
    LAST_NAME = (By.CSS_SELECTOR, "input[data-qa='last_name']")
    COMPANY = (By.CSS_SELECTOR, "input[data-qa='company']")
    ADDRESS1 = (By.CSS_SELECTOR, "input[data-qa='address']")
    ADDRESS2 = (By.CSS_SELECTOR, "input[data-qa='address2']")
    COUNTRY = (By.CSS_SELECTOR, "select[data-qa='country']")
    STATE = (By.CSS_SELECTOR, "input[data-qa='state']")
    CITY = (By.CSS_SELECTOR, "input[data-qa='city']")
    ZIPCODE = (By.CSS_SELECTOR, "input[data-qa='zipcode']")
    MOBILE = (By.CSS_SELECTOR, "input[data-qa='mobile_number']")
    CREATE_ACCOUNT_BUTTON = (By.CSS_SELECTOR, "button[data-qa='create-account']")
    ACCOUNT_CREATED_HEADER = (By.CSS_SELECTOR, "h2[data-qa='account-created']")
    CONTINUE_BUTTON = (By.CSS_SELECTOR, "a[data-qa='continue-button']")

    def load(self) -> "LoginSignupPage":
        self.open("/login")
        return self

    def is_loaded(self) -> bool:
        return self.is_visible(self.LOGIN_HEADER) and self.is_visible(self.SIGNUP_HEADER)

    def login(self, email: str, password: str) -> None:
        self.type_text(self.LOGIN_EMAIL, email)
        self.type_text(self.LOGIN_PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def get_login_error(self) -> str:
        return self.get_text(self.LOGIN_ERROR)

    def start_signup(self, name: str, email: str) -> None:
        self.type_text(self.SIGNUP_NAME, name)
        self.type_text(self.SIGNUP_EMAIL, email)
        self.click(self.SIGNUP_BUTTON)

    def get_signup_error(self) -> str:
        return self.get_text(self.SIGNUP_ERROR)

    def fill_registration_form(self, user: UserProfile) -> None:
        self.find_visible(self.ENTER_ACCOUNT_HEADER)
        if user.title.lower() == "mrs":
            self.click(self.TITLE_MRS)
        else:
            self.click(self.TITLE_MR)
        self.type_text(self.REG_PASSWORD, user.password)
        self.select_by_visible_text(self.DAYS, user.birth_date)
        self.select_by_visible_text(self.MONTHS, user.birth_month)
        self.select_by_visible_text(self.YEARS, user.birth_year)
        self.click(self.NEWSLETTER)
        self.click(self.OFFERS)
        self.type_text(self.FIRST_NAME, user.first_name)
        self.type_text(self.LAST_NAME, user.last_name)
        self.type_text(self.COMPANY, user.company)
        self.type_text(self.ADDRESS1, user.address1)
        self.type_text(self.ADDRESS2, user.address2)
        self.select_by_visible_text(self.COUNTRY, user.country)
        self.type_text(self.STATE, user.state)
        self.type_text(self.CITY, user.city)
        self.type_text(self.ZIPCODE, user.zipcode)
        self.type_text(self.MOBILE, user.mobile_number)
        self.click(self.CREATE_ACCOUNT_BUTTON)

    def register_user(self, user: UserProfile) -> None:
        self.start_signup(user.name, user.email)
        self.fill_registration_form(user)

    def is_account_created(self) -> bool:
        return self.is_visible(self.ACCOUNT_CREATED_HEADER)

    def click_continue(self) -> None:
        self.click(self.CONTINUE_BUTTON)
