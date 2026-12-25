"""Database helper supporting MySQL (primary) and SQLite (zero-setup fallback).

IMPORTANT NOTE:
This connects to a simulated e-commerce QA database (local Docker/SQLite or
GitHub Actions MySQL 8.0 service container), NOT the production database of
automationexercise.com.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from config.settings import PROJECT_ROOT, SETTINGS
from utils.logger import get_logger

logger = get_logger(__name__)

SCHEMA_MYSQL = PROJECT_ROOT / "database" / "schema.sql"
SEED_MYSQL = PROJECT_ROOT / "database" / "seed_data.sql"
SCHEMA_SQLITE = PROJECT_ROOT / "database" / "schema_sqlite.sql"
SEED_SQLITE = PROJECT_ROOT / "database" / "seed_data_sqlite.sql"


class DatabaseClient:
    """Unified query runner across MySQL (PyMySQL) and SQLite."""

    def __init__(self, engine: str = "auto") -> None:
        self.requested_engine = engine.lower()
        self.engine: str = ""
        self.conn: Any = None
        self._connect()

    def _connect(self) -> None:
        if self.requested_engine in {"mysql", "auto"}:
            try:
                import pymysql
                import pymysql.cursors

                self.conn = pymysql.connect(
                    host=SETTINGS.db_host,
                    port=SETTINGS.db_port,
                    user=SETTINGS.db_user,
                    password=SETTINGS.db_password,
                    database=SETTINGS.db_name,
                    cursorclass=pymysql.cursors.DictCursor,
                    autocommit=False,
                    connect_timeout=3,
                )
                self.engine = "mysql"
                logger.info("Connected to MySQL database '%s' at %s:%s", SETTINGS.db_name, SETTINGS.db_host, SETTINGS.db_port)
                return
            except Exception as exc:
                if self.requested_engine == "mysql":
                    raise RuntimeError(
                        f"Failed to connect to MySQL ({SETTINGS.db_host}:{SETTINGS.db_port}/{SETTINGS.db_name}): {exc}"
                    ) from exc
                logger.warning("MySQL unavailable (%s); falling back to SQLite mirror.", exc)

        # SQLite fallback for zero-setup execution
        SETTINGS.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(SETTINGS.sqlite_path))
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        self.engine = "sqlite"
        self._bootstrap_sqlite()
        logger.info("Connected to SQLite mirror database at %s", SETTINGS.sqlite_path)

    def _bootstrap_sqlite(self) -> None:
        schema_sql = SCHEMA_SQLITE.read_text(encoding="utf-8")
        seed_sql = SEED_SQLITE.read_text(encoding="utf-8")
        self.conn.executescript(schema_sql)
        self.conn.executescript(seed_sql)
        self.conn.commit()

    def _adapt_sql(self, query: str) -> str:
        """Convert %s placeholders to ? when running on SQLite."""
        if self.engine == "sqlite":
            return query.replace("%s", "?")
        return query

    def fetch_all(self, query: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        sql = self._adapt_sql(query)
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params)
            rows = cur.fetchall()
            return [dict(row) for row in rows]
        finally:
            cur.close()

    def fetch_one(self, query: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        sql = self._adapt_sql(query)
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params)
            row = cur.fetchone()
            return dict(row) if row is not None else None
        finally:
            cur.close()

    def fetch_scalar(self, query: str, params: tuple[Any, ...] = ()) -> Any:
        row = self.fetch_one(query, params)
        if not row:
            return None
        return next(iter(row.values()))

    def execute(self, query: str, params: tuple[Any, ...] = (), commit: bool = False) -> int:
        sql = self._adapt_sql(query)
        cur = self.conn.cursor()
        try:
            cur.execute(sql, params)
            if commit:
                self.conn.commit()
            return cur.rowcount
        finally:
            cur.close()

    def rollback(self) -> None:
        self.conn.rollback()

    def commit(self) -> None:
        self.conn.commit()

    def close(self) -> None:
        if self.conn:
            self.conn.close()
            self.conn = None
