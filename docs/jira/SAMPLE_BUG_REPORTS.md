# Observed Quirks & Sample Jira Defect Reports

> **Transparency Note:** Defects `QA-001` through `QA-004` document **real, verifiable behaviors/quirks** observed on the public practice apps (`automationexercise.com` and `fakestoreapi.com`) or intentional UX gaps. `QA-005` is clearly marked as a simulated sample defect for portfolio Jira lifecycle demonstration.

## QA-001 — Missing Persistent Order History Page (Gap / Enhancement)
- **Module:** Order History | **Severity:** Medium | **Priority:** P3 | **Type:** Functional Gap (Real Observation)
- **URL:** `https://automationexercise.com`
- **Steps:** Register/Login → Add product → Checkout & place order → Navigate back to header menu.
- **Expected:** Logged-in user can view a dedicated **Order History** page listing past orders, statuses, and invoices.
- **Actual:** Only a one-time **Download Invoice** button is shown right after payment; no persistent Order History tab exists in navigation.
- **Impact:** Returning customers cannot inspect prior orders inside the UI. (Covered via simulated MySQL DB validation in `tests/db/test_database_validation.py`.)

## QA-002 — API Returns HTTP 200 for Error Responses (`responseCode` 400/404/405)
- **Module:** Automation Exercise API | **Severity:** Medium | **Priority:** P2 | **Type:** Bug (Real Observation)
- **URL:** `https://automationexercise.com/api/productsList` (POST) & `/verifyLogin` (invalid credentials)
- **Steps:** Send `POST /api/productsList` or `POST /api/verifyLogin` with invalid credentials.
- **Expected:** HTTP status code should match REST semantics (`405 Method Not Allowed`, `404 Not Found`, or `400 Bad Request`).
- **Actual:** Server returns HTTP `200 OK` and places `405` / `404` / `400` inside the JSON body (`responseCode`).
- **Impact:** API clients checking only HTTP status codes may falsely treat failed requests as successful.

## QA-003 — Fake Store API Returns HTTP 200 With Empty Body for Non-Existent Product ID
- **Module:** Fake Store API | **Severity:** Low | **Priority:** P3 | **Type:** Bug (Real Observation)
- **URL:** `https://fakestoreapi.com/products/999999`
- **Steps:** Send `GET https://fakestoreapi.com/products/999999`.
- **Expected:** HTTP `404 Not Found` with descriptive JSON error message.
- **Actual:** Server returns HTTP `200 OK` with an empty response body.
- **Impact:** Client parsers calling `response.json()` unconditionally throw a JSON decode error.

## QA-004 — Third-Party Vignette/Overlay Ads Intercept Selenium Clicks
- **Module:** UI Usability / Automation | **Severity:** Low | **Priority:** P3 | **Type:** Usability Issue (Real Observation)
- **URL:** `https://automationexercise.com`
- **Steps:** Navigate across homepage, products, and login pages.
- **Expected:** Primary navigation links and CTAs should remain unobstructed.
- **Actual:** Full-screen ad iframes occasionally overlay clickable elements, throwing `ElementClickInterceptedException` in automated browsers and disrupting user flows.
- **Workaround in Framework:** `BasePage.dismiss_overlays()` hides ad iframes and falls back to JS click when needed.

## QA-005 — *(Simulated Sample)* Cart Subtotal Fails to Refresh Immediately on Quantity Removal
- **Module:** Shopping Cart | **Severity:** High | **Priority:** P2 | **Type:** Sample Training Defect
- **Purpose:** Demonstrates full Jira defect workflow (`Open → In Progress → Fixed → Retest → Closed`).
- **Steps:** Add 2 items to cart → Remove item 1 → Observe header badge/subtotal before manual refresh.
- **Expected:** Subtotal recalculates instantaneously via async update.
- **Actual (Simulated):** Subtotal shows stale total until full page reload.
