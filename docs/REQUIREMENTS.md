# Software Requirements Specification (QA Scope)

**Application Under Test (UI & Public API):** [Automation Exercise](https://automationexercise.com)  
**Practice CRUD API:** [Fake Store API](https://fakestoreapi.com) *(separate practice service)*  
**Database Validation Layer:** Simulated E-Commerce MySQL 8.0 database *(local Docker / CI container)*

## Functional Requirements

| Req ID | Module | Requirement Summary | Verification Layer |
| --- | --- | --- | --- |
| FR-01 | User Registration | New users can register with unique email, password, DOB, and full shipping address. Duplicate emails must be rejected. | Manual, UI, API, DB |
| FR-02 | Login & Logout | Registered users can authenticate with valid email/password, view their logged-in name, log out securely, and receive an error for invalid credentials. | Manual, UI, API |
| FR-03 | Account Deletion | Authenticated users can permanently delete their account to support clean test repeatability. | Manual, UI, API |
| FR-04 | Product Search | Users can search products by keyword and receive relevant matches; unmatched keywords display zero items. | Manual, UI, API |
| FR-05 | Product Filtering | Users can filter products by Category (Women/Men/Kids & subcategories) and Brand. | Manual, UI |
| FR-06 | Product Details | Product detail pages display name, category, price, availability, condition, brand, and quantity selector. | Manual, UI, API |
| FR-07 | Add to Cart | Users can add single, multiple, or custom-quantity products to the shopping cart with accurate line-item totals. | Manual, UI, DB |
| FR-08 | Remove from Cart | Users can remove items from the cart; removing the last item displays the empty-cart state. | Manual, UI |
| FR-09 | Checkout | Guest users are prompted to sign in/register before checkout; signed-in users review delivery/billing addresses and add order notes. | Manual, UI |
| FR-10 | Order Placement | Users can submit card payment details, receive order confirmation, and see the invoice download option. | Manual, UI, DB |
| FR-11 | Order History | Order persistence and per-customer history aggregations must reconcile accurately (items, totals, refunds). *Note: Automation Exercise UI provides invoice download post-order rather than a persistent Order History page.* | Manual (gap noted), DB |
| FR-12 | API CRUD & Schema | REST endpoints must return valid HTTP status codes, JSON schemas, headers, and error codes on missing/invalid inputs. | Postman, Requests |

## Non-Functional Requirements

| Req ID | Category | Requirement Summary |
| --- | --- | --- |
| NFR-01 | Performance | API GET endpoints should respond within 5 seconds under normal test execution. |
| NFR-02 | Reliability & CI | Automated test suites must execute headlessly in GitHub Actions with failure screenshots and Allure/HTML reports. |
| NFR-03 | Data Integrity | Simulated database must enforce PK, FK, UNIQUE email/SKU, CHECK price/quantity > 0, and financial reconciliation. |
