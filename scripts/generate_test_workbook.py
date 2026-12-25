"""Generates the styled multi-tab Excel manual testing workbook and docs/data/qa_data.json.

Produces:
  - docs/manual_testing/ECommerce_QA_Test_Cases.xlsx
  - docs/data/qa_data.json
"""

from __future__ import annotations

import json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
XLSX_PATH = ROOT / "docs" / "manual_testing" / "ECommerce_QA_Test_Cases.xlsx"
JSON_PATH = ROOT / "docs" / "data" / "qa_data.json"

REQUIREMENTS = [
    ("FR-01", "User Registration", "New users can register with unique email, password, DOB, and full address; duplicates rejected.", "High", "Manual, UI, API, DB"),
    ("FR-02", "Login & Logout", "Registered users authenticate with valid credentials, log out cleanly, and see errors for invalid creds.", "Critical", "Manual, UI, API"),
    ("FR-03", "Account Deletion", "Authenticated users can delete their test account permanently.", "Medium", "Manual, UI, API"),
    ("FR-04", "Product Search", "Users search products by keyword; unmatched keywords return zero items.", "High", "Manual, UI, API"),
    ("FR-05", "Product Filtering", "Users filter products by category/subcategory and brand.", "High", "Manual, UI"),
    ("FR-06", "Product Details", "Product detail page displays name, category, price, availability, condition, brand, and quantity input.", "High", "Manual, UI, API"),
    ("FR-07", "Add to Cart", "Users add single, multiple, or custom-quantity products with accurate price x quantity totals.", "Critical", "Manual, UI, DB"),
    ("FR-08", "Remove from Cart", "Users remove items from cart; removing last item displays empty-cart message.", "High", "Manual, UI"),
    ("FR-09", "Checkout", "Guest users are prompted to sign in; authenticated users review delivery/billing address and add comments.", "Critical", "Manual, UI"),
    ("FR-10", "Order Placement", "Users submit payment details, receive order confirmation banner, and download invoice link.", "Critical", "Manual, UI, DB"),
    ("FR-11", "Order History", "Order history persistence and totals reconcile per customer (simulated DB; gap noted on AE UI).", "Medium", "Manual, DB"),
    ("FR-12", "API CRUD & Schema", "REST APIs enforce HTTP status codes, JSON schemas, headers, and error messages.", "High", "Postman, Requests"),
    ("NFR-01", "Performance", "API GET requests respond within 5s SLA under normal load.", "Medium", "Postman, Requests"),
    ("NFR-02", "CI/CD & Reporting", "Tests run headlessly in GitHub Actions with failure screenshots, HTML, and Allure reports.", "High", "GitHub Actions, Allure"),
    ("NFR-03", "Data Integrity", "MySQL database enforces PK, FK, UNIQUE constraints, CHECK rules, and payment reconciliation.", "High", "MySQL, Pytest DB"),
]

# (Scenario ID, Req ID, Module, Scenario Description, Layer)
SCENARIOS = [
    ("TS-01", "FR-01", "User Registration", "Verify successful registration with valid unique details", "UI / Manual"),
    ("TS-02", "FR-01", "User Registration", "Verify registration rejects duplicate email address", "UI / Manual"),
    ("TS-03", "FR-01", "User Registration", "Verify mandatory field validations on registration form", "Manual"),
    ("TS-04", "FR-02", "Login & Logout", "Verify login with valid email and password", "UI / Manual"),
    ("TS-05", "FR-02", "Login & Logout", "Verify login fails with incorrect or blank credentials", "UI / Manual"),
    ("TS-06", "FR-02", "Login & Logout", "Verify user can log out and session clears", "UI / Manual"),
    ("TS-07", "FR-03", "User Registration", "Verify authenticated user can delete account", "UI / API"),
    ("TS-08", "FR-04", "Product Search", "Verify search returns matching products for valid keywords", "UI / API"),
    ("TS-09", "FR-04", "Product Search", "Verify search handles unmatched, blank, and special-char inputs", "UI / Manual"),
    ("TS-10", "FR-05", "Product Filtering", "Verify filtering by Women/Men/Kids categories and subcategories", "UI / Manual"),
    ("TS-11", "FR-05", "Product Filtering", "Verify filtering products by brand links", "UI / Manual"),
    ("TS-12", "FR-06", "Product Details", "Verify all product metadata fields render on detail page", "UI / Manual"),
    ("TS-13", "FR-06", "Product Details", "Verify quantity input validation and boundaries", "Manual"),
    ("TS-14", "FR-07", "Add to Cart", "Verify adding a single product from catalog to cart", "UI / Manual"),
    ("TS-15", "FR-07", "Add to Cart", "Verify adding multiple distinct products to cart", "UI / Manual"),
    ("TS-16", "FR-07", "Add to Cart", "Verify custom quantity updates line-item total accurately", "UI / Manual"),
    ("TS-17", "FR-08", "Remove from Cart", "Verify removing one item keeps other cart items intact", "Manual"),
    ("TS-18", "FR-08", "Remove from Cart", "Verify removing final item shows empty-cart state", "UI / Manual"),
    ("TS-19", "FR-09", "Checkout", "Verify guest checkout prompts Register/Login modal", "UI / Manual"),
    ("TS-20", "FR-09", "Checkout", "Verify delivery and billing addresses match registered profile", "UI / Manual"),
    ("TS-21", "FR-10", "Order Placement", "Verify successful order placement with test card details", "UI / E2E"),
    ("TS-22", "FR-10", "Order Placement", "Verify payment form rejects missing or invalid fields", "Manual"),
    ("TS-23", "FR-10", "Order Placement", "Verify invoice download link is displayed post-order", "UI / E2E"),
    ("TS-24", "FR-11", "Order History", "Verify order history gap observation on Automation Exercise UI", "Manual"),
    ("TS-25", "FR-11", "Order History", "Verify order history totals and status aggregations in SQL", "DB"),
    ("TS-26", "FR-12", "API Testing", "Verify Fake Store API GET products, single product, categories, limit/sort", "API"),
    ("TS-27", "FR-12", "API Testing", "Verify Fake Store API POST, PUT, PATCH, DELETE CRUD lifecycle", "API"),
    ("TS-28", "FR-12", "API Testing", "Verify Fake Store API negative auth and unknown product behavior", "API"),
    ("TS-29", "FR-12", "API Testing", "Verify Automation Exercise API products, brands, and search", "API"),
    ("TS-30", "FR-12", "API Testing", "Verify Automation Exercise API account create/verify/update/delete", "API"),
    ("TS-31", "NFR-01", "API Testing", "Verify API response time meets < 5s SLA and schema contract", "API"),
    ("TS-32", "NFR-03", "Database Testing", "Verify seed data presence across all 7 relational tables", "DB"),
    ("TS-33", "NFR-03", "Database Testing", "Verify duplicate email/SKU checks and invalid product constraints", "DB"),
    ("TS-34", "NFR-03", "Database Testing", "Verify order_items sum matches order total and payment reconciliation", "DB"),
    ("TS-35", "NFR-03", "Database Testing", "Verify cancelled order refunds, FK integrity, and CRUD rollback", "DB"),
]

# Build 85 detailed manual test cases mapped to scenarios & requirements
def build_test_cases() -> list[dict[str, str]]:
    raw = [
        # User Registration (10)
        ("FR-01", "TS-01", "User Registration", "Register new user with valid details", "On Home page, guest session", "1. Click Signup/Login 2. Enter name & unique email 3. Fill full account info 4. Click Create Account", "Faker unique user", "ACCOUNT CREATED banner displays and Continue logs user in", "Critical", "Positive", "Automated (UI)", "test_register_login_logout_and_delete_user"),
        ("FR-01", "TS-02", "User Registration", "Reject duplicate email on signup", "User account already exists", "1. Go to /login 2. Enter existing name & email 3. Click Signup", "Existing registered email", "Error 'Email Address already exist!' is displayed", "High", "Negative", "Automated (UI)", "test_register_with_existing_email_shows_error"),
        ("FR-01", "TS-03", "User Registration", "Signup with blank name field", "On /login page", "1. Leave Name blank 2. Enter valid email 3. Click Signup", "name='', email='test@example.test'", "Browser required validation prevents submission", "Medium", "Negative", "Manual", "-"),
        ("FR-01", "TS-03", "User Registration", "Signup with blank email field", "On /login page", "1. Enter valid name 2. Leave Email blank 3. Click Signup", "name='QA User', email=''", "Browser required validation prevents submission", "Medium", "Negative", "Manual", "-"),
        ("FR-01", "TS-03", "User Registration", "Signup with malformed email format", "On /login page", "1. Enter name 2. Enter invalid email format 3. Click Signup", "email='qa-invalid-email'", "HTML5 email validation blocks submission", "Medium", "Negative", "Manual", "-"),
        ("FR-01", "TS-03", "User Registration", "Registration missing password field", "On Account Information form", "1. Leave Password empty 2. Fill address fields 3. Submit", "password=''", "Form prevents creation and highlights password", "High", "Negative", "Manual", "-"),
        ("FR-01", "TS-03", "User Registration", "Registration missing mandatory address fields", "On Account Information form", "1. Enter password 2. Leave Address1/State/City empty 3. Submit", "address1=''", "Form prevents creation until required fields populated", "High", "Negative", "Manual", "-"),
        ("FR-01", "TS-01", "User Registration", "Select Title Mrs and newsletter opt-in", "On Account Information form", "1. Choose Mrs radio 2. Check Newsletter & Special Offers 3. Submit", "title='Mrs', optin=True", "Account created successfully with opt-ins checked", "Low", "Positive", "Manual", "-"),
        ("FR-01", "TS-01", "User Registration", "Country dropdown supports multiple regions", "On Account Information form", "1. Open Country select 2. Choose India / United States", "country='India'", "Selected country persists into checkout delivery address", "Medium", "Positive", "Manual", "-"),
        ("FR-03", "TS-07", "User Registration", "Delete newly registered account", "Logged in as test user", "1. Click Delete Account in header 2. Confirm banner 3. Click Continue", "Active QA account", "ACCOUNT DELETED displayed and user signed out", "High", "Positive", "Automated (UI)", "test_register_login_logout_and_delete_user"),

        # Login & Logout (9)
        ("FR-02", "TS-04", "Login & Logout", "Login with valid email and password", "Registered user exists", "1. Go to /login 2. Enter valid creds 3. Click Login", "Valid QA account", "Header displays 'Logged in as <name>'", "Critical", "Positive", "Automated (UI)", "test_register_login_logout_and_delete_user"),
        ("FR-02", "TS-05", "Login & Logout", "Login with unregistered email", "Guest session", "1. Go to /login 2. Enter unknown email & password 3. Submit", "nonexistent_user_qa@example.test", "Error 'Your email or password is incorrect!' shown", "High", "Negative", "Automated (UI)", "test_login_with_invalid_credentials"),
        ("FR-02", "TS-05", "Login & Logout", "Login with valid email and wrong password", "Registered user exists", "1. Go to /login 2. Enter valid email & bad password 3. Submit", "wrong_pass='Invalid@999'", "Error 'Your email or password is incorrect!' shown", "High", "Negative", "Automated (UI)", "test_login_with_invalid_credentials"),
        ("FR-02", "TS-05", "Login & Logout", "Login with blank email and password", "On /login page", "1. Leave email & password blank 2. Click Login", "email='', password=''", "Required-field validation prevents submission", "Medium", "Negative", "Manual", "-"),
        ("FR-02", "TS-05", "Login & Logout", "Password field masks input characters", "On /login page", "1. Type password into login password box 2. Inspect input type", "type='password'", "Characters are masked as bullets/dots", "Medium", "Security", "Manual", "-"),
        ("FR-02", "TS-06", "Login & Logout", "Logout redirects to login page", "User is logged in", "1. Click Logout in top header", "Authenticated session", "Session ends and URL navigates to /login", "Critical", "Positive", "Automated (UI)", "test_register_login_logout_and_delete_user"),
        ("FR-02", "TS-06", "Login & Logout", "Browser back button after logout does not restore session", "User just logged out", "1. Click browser Back 2. Reload page", "Logged-out browser", "Header still shows Signup / Login, not logged-in user", "High", "Security", "Manual", "-"),
        ("FR-02", "TS-04", "Login & Logout", "Login email check is case-insensitive / trimmed", "Registered user exists", "1. Enter email with uppercase letters 2. Submit", "EMAIL@EXAMPLE.TEST", "Document actual case-handling consistency", "Low", "Boundary", "Manual", "-"),
        ("FR-02", "TS-05", "Login & Logout", "SQL injection string rejected safely on login", "On /login page", "1. Enter \"' OR '1'='1\" as email 2. Submit", "SQLi test payload", "Rejected safely with validation error, no auth bypass", "High", "Security", "Manual", "-"),

        # Product Search (8)
        ("FR-04", "TS-08", "Product Search", "Search valid keyword 'Top'", "On /products page", "1. Type 'Top' in search input 2. Click search button", "keyword='Top'", "SEARCHED PRODUCTS heading & matching items displayed", "High", "Positive", "Automated (UI)", "test_search_product_returns_matching_results"),
        ("FR-04", "TS-08", "Product Search", "Search valid keyword 'Dress'", "On /products page", "1. Type 'Dress' 2. Submit search", "keyword='Dress'", "Relevant dress products displayed", "High", "Positive", "Automated (UI)", "test_search_product_returns_matching_results"),
        ("FR-04", "TS-08", "Product Search", "Search valid keyword 'Jeans'", "On /products page", "1. Type 'Jeans' 2. Submit search", "keyword='Jeans'", "Jeans items displayed in catalog grid", "High", "Positive", "Automated (UI)", "test_search_product_returns_matching_results"),
        ("FR-04", "TS-09", "Product Search", "Search unmatched nonsense keyword", "On /products page", "1. Type nonsense string 2. Submit search", "zzzxxyyqq_nonexistent_product_999", "0 product cards returned under SEARCHED PRODUCTS", "Medium", "Negative", "Automated (UI)", "test_search_with_nonsense_keyword_returns_empty"),
        ("FR-04", "TS-09", "Product Search", "Search with lowercase keyword matches uppercase titles", "On /products page", "1. Search 'blue top' lowercase 2. Submit", "keyword='blue top'", "Case-insensitive match returns 'Blue Top'", "Medium", "Positive", "Manual", "-"),
        ("FR-04", "TS-09", "Product Search", "Search with blank input", "On /products page", "1. Leave search empty 2. Click search icon", "keyword=''", "Returns all products cleanly without error 500", "Low", "Boundary", "Manual", "-"),
        ("FR-04", "TS-09", "Product Search", "Search with special characters / XSS payload", "On /products page", "1. Search '<script>alert(1)</script>' 2. Submit", "XSS string", "Safely escaped with zero script execution", "High", "Security", "Manual", "-"),
        ("FR-04", "TS-08", "Product Search", "Search with leading and trailing spaces", "On /products page", "1. Search '  Top  ' 2. Submit", "keyword='  Top  '", "Input trimmed and returns Top products", "Low", "Boundary", "Manual", "-"),

        # Product Filtering (7)
        ("FR-05", "TS-10", "Product Filtering", "Filter catalog by Women > Dress", "On /products page", "1. Expand Women category 2. Click Dress", "Women > Dress", "Heading shows WOMEN - DRESS PRODUCTS with items", "High", "Positive", "Automated (UI)", "test_filter_products_by_women_dress_category"),
        ("FR-05", "TS-10", "Product Filtering", "Filter catalog by Women > Tops", "On /products page", "1. Expand Women 2. Click Tops", "Women > Tops", "Only Tops subcategory items appear", "Medium", "Positive", "Manual", "-"),
        ("FR-05", "TS-10", "Product Filtering", "Filter catalog by Men > Tshirts", "On /products page", "1. Expand Men 2. Click Tshirts", "Men > Tshirts", "Heading shows MEN - TSHIRTS PRODUCTS", "Medium", "Positive", "Manual", "-"),
        ("FR-05", "TS-10", "Product Filtering", "Filter catalog by Kids > Dress", "On /products page", "1. Expand Kids 2. Click Dress", "Kids > Dress", "Only Kids Dress items display", "Low", "Positive", "Manual", "-"),
        ("FR-05", "TS-11", "Product Filtering", "Filter catalog by brand Polo", "On /products page", "1. Click Polo in Brands sidebar", "brand='Polo'", "Heading shows BRAND - POLO PRODUCTS with items", "High", "Positive", "Automated (UI)", "test_filter_products_by_brand"),
        ("FR-05", "TS-11", "Product Filtering", "Switch directly from brand Polo to H&M", "Filtered by Polo", "1. Click H&M in Brands sidebar", "brand='H&M'", "Grid refreshes to display H&M brand products", "Medium", "Positive", "Manual", "-"),
        ("FR-05", "TS-10", "Product Filtering", "Home page displays featured products", "Guest session", "1. Open base URL 2. Verify catalog cards", "/", "Home loads with title and >= 1 featured product", "Critical", "Positive", "Automated (UI)", "test_home_page_displays_featured_products"),

        # Product Details (7)
        ("FR-06", "TS-12", "Product Details", "All Products page loads full catalog", "Guest session", "1. Navigate to /products 2. Count product cards", "/products", "ALL PRODUCTS heading with >= 10 items visible", "Critical", "Positive", "Automated (UI)", "test_all_products_page_loads"),
        ("FR-06", "TS-12", "Product Details", "Product detail shows name, category, price, availability, condition, brand", "On /products page", "1. Click View Product on item 1 2. Inspect details", "Index 0 product", "All 6 metadata attributes are non-empty and formatted", "Critical", "Positive", "Automated (UI)", "test_product_detail_page_shows_complete_metadata"),
        ("FR-06", "TS-12", "Product Details", "Product detail displays product image without broken src", "On product detail page", "1. Inspect img element naturalWidth > 0", "Index 0 image", "Product image renders crisply without 404", "Medium", "Positive", "Manual", "-"),
        ("FR-06", "TS-13", "Product Details", "Quantity selector defaults to 1", "On product detail page", "1. Read value of #quantity input", "Default load", "Default quantity equals 1", "Medium", "Positive", "Manual", "-"),
        ("FR-06", "TS-13", "Product Details", "Set custom valid quantity (4)", "On product detail page", "1. Clear quantity 2. Enter 4 3. Add to cart", "qty=4", "Cart reflects quantity 4 for that item", "High", "Positive", "Automated (UI)", "test_add_product_with_custom_quantity_calculates_total"),
        ("FR-06", "TS-13", "Product Details", "Reject zero or negative quantity", "On product detail page", "1. Try entering 0 or -2 2. Click Add to cart", "qty=0, -2", "Input min=1 prevents negative/zero cart entry", "Medium", "Boundary", "Manual", "-"),
        ("FR-06", "TS-12", "Product Details", "Submit product review with valid details", "On product detail page", "1. Enter name, email, review text 2. Click Submit", "Review form", "Success thank-you message displayed", "Low", "Positive", "Manual", "-"),

        # Add to Cart & Remove from Cart (10)
        ("FR-07", "TS-14", "Add to Cart", "Add single product from catalog", "On /products page", "1. Click Add to cart on item 1 2. Click View Cart", "Index 0", "Cart displays 1 item with quantity 1", "Critical", "Positive", "Manual", "-"),
        ("FR-07", "TS-15", "Add to Cart", "Add multiple distinct products to cart", "On /products page", "1. Add item 1 -> Continue 2. Add item 2 -> View Cart", "Indices 0 & 1", "Cart shows 2 distinct rows, qty 1 each", "Critical", "Positive", "Automated (UI)", "test_add_multiple_products_to_cart"),
        ("FR-07", "TS-16", "Add to Cart", "Line total equals unit price multiplied by quantity", "On product detail page", "1. Set qty=4 2. Add to cart 3. Compare unit*qty vs total", "qty=4", "line_total == unit_price * 4 exactly", "Critical", "Positive", "Automated (UI)", "test_add_product_with_custom_quantity_calculates_total"),
        ("FR-07", "TS-14", "Add to Cart", "Adding same product twice increments quantity", "Item 1 already in cart", "1. Return to /products 2. Add item 1 again 3. Open cart", "Duplicate add", "Quantity updates to 2 instead of duplicate row", "High", "Positive", "Manual", "-"),
        ("FR-07", "TS-14", "Add to Cart", "Cart persists across browser page refresh", "Cart has 1 item", "1. Open /view_cart 2. Refresh page (F5)", "Non-empty cart", "Item and quantity remain in cart after reload", "High", "Positive", "Manual", "-"),
        ("FR-07", "TS-14", "Add to Cart", "Modal Continue Shopping closes popup smoothly", "On /products page", "1. Click Add to cart 2. Click Continue Shopping", "Add modal", "Modal dismisses and stays on /products", "Medium", "Positive", "Automated (UI)", "test_add_multiple_products_to_cart"),
        ("FR-08", "TS-17", "Remove from Cart", "Remove one item from two-item cart", "Cart has 2 items", "1. Click delete (X) on first item", "2-item cart", "Remaining 1 item stays intact in cart", "High", "Positive", "Manual", "-"),
        ("FR-08", "TS-18", "Remove from Cart", "Remove last item displays empty-cart message", "Cart has 1 item", "1. Click delete (X) button 2. Wait for empty message", "1-item cart", "'Cart is empty!' message is visible", "Critical", "Positive", "Automated (UI)", "test_remove_product_empties_cart"),
        ("FR-08", "TS-18", "Remove from Cart", "Empty cart offers link back to products", "Empty cart page", "1. Click 'here' link inside empty cart banner", "Empty cart", "Navigates shopper back to /products", "Low", "Positive", "Manual", "-"),
        ("FR-08", "TS-17", "Remove from Cart", "Removed item does not reappear on refresh", "Item removed", "1. Refresh /view_cart after deletion", "Deleted item", "Cart stays empty after page reload", "High", "Positive", "Manual", "-"),

        # Checkout, Order Placement & Order History (10)
        ("FR-09", "TS-19", "Checkout", "Guest checkout shows Login/Register modal", "Guest with item in cart", "1. Open cart 2. Click Proceed To Checkout", "Guest session", "Checkout modal prompts Register / Login", "Critical", "Positive", "Automated (UI)", "test_guest_checkout_prompts_login_or_register"),
        ("FR-09", "TS-20", "Checkout", "Delivery and billing addresses match registration data", "Logged-in user at checkout", "1. Proceed to checkout 2. Inspect address blocks", "Registered profile", "Both Delivery & Billing contain user's address1 & city", "Critical", "Positive", "Automated (UI)", "test_complete_ecommerce_order_placement"),
        ("FR-09", "TS-20", "Checkout", "Order comment textarea accepts delivery notes", "On /checkout page", "1. Enter delivery note 2. Click Place Order", "QA automated order note", "Navigates smoothly to /payment page", "Medium", "Positive", "Automated (UI)", "test_complete_ecommerce_order_placement"),
        ("FR-10", "TS-21", "Order Placement", "Complete E2E order placement with valid test card", "Logged-in user on /payment", "1. Fill card name, number, CVC, expiry 2. Click Pay", "Synthetic card 4111...", "ORDER PLACED confirmation banner displayed", "Critical", "Positive", "Automated (E2E)", "test_complete_ecommerce_order_placement"),
        ("FR-10", "TS-22", "Order Placement", "Payment form rejects empty card number", "On /payment page", "1. Leave card number blank 2. Click Pay", "card_number=''", "HTML5 validation stops submission", "High", "Negative", "Manual", "-"),
        ("FR-10", "TS-22", "Order Placement", "Payment form rejects empty CVC", "On /payment page", "1. Leave CVC blank 2. Click Pay", "cvc=''", "Validation prevents payment submission", "High", "Negative", "Manual", "-"),
        ("FR-10", "TS-22", "Order Placement", "Payment form rejects empty expiry month/year", "On /payment page", "1. Leave expiry fields blank 2. Click Pay", "expiry=''", "Validation blocks order placement", "Medium", "Negative", "Manual", "-"),
        ("FR-10", "TS-23", "Order Placement", "Download Invoice link appears after payment", "On /payment_done page", "1. Inspect Download Invoice button href", "Placed order", "Link pointing to /download_invoice/* is visible", "High", "Positive", "Automated (E2E)", "test_complete_ecommerce_order_placement"),
        ("FR-11", "TS-24", "Order History", "Verify persistent Order History navigation gap", "Logged-in user post-order", "1. Click Continue after order 2. Inspect header menu", "Authenticated user", "Gap logged (QA-001): no Order History tab on AE UI", "Medium", "Exploratory", "Manual", "-"),
        ("FR-11", "TS-25", "Order History", "Validate customer order history query in DB", "Seeded DB", "1. Run JOIN + GROUP BY order history SQL", "aarav.sharma@example.test", "order_count=2, net_spend=1400.00 (excludes CANCELLED)", "High", "Positive", "Automated (DB)", "test_user_order_history_query"),

        # API Testing (13)
        ("FR-12", "TS-26", "API Testing", "Fake Store GET /products returns valid schema", "Public API online", "1. GET /products 2. Validate status & JSON schema", "/products", "HTTP 200, >=10 items, schema valid, <5s SLA", "Critical", "Positive", "Automated (API)", "test_get_all_products_valid_schema"),
        ("FR-12", "TS-26", "API Testing", "Fake Store GET /products/1 returns single product", "Public API online", "1. GET /products/1", "id=1", "HTTP 200, id==1, schema valid", "High", "Positive", "Automated (API)", "test_get_single_product_by_id"),
        ("FR-12", "TS-26", "API Testing", "Fake Store GET categories & filter by category", "Public API online", "1. GET /products/categories 2. GET /products/category/{c}", "First category", "All returned items match requested category", "Medium", "Positive", "Automated (API)", "test_get_categories_and_filter"),
        ("FR-12", "TS-26", "API Testing", "Fake Store GET limit=5 and sort=desc", "Public API online", "1. GET /products?limit=5&sort=desc", "limit=5, sort=desc", "Exactly 5 products returned in descending ID order", "Medium", "Positive", "Automated (API)", "test_get_products_with_limit_and_sort"),
        ("FR-12", "TS-27", "API Testing", "Fake Store POST /products creates resource", "Public API online", "1. POST JSON payload to /products", "Mock wireless mouse", "HTTP 200/201 with generated ID & matching title", "High", "Positive", "Automated (API)", "test_create_product_post"),
        ("FR-12", "TS-27", "API Testing", "Fake Store PUT /products/7 updates resource", "Public API online", "1. PUT full payload to /products/7", "Updated QA Product", "HTTP 200 and updated title returned", "High", "Positive", "Automated (API)", "test_update_product_put"),
        ("FR-12", "TS-27", "API Testing", "Fake Store PATCH /products/7 updates price", "Public API online", "1. PATCH {price: 19.95} to /products/7", "price=19.95", "HTTP 200 and patched price matches", "Medium", "Positive", "Automated (API)", "test_partial_update_product_patch"),
        ("FR-12", "TS-27", "API Testing", "Fake Store DELETE /products/6 deletes resource", "Public API online", "1. DELETE /products/6", "id=6", "HTTP 200 and deleted object ID is 6", "Medium", "Positive", "Automated (API)", "test_delete_product"),
        ("FR-12", "TS-26", "API Testing", "Fake Store GET /carts returns cart list", "Public API online", "1. GET /carts", "/carts", "HTTP 200, array with id, userId, products", "Medium", "Positive", "Automated (API)", "test_get_carts_list"),
        ("FR-12", "TS-28", "API Testing", "Fake Store POST /auth/login rejects invalid creds", "Public API online", "1. POST invalid username/password", "invalid_qa_user", "HTTP 400/401/403 returned", "High", "Negative", "Automated (API)", "test_auth_login_invalid_credentials_rejected"),
        ("FR-12", "TS-28", "API Testing", "Fake Store GET /products/999999 quirk check", "Public API online", "1. GET non-existent product ID", "id=999999", "Empty body quirk handled & logged (QA-003)", "Low", "Negative", "Automated (API)", "test_get_nonexistent_product"),
        ("FR-12", "TS-29", "API Testing", "AE API GET /productsList & /brandsList", "AE API online", "1. GET /productsList 2. GET /brandsList", "GET endpoints", "responseCode=200 with non-empty products & brands", "High", "Positive", "Automated (API)", "test_get_all_products_list"),
        ("FR-12", "TS-30", "API Testing", "AE API full user CRUD lifecycle", "AE API online", "1. createAccount 2. verifyLogin 3. getUserDetail 4. updateAccount 5. deleteAccount", "Faker API user", "All 5 lifecycle steps return expected responseCode", "Critical", "Positive", "Automated (API)", "test_user_account_api_crud_lifecycle"),

        # Database Testing (10)
        ("NFR-03", "TS-32", "Database Testing", "Verify all 7 core tables are seeded", "DB connected", "1. Run SELECT COUNT(*) on each table", "7 tables", "Every table has >= 1 record", "Critical", "Positive", "Automated (DB)", "test_core_tables_are_populated"),
        ("NFR-03", "TS-33", "Database Testing", "Verify zero duplicate user emails", "DB connected", "1. GROUP BY email HAVING COUNT(*) > 1", "users table", "Returns 0 duplicate rows", "Critical", "Positive", "Automated (DB)", "test_no_duplicate_user_emails"),
        ("NFR-03", "TS-33", "Database Testing", "Verify no invalid prices or negative stock", "DB connected", "1. Query price<=0 OR stock_qty<0 OR blank name", "products table", "Returns 0 invalid records", "High", "Positive", "Automated (DB)", "test_no_invalid_product_prices_or_negative_stock"),
        ("NFR-03", "TS-33", "Database Testing", "Verify products link to valid categories", "DB connected", "1. LEFT JOIN products/categories WHERE c.id IS NULL", "products, categories", "Returns 0 orphan products", "High", "Positive", "Automated (DB)", "test_all_products_belong_to_valid_category"),
        ("NFR-03", "TS-33", "Database Testing", "Verify SKU uniqueness", "DB connected", "1. GROUP BY sku HAVING COUNT(*) > 1", "products table", "Returns 0 duplicate SKUs", "High", "Positive", "Automated (DB)", "test_product_skus_are_unique"),
        ("NFR-03", "TS-34", "Database Testing", "Reconcile order totals vs order_items sum", "DB connected", "1. JOIN orders & order_items, compare SUM vs total", "orders, order_items", "0 mismatches (>0.01 tolerance)", "Critical", "Positive", "Automated (DB)", "test_order_totals_match_sum_of_order_items"),
        ("NFR-03", "TS-34", "Database Testing", "Reconcile payment amount vs order total", "DB connected", "1. INNER JOIN orders & payments", "orders, payments", "0 payment discrepancies", "Critical", "Positive", "Automated (DB)", "test_payment_amount_matches_order_total"),
        ("NFR-03", "TS-35", "Database Testing", "Verify cancelled orders are refunded", "DB connected", "1. Filter status='CANCELLED' AND payment<>'REFUNDED'", "orders, payments", "0 unrefunded cancelled orders", "High", "Positive", "Automated (DB)", "test_cancelled_orders_are_refunded"),
        ("NFR-03", "TS-35", "Database Testing", "Verify cart referential integrity", "DB connected", "1. LEFT JOIN cart_items to users & products", "cart_items", "0 orphan cart records", "High", "Positive", "Automated (DB)", "test_cart_items_reference_valid_users_and_products"),
        ("NFR-03", "TS-35", "Database Testing", "Verify CRUD insert/update/delete & duplicate constraint", "DB connected", "1. INSERT/UPDATE/DELETE txn + rollback 2. Attempt dup email", "users table", "CRUD succeeds cleanly; duplicate email raises error", "High", "Negative", "Automated (DB)", "test_duplicate_email_insert_raises_integrity_error"),
    ]
    cases = []
    for idx, item in enumerate(raw, start=1):
        req_id, ts_id, module, title, pre, steps, data, expected, priority, ttype, auto_status, test_fn = item
        cases.append({
            "tc_id": f"TC-{idx:03d}",
            "req_id": req_id,
            "scenario_id": ts_id,
            "module": module,
            "title": title,
            "preconditions": pre,
            "steps": steps,
            "test_data": data,
            "expected_result": expected,
            "priority": priority,
            "test_type": ttype,
            "automation_status": auto_status,
            "automated_test": test_fn,
            "execution_status": "Ready",
        })
    return cases


DEFECTS = [
    ("QA-001", "Order History", "No persistent Order History page available after checkout", "Medium", "P3", "Open", "Real Observation", "Only one-time Download Invoice button appears; no Order History tab."),
    ("QA-002", "API Testing", "AE API returns HTTP 200 for 400/404/405 error payloads", "Medium", "P2", "Open", "Real Observation", "HTTP 200 returned while error code sits inside JSON responseCode."),
    ("QA-003", "API Testing", "Fake Store API returns HTTP 200 empty body for unknown ID", "Low", "P3", "Open", "Real Observation", "GET /products/999999 returns 200 with empty body instead of 404."),
    ("QA-004", "UI Usability", "Third-party ad overlays intercept primary CTA clicks", "Low", "P3", "Open", "Real Observation", "Handled via BasePage.dismiss_overlays() and JS click fallback."),
    ("QA-005", "Shopping Cart", "(Simulated Sample) Stale subtotal shown until refresh on item removal", "High", "P2", "Retest", "Simulated Sample", "Demo record illustrating full Jira defect lifecycle."),
]


def style_header(ws, row_idx: int, col_count: int) -> None:
    fill = PatternFill("solid", fgColor="1E293B")
    font = Font(color="FFFFFF", bold=True, size=10)
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for col in range(1, col_count + 1):
        cell = ws.cell(row=row_idx, column=col)
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border
    ws.row_dimensions[row_idx].height = 24


def auto_width(ws, max_width: int = 44) -> None:
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        length = 12
        for cell in col:
            val = str(cell.value or "")
            if not val.startswith("="):
                length = max(length, min(max_width, len(val) + 3))
        ws.column_dimensions[letter].width = length


def build_workbook() -> None:
    XLSX_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)

    cases = build_test_cases()
    wb = Workbook()

    # 1. Summary Dashboard
    ws_sum = wb.active
    ws_sum.title = "Summary_Dashboard"
    ws_sum.merge_cells("A1:E1")
    title = ws_sum["A1"]
    title.value = "E-Commerce QA Portfolio — Test Management Dashboard"
    title.font = Font(size=16, bold=True, color="FFFFFF")
    title.fill = PatternFill("solid", fgColor="0F172A")
    title.alignment = Alignment(horizontal="center", vertical="center")
    ws_sum.row_dimensions[1].height = 36

    ws_sum.append(["", "", "", "", ""])
    ws_sum.append(["Metric", "Count", "Notes", "", ""])
    style_header(ws_sum, 3, 3)

    metrics = [
        ("Total Requirements", "=COUNTA(Requirements!A2:A100)", "FR-01 to NFR-03"),
        ("Total Test Scenarios", "=COUNTA(Test_Scenarios!A2:A100)", "High-level user & system flows"),
        ("Total Manual Test Cases", "=COUNTA(Test_Cases!A2:A200)", "Positive, negative, boundary, security"),
        ("Automated Test Cases (UI/API/DB/E2E)", '=COUNTIF(Test_Cases!L2:L200,"Automated*")', "Mapped to Pytest suite"),
        ("Manual-Only Test Cases", '=COUNTIF(Test_Cases!L2:L200,"Manual")', "Exploratory & browser HTML5 checks"),
        ("Logged Jira Defects / Quirks", "=COUNTA(Defect_Log_Jira!A2:A100)", "4 real observations + 1 sample demo"),
    ]
    for m in metrics:
        ws_sum.append(list(m))

    ws_sum.append(["", "", ""])
    ws_sum.append(["Module", "Total Cases", "Automated Cases"])
    style_header(ws_sum, 11, 3)
    modules = [
        "User Registration", "Login & Logout", "Product Search", "Product Filtering",
        "Product Details", "Add to Cart", "Remove from Cart", "Checkout",
        "Order Placement", "Order History", "API Testing", "Database Testing",
    ]
    for mod in modules:
        ws_sum.append([
            mod,
            f'=COUNTIF(Test_Cases!D2:D200,"{mod}")',
            f'=COUNTIFS(Test_Cases!D2:D200,"{mod}",Test_Cases!L2:L200,"Automated*")',
        ])
    auto_width(ws_sum, 42)

    # 2. Requirements
    ws_req = wb.create_sheet("Requirements")
    ws_req.append(["Req ID", "Module", "Requirement Description", "Priority", "Verification Layer"])
    style_header(ws_req, 1, 5)
    for r in REQUIREMENTS:
        ws_req.append(list(r))
    ws_req.freeze_panes = "A2"
    ws_req.auto_filter.ref = f"A1:E{len(REQUIREMENTS) + 1}"
    auto_width(ws_req, 56)

    # 3. Test Scenarios
    ws_ts = wb.create_sheet("Test_Scenarios")
    ws_ts.append(["Scenario ID", "Req ID", "Module", "Scenario Description", "Layer"])
    style_header(ws_ts, 1, 5)
    for s in SCENARIOS:
        ws_ts.append(list(s))
    ws_ts.freeze_panes = "A2"
    ws_ts.auto_filter.ref = f"A1:E{len(SCENARIOS) + 1}"
    auto_width(ws_ts, 58)

    # 4. Test Cases
    ws_tc = wb.create_sheet("Test_Cases")
    tc_headers = [
        "TC ID", "Req ID", "Scenario ID", "Module", "Test Title",
        "Preconditions", "Test Steps", "Test Data", "Expected Result",
        "Priority", "Type", "Automation Status", "Mapped Pytest Function", "Execution Status",
    ]
    ws_tc.append(tc_headers)
    style_header(ws_tc, 1, len(tc_headers))
    priority_colors = {"Critical": "FEE2E2", "High": "FEF3C7", "Medium": "E0F2FE", "Low": "F1F5F9"}
    for row_idx, c in enumerate(cases, start=2):
        ws_tc.append([
            c["tc_id"], c["req_id"], c["scenario_id"], c["module"], c["title"],
            c["preconditions"], c["steps"], c["test_data"], c["expected_result"],
            c["priority"], c["test_type"], c["automation_status"], c["automated_test"],
            c["execution_status"],
        ])
        p_cell = ws_tc.cell(row=row_idx, column=10)
        p_cell.fill = PatternFill("solid", fgColor=priority_colors.get(c["priority"], "FFFFFF"))
        ws_tc.row_dimensions[row_idx].height = 28
    ws_tc.freeze_panes = "A2"
    ws_tc.auto_filter.ref = f"A1:N{len(cases) + 1}"
    auto_width(ws_tc, 40)

    # 5. Defect Log (Jira)
    ws_bug = wb.create_sheet("Defect_Log_Jira")
    bug_headers = ["Bug ID", "Module", "Summary", "Severity", "Priority", "Status", "Classification", "Notes / Evidence"]
    ws_bug.append(bug_headers)
    style_header(ws_bug, 1, len(bug_headers))
    for d in DEFECTS:
        ws_bug.append(list(d))
    ws_bug.freeze_panes = "A2"
    auto_width(ws_bug, 50)

    # 6. RTM
    ws_rtm = wb.create_sheet("RTM")
    ws_rtm.append(["Req ID", "Module", "Total Scenarios", "Total Test Cases", "Automated Cases", "Coverage Status"])
    style_header(ws_rtm, 1, 6)
    for r in REQUIREMENTS:
        req_id, mod = r[0], r[1]
        row_num = ws_rtm.max_row + 1
        ws_rtm.append([
            req_id,
            mod,
            f'=COUNTIF(Test_Scenarios!B2:B100,"{req_id}")',
            f'=COUNTIF(Test_Cases!B2:B200,"{req_id}")',
            f'=COUNTIFS(Test_Cases!B2:B200,"{req_id}",Test_Cases!L2:L200,"Automated*")',
            f'=IF(D{row_num}>0,"Covered","Planned")',
        ])
    ws_rtm.freeze_panes = "A2"
    auto_width(ws_rtm, 34)

    wb.save(XLSX_PATH)

    # Export JSON data for GitHub Pages interactive portfolio dashboard
    payload = {
        "project": "E-Commerce QA Automation Portfolio",
        "aut_url": "https://automationexercise.com",
        "fakestore_url": "https://fakestoreapi.com",
        "requirements": [
            {"id": r[0], "module": r[1], "summary": r[2], "priority": r[3], "layer": r[4]}
            for r in REQUIREMENTS
        ],
        "scenarios": [
            {"id": s[0], "req_id": s[1], "module": s[2], "description": s[3], "layer": s[4]}
            for s in SCENARIOS
        ],
        "test_cases": cases,
        "defects": [
            {
                "id": d[0], "module": d[1], "summary": d[2], "severity": d[3],
                "priority": d[4], "status": d[5], "classification": d[6], "notes": d[7],
            }
            for d in DEFECTS
        ],
        "stats": {
            "requirements": len(REQUIREMENTS),
            "scenarios": len(SCENARIOS),
            "test_cases": len(cases),
            "automated_mapped": sum(1 for c in cases if c["automation_status"].startswith("Automated")),
            "defects": len(DEFECTS),
        },
    }
    JSON_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Generated {XLSX_PATH} ({len(cases)} test cases, {len(SCENARIOS)} scenarios)")
    print(f"Generated {JSON_PATH}")


if __name__ == "__main__":
    build_workbook()
