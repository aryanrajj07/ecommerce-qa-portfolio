# Master Test Plan — E-Commerce QA Portfolio

## 1. Objective
Verify the end-to-end user experience, REST API behavior, and relational database integrity of an e-commerce workflow using **Automation Exercise** (UI + public API), **Fake Store API** (independent CRUD API practice), and a **simulated MySQL 8.0 database**.

## 2. Scope
### In Scope
- Functional testing: Registration, Login/Logout, Search, Filtering, Product Details, Add/Remove Cart, Checkout, Order Placement, Order History validation.
- UI Automation: Python 3.12, Selenium WebDriver, Pytest, Page Object Model (POM).
- API Testing: Postman collections (v2.1) + Python Requests + JSON Schema validation.
- Database Testing: MySQL 8.0 schema/seed/validation queries (with SQLite local fallback for zero-setup runs).
- Defect Tracking: Jira-ready bug report templates, importable CSV, and sample observations.
- Reporting & CI/CD: Allure Report, Pytest HTML self-contained report, interactive GitHub Pages dashboard, GitHub Actions pipeline.

### Out of Scope
- Load/stress/DDoS testing against public third-party demo sites.
- Penetration testing or unauthorized access to Automation Exercise's production database.
- Real payment gateway settlement (only synthetic test card values are submitted).

## 3. Test Strategy & Levels
| Layer | Tooling | Marker | Frequency |
| --- | --- | --- | --- |
| Smoke | Pytest + Selenium / Requests / DB | `-m smoke` | Every push / PR |
| Regression | Full UI + API + DB | `-m regression` | Nightly / manual dispatch |
| API Contract | Postman + Requests + `jsonschema` | `-m api` | Every push / PR |
| Database Integrity | Pytest + PyMySQL (MySQL 8.0) | `-m db` | Every push / PR |
| End-to-End | Selenium POM | `-m e2e` | Scheduled / manual dispatch |

## 4. Environments
- **Local:** Python 3.12, Chrome (headless or headed), optional Docker MySQL 8.0 (`docker compose up -d`), auto SQLite fallback.
- **CI/CD:** GitHub Actions `ubuntu-latest` with MySQL 8.0 service container, headless Chrome, Allure CLI, and GitHub Pages deployment.

## 5. Entry & Exit Criteria
- **Entry:** Dependencies installed, target practice sites reachable, database seeded, configuration validated.
- **Exit:** 100% of planned smoke tests pass, zero unresolved Critical/Blocker defects in our framework, HTML & Allure reports archived.

## 6. Key Risks & Mitigations
| Risk | Mitigation |
| --- | --- |
| Third-party ad overlays intercept Selenium clicks | `BasePage.dismiss_overlays()` hides ad iframes + JS click fallback |
| Live practice site rate limits or slow loads | Explicit `WebDriverWait`, retry marker option, separate smoke/regression runs |
| Contributors lack local MySQL server | Dual-mode `DatabaseClient` uses real MySQL in Docker/CI and SQLite mirror locally |
| No Order History UI on Automation Exercise | Documented as a requirement gap / enhancement note and thoroughly verified in DB tests |

## 7. Deliverables
1. Requirements Specification (`docs/REQUIREMENTS.md`)
2. Test Plan (`docs/TEST_PLAN.md`)
3. Multi-tab Excel Workbook (`docs/manual_testing/ECommerce_QA_Test_Cases.xlsx`) — 35 scenarios, 85+ manual test cases, RTM, Summary Dashboard
4. Jira Bug Reports & Import CSV (`docs/jira/`)
5. Postman Collections & Environment (`api/postman/`)
6. Selenium POM + Requests + MySQL Pytest Framework (`pages/`, `tests/`, `utils/`, `database/`)
7. GitHub Actions CI/CD Workflow (`.github/workflows/qa-pipeline.yml`)
8. Live Interactive GitHub Pages QA Portfolio Dashboard (`docs/index.html`)
