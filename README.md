# 🛒 E-Commerce QA Automation Portfolio Project

[![Live QA Dashboard](https://img.shields.io/badge/Live%20Dashboard-GitHub%20Pages-059669?logo=githubpages&logoColor=white)](https://aryanrajj07.github.io/ecommerce-qa-portfolio/)
[![CI/CD QA Pipeline](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)](.github/workflows/qa-pipeline.yml)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.29-43B02A?logo=selenium&logoColor=white)](https://www.selenium.dev/)
[![Pytest](https://img.shields.io/badge/Pytest-8.3-0A9EDC?logo=pytest&logoColor=white)](https://docs.pytest.org/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?logo=mysql&logoColor=white)](https://www.mysql.com/)
[![Allure](https://img.shields.io/badge/Reporting-Allure%20%2B%20HTML-orange)](https://allurereport.org/)

A complete, recruiter-ready **Full-Stack Quality Assurance Portfolio Project** testing an e-commerce workflow across **Manual QA, UI Automation (POM), API Testing, Database Validation, Jira Defect Tracking, Allure Reporting, and GitHub Actions CI/CD** — designed to run out of the box locally or publish **live on GitHub Pages** in minutes.

---

## 🎯 Applications & Scope

| Layer | Target / Environment | Important Distinction |
| --- | --- | --- |
| **UI Under Test** | [Automation Exercise](https://automationexercise.com) | Live public practice e-commerce website |
| **Backend API (Site)** | `https://automationexercise.com/api` | Official public endpoints of Automation Exercise |
| **Practice CRUD API** | [Fake Store API](https://fakestoreapi.com) | Separate public REST API for practicing GET/POST/PUT/PATCH/DELETE |
| **Database Layer** | Simulated MySQL 8.0 (`docker-compose.yml` & CI) | Local/CI simulated database — **not** Automation Exercise's production DB |

### Tested E-Commerce Journeys
- User Registration & Duplicate Email Rejection
- Login, Invalid Login & Logout
- Account Deletion (cleanup for repeatability)
- Product Search (positive + negative)
- Product Filtering (Categories, Subcategories & Brands)
- Product Details Verification
- Add to Cart (single, multiple, custom quantity & line-item total calculation)
- Remove from Cart & Empty State
- Checkout & Address Verification
- Order Placement & Invoice Download Verification
- Order History Persistence *(gap noted on AE UI in `QA-001`, verified via SQL aggregations in DB tests)*

---

## 🏗️ Framework Architecture

```mermaid
flowchart LR
    A[Manual QA: Excel + Test Plan + Jira] --> B[Pytest Test Runner]
    B --> C[UI Suite: Selenium + POM]
    B --> D[API Suite: Requests + JSON Schema]
    B --> E[DB Suite: MySQL 8.0 / SQLite Mirror]
    C --> F[Automation Exercise Web UI]
    D --> G[Fake Store API & AE API]
    E --> H[Simulated E-Commerce DB]
    B --> I[Allure + HTML Reports + Screenshots]
    I --> J[GitHub Actions CI/CD]
    J --> K[Live GitHub Pages Dashboard]
```

---

## 📂 Repository Structure

```text
ecommerce-qa-portfolio/
├── .github/workflows/qa-pipeline.yml   # GitHub Actions CI/CD + MySQL 8.0 + GitHub Pages deploy
├── api/postman/                        # Importable Postman v2.1 collections & environment
├── config/                             # config.yaml + typed settings loader
├── database/                           # MySQL schema, seed data, SQLite mirror & QA SQL queries
├── docs/
│   ├── index.html                      # Live interactive GitHub Pages QA dashboard
│   ├── REQUIREMENTS.md                 # Functional & non-functional requirements (FR-01..NFR-03)
│   ├── TEST_PLAN.md                    # Master Test Plan
│   ├── data/                           # qa_data.json + last_run.json (powers dashboard)
│   ├── jira/                           # Bug template, observed quirks & Jira import CSV
│   └── manual_testing/
│       └── ECommerce_QA_Test_Cases.xlsx # Multi-tab Excel workbook (84 TCs, 35 scenarios, RTM)
├── pages/                              # Page Object Model (Base, Home, Auth, Products, Detail, Cart, Checkout)
├── scripts/                            # Excel generator & Allure summary JSON builder
├── tests/
│   ├── api/                            # 21 API tests (Fake Store + Automation Exercise)
│   ├── db/                             # 12 DB integrity & reconciliation tests
│   ├── e2e/                            # Full E2E order placement journey
│   └── ui/                             # 17 UI tests (Auth, Search, Filtering, Details, Cart)
├── utils/                              # Logger, Faker data generator, API client, DB helper, screenshots
├── conftest.py                         # Fixtures, WebDriver setup, Allure env, failure screenshots
├── docker-compose.yml                  # One-command local MySQL 8.0 container
├── pytest.ini                          # Markers, HTML & Allure config
└── requirements.txt                    # Pinned Python dependencies
```

---

## ⚡ Quick Start (Run Locally)

```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Copy environment template (optional overrides)
cp .env.example .env

# 4. Run Database tests (auto-uses MySQL if running, or zero-setup SQLite mirror!)
pytest tests/db

# 5. (Optional) Start real MySQL 8.0 with Docker and test directly against MySQL
docker compose up -d
pytest tests/db --db-engine=mysql

# 6. Run API automation suite (Fake Store + Automation Exercise)
pytest tests/api

# 7. Run Selenium UI smoke tests (headless Chrome)
pytest -m "ui and smoke" --headless=true

# 8. Run full E2E & regression UI suite
pytest -m regression --headless=true

# 9. View live HTML dashboard locally
python scripts/generate_run_summary.py
python -m http.server -d docs 8000
# Open http://localhost:8000
```

---

## 🌐 Publish Live on GitHub & GitHub Pages (Free!)

1. **Create a new GitHub repository** named `ecommerce-qa-portfolio` (public).
2. **Push this project:**
   ```bash
   git remote add origin https://github.com/aryanrajj07/ecommerce-qa-portfolio.git
   git branch -M main
   git push -u origin main
   ```
3. **Enable GitHub Pages:**
   - Go to **Settings → Pages → Build and deployment → Source**
   - Choose **GitHub Actions**
4. **Done!** The pipeline in [qa-pipeline.yml](.github/workflows/qa-pipeline.yml) will automatically:
   - Spin up **MySQL 8.0** and run DB validation tests
   - Run **API** and **Selenium headless Chrome** smoke tests
   - Generate **Allure** & **Pytest HTML** reports (uploaded as downloadable artifacts)
   - Publish your **interactive QA Portfolio Dashboard** live at:
     `https://aryanrajj07.github.io/ecommerce-qa-portfolio/`

---

## 📊 Deliverables Summary

| Deliverable | Target / Actual | Location |
| --- | --- | --- |
| Requirements Specification | 15 FR/NFRs | `docs/REQUIREMENTS.md` |
| Master Test Plan | 1 | `docs/TEST_PLAN.md` |
| Test Scenarios | 35 | `docs/manual_testing/ECommerce_QA_Test_Cases.xlsx` |
| Manual Test Cases | 84 | `docs/manual_testing/ECommerce_QA_Test_Cases.xlsx` |
| Jira Defect Reports & CSV | 4 real quirks + 1 sample | `docs/jira/` |
| Automated Tests (Pytest) | **51 collected** (UI + E2E + API + DB) | `tests/` |
| Postman Collections | 2 v2.1 collections + env | `api/postman/` |
| SQL Schema & Validation Library | 7 tables + 5 interview queries | `database/` |
| Live Portfolio Dashboard | Static HTML/CSS/JS | `docs/index.html` |
| CI/CD Pipeline | GitHub Actions + MySQL 8.0 + Pages | `.github/workflows/qa-pipeline.yml` |
