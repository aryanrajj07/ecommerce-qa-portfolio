"""Centralized settings loader combining config.yaml and environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = PROJECT_ROOT / "config" / "config.yaml"

load_dotenv(PROJECT_ROOT / ".env")


def _load_yaml() -> dict[str, Any]:
    with CONFIG_FILE.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _to_bool(value: str | bool, default: bool = False) -> bool:
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Typed runtime configuration accessible across tests, pages, and utilities."""

    base_url: str
    ae_api_base_url: str
    fakestore_api_base_url: str
    browser: str
    headless: bool
    window_size: str
    explicit_wait: int
    page_load_timeout: int
    screenshot_on_failure: bool
    db_engine: str
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    sqlite_path: Path
    screenshots_dir: Path
    logs_dir: Path
    allure_results_dir: Path


def get_settings() -> Settings:
    raw = _load_yaml()
    app = raw["application"]
    browser = raw["browser"]
    db = raw["database"]
    rep = raw["reporting"]

    return Settings(
        base_url=os.getenv("BASE_URL", app["base_url"]).rstrip("/"),
        ae_api_base_url=os.getenv("AE_API_BASE_URL", app["ae_api_base_url"]).rstrip("/"),
        fakestore_api_base_url=os.getenv(
            "FAKESTORE_API_BASE_URL", app["fakestore_api_base_url"]
        ).rstrip("/"),
        browser=os.getenv("BROWSER", browser["name"]).lower(),
        headless=_to_bool(os.getenv("HEADLESS", browser["headless"]), default=True),
        window_size=os.getenv("WINDOW_SIZE", browser["window_size"]),
        explicit_wait=int(os.getenv("EXPLICIT_WAIT", browser["explicit_wait"])),
        page_load_timeout=int(
            os.getenv("PAGE_LOAD_TIMEOUT", browser["page_load_timeout"])
        ),
        screenshot_on_failure=_to_bool(
            os.getenv("SCREENSHOT_ON_FAILURE", browser["screenshot_on_failure"]),
            default=True,
        ),
        db_engine=os.getenv("DB_ENGINE", db["engine"]).lower(),
        db_host=os.getenv("DB_HOST", db["host"]),
        db_port=int(os.getenv("DB_PORT", db["port"])),
        db_name=os.getenv("DB_NAME", db["name"]),
        db_user=os.getenv("DB_USER", db["user"]),
        db_password=os.getenv("DB_PASSWORD", db["password"]),
        sqlite_path=PROJECT_ROOT / os.getenv("SQLITE_DB_PATH", db["sqlite_path"]),
        screenshots_dir=PROJECT_ROOT / rep["screenshots_dir"],
        logs_dir=PROJECT_ROOT / rep["logs_dir"],
        allure_results_dir=PROJECT_ROOT / rep["allure_results"],
    )


SETTINGS = get_settings()
