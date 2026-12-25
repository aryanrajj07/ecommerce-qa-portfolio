"""Database integrity and business-rule validation tests (MySQL / SQLite mirror).

NOTE: Validates a simulated e-commerce QA database (MySQL 8.0 in CI/Docker or
SQLite mirror locally), NOT the production database of automationexercise.com.
"""

from __future__ import annotations

import uuid
import allure
import pytest


@allure.feature("Database Validation (MySQL / SQLite Mirror)")
@pytest.mark.db
class TestDatabaseValidation:
    @allure.story("Seed Data Presence")
    @pytest.mark.smoke
    def test_core_tables_are_populated(self, db_client):
        expected_tables = [
            "users",
            "categories",
            "products",
            "cart_items",
            "orders",
            "order_items",
            "payments",
        ]
        for table in expected_tables:
            count = db_client.fetch_scalar(f"SELECT COUNT(*) AS cnt FROM {table}")
            assert count is not None and count > 0, f"Table '{table}' should contain seed records"

    @allure.story("Uniqueness Check")
    @pytest.mark.regression
    def test_no_duplicate_user_emails(self, db_client):
        rows = db_client.fetch_all(
            "SELECT email, COUNT(*) AS cnt FROM users GROUP BY email HAVING COUNT(*) > 1"
        )
        assert rows == [], f"Found duplicate emails: {rows}"

    @allure.story("Product Data Quality")
    @pytest.mark.regression
    def test_no_invalid_product_prices_or_negative_stock(self, db_client):
        rows = db_client.fetch_all(
            "SELECT id, sku, name, price, stock_qty FROM products "
            "WHERE price <= 0 OR stock_qty < 0 OR name IS NULL OR TRIM(name) = ''"
        )
        assert rows == [], f"Invalid product records detected: {rows}"

    @allure.story("Product Catalog Completeness")
    @pytest.mark.regression
    def test_all_products_belong_to_valid_category(self, db_client):
        orphans = db_client.fetch_all(
            "SELECT p.id, p.name, p.category_id FROM products p "
            "LEFT JOIN categories c ON p.category_id = c.id "
            "WHERE c.id IS NULL"
        )
        assert orphans == [], f"Products missing valid category: {orphans}"

    @allure.story("No Duplicate SKUs")
    @pytest.mark.regression
    def test_product_skus_are_unique(self, db_client):
        rows = db_client.fetch_all(
            "SELECT sku, COUNT(*) AS cnt FROM products GROUP BY sku HAVING COUNT(*) > 1"
        )
        assert rows == [], f"Duplicate SKUs found: {rows}"

    @allure.story("Order Financial Integrity")
    @pytest.mark.smoke
    @pytest.mark.regression
    def test_order_totals_match_sum_of_order_items(self, db_client):
        mismatches = db_client.fetch_all(
            "SELECT o.id, o.order_number, o.total_amount, "
            "COALESCE(SUM(oi.quantity * oi.unit_price), 0) AS computed_total "
            "FROM orders o "
            "LEFT JOIN order_items oi ON o.id = oi.order_id "
            "GROUP BY o.id, o.order_number, o.total_amount "
            "HAVING ABS(o.total_amount - COALESCE(SUM(oi.quantity * oi.unit_price), 0)) > 0.01"
        )
        assert mismatches == [], f"Order total mismatches found: {mismatches}"

    @allure.story("Payment Reconciliation")
    @pytest.mark.regression
    def test_payment_amount_matches_order_total(self, db_client):
        rows = db_client.fetch_all(
            "SELECT o.order_number, o.total_amount, p.amount_paid "
            "FROM orders o "
            "INNER JOIN payments p ON o.id = p.order_id "
            "WHERE ABS(o.total_amount - p.amount_paid) > 0.01"
        )
        assert rows == [], f"Payment amount discrepancies: {rows}"

    @allure.story("Refund Business Rule")
    @pytest.mark.regression
    def test_cancelled_orders_are_refunded(self, db_client):
        rows = db_client.fetch_all(
            "SELECT o.order_number, o.status, p.payment_status "
            "FROM orders o "
            "INNER JOIN payments p ON o.id = p.order_id "
            "WHERE o.status = 'CANCELLED' AND p.payment_status <> 'REFUNDED'"
        )
        assert rows == [], f"Cancelled orders without REFUNDED status: {rows}"

    @allure.story("Order History Aggregation")
    @pytest.mark.regression
    def test_user_order_history_query(self, db_client):
        rows = db_client.fetch_all(
            "SELECT u.email, COUNT(o.id) AS order_count, "
            "COALESCE(SUM(CASE WHEN o.status <> 'CANCELLED' THEN o.total_amount ELSE 0 END), 0) AS net_spend "
            "FROM users u LEFT JOIN orders o ON u.id = o.user_id "
            "GROUP BY u.id, u.email ORDER BY net_spend DESC"
        )
        assert len(rows) >= 4
        aarav = next(r for r in rows if r["email"] == "aarav.sharma@example.test")
        assert aarav["order_count"] == 2
        assert abs(float(aarav["net_spend"]) - 1400.00) < 0.01

    @allure.story("Cart Referential Integrity")
    @pytest.mark.regression
    def test_cart_items_reference_valid_users_and_products(self, db_client):
        rows = db_client.fetch_all(
            "SELECT c.id FROM cart_items c "
            "LEFT JOIN users u ON c.user_id = u.id "
            "LEFT JOIN products p ON c.product_id = p.id "
            "WHERE u.id IS NULL OR p.id IS NULL"
        )
        assert rows == [], f"Orphan cart items found: {rows}"

    @allure.story("CRUD Persistence & Rollback Safety")
    @pytest.mark.regression
    def test_insert_update_delete_user_transaction(self, db_client):
        email = f"db_txn_{uuid.uuid4().hex[:8]}@example.test"
        db_client.execute(
            "INSERT INTO users (full_name, email, password_hash, country, city) "
            "VALUES (%s, %s, %s, %s, %s)",
            ("Temp QA User", email, "hash_demo", "India", "Pune"),
        )
        inserted = db_client.fetch_one("SELECT full_name, city FROM users WHERE email = %s", (email,))
        assert inserted is not None and inserted["city"] == "Pune"

        db_client.execute("UPDATE users SET city = %s WHERE email = %s", ("Hyderabad", email))
        updated = db_client.fetch_one("SELECT city FROM users WHERE email = %s", (email,))
        assert updated is not None and updated["city"] == "Hyderabad"

        deleted = db_client.execute("DELETE FROM users WHERE email = %s", (email,))
        assert deleted == 1
        assert db_client.fetch_one("SELECT id FROM users WHERE email = %s", (email,)) is None
        db_client.rollback()

    @allure.story("Constraint Enforcement - Duplicate Email Rejected")
    @pytest.mark.negative
    @pytest.mark.regression
    def test_duplicate_email_insert_raises_integrity_error(self, db_client):
        with pytest.raises(Exception):
            db_client.execute(
                "INSERT INTO users (full_name, email, password_hash, country, city) "
                "VALUES (%s, %s, %s, %s, %s)",
                ("Duplicate User", "aarav.sharma@example.test", "hash_dup", "India", "Delhi"),
            )
        db_client.rollback()
