"""Shared Pytest fixtures, WebDriver lifecycle, reporting hooks, and Allure metadata."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Generator

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions

from config.settings import SETTINGS
from utils.api_client import APIClient
from utils.db_helper import DatabaseClient
from utils.logger import get_logger
from utils.screenshot_helper import capture_screenshot

logger = get_logger("conftest")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption("--browser", action="store", default=SETTINGS.browser, help="chrome or firefox")
    parser.addoption(
        "--headless",
        action="store",
        default="true" if SETTINGS.headless else "false",
        help="Run browser in headless mode (true/false)",
    )
    parser.addoption("--base-url", action="store", default=SETTINGS.base_url, help="Target app base URL")
    parser.addoption("--db-engine", action="store", default=SETTINGS.db_engine, help="mysql, sqlite, or auto")


def pytest_configure(config: pytest.Config) -> None:
    """Write Allure environment.properties for richer reporting."""
    SETTINGS.allure_results_dir.mkdir(parents=True, exist_ok=True)
    SETTINGS.screenshots_dir.mkdir(parents=True, exist_ok=True)
    SETTINGS.logs_dir.mkdir(parents=True, exist_ok=True)

    env_file = SETTINGS.allure_results_dir / "environment.properties"
    env_content = "\n".join(
        [
            f"Application=Automation Exercise ({config.getoption('--base-url')})",
            f"Browser={config.getoption('--browser')}",
            f"Headless={config.getoption('--headless')}",
            f"API_FakeStore={SETTINGS.fakestore_api_base_url}",
            f"API_AutomationExercise={SETTINGS.ae_api_base_url}",
            f"DB_Engine_Setting={config.getoption('--db-engine')}",
            "Framework=Pytest + Selenium + Page Object Model + Requests + MySQL",
        ]
    )
    env_file.write_text(env_content + "\n", encoding="utf-8")


@pytest.fixture(scope="function")
def driver(request: pytest.FixtureRequest) -> Generator[webdriver.Remote, None, None]:
    """Initialize and tear down Selenium WebDriver for each UI test."""
    browser = str(request.config.getoption("--browser")).lower()
    headless = str(request.config.getoption("--headless")).lower() in {"1", "true", "yes"}

    if browser == "firefox":
        options = FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        web_driver = webdriver.Firefox(options=options)
    else:
        options = ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={SETTINGS.window_size}")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-notifications")
        options.add_argument("--disable-popup-blocking")
        options.add_argument("--disable-infobars")
        # Prevent third-party ad overlays/vignettes from hijacking navigation on practice sites
        options.add_argument(
            "--host-resolver-rules="
            "MAP pagead2.googlesyndication.com 127.0.0.1,"
            "MAP googleads.g.doubleclick.net 127.0.0.1,"
            "MAP adservice.google.com 127.0.0.1,"
            "MAP tpc.googlesyndication.com 127.0.0.1,"
            "MAP securepubads.g.doubleclick.net 127.0.0.1"
        )
        # Block third-party ad iframes that sometimes intercept clicks on practice sites
        prefs = {
            "profile.default_content_setting_values.notifications": 2,
            "profile.managed_default_content_settings.popups": 2,
        }
        options.add_experimental_option("prefs", prefs)
        web_driver = webdriver.Chrome(options=options)

    web_driver.set_page_load_timeout(SETTINGS.page_load_timeout)
    if not headless:
        web_driver.maximize_window()

    logger.info("Started %s WebDriver (headless=%s) for %s", browser, headless, request.node.name)
    yield web_driver

    logger.info("Closing WebDriver for %s", request.node.name)
    web_driver.quit()


@pytest.fixture(scope="session")
def base_url(request: pytest.FixtureRequest) -> str:
    return str(request.config.getoption("--base-url")).rstrip("/")


@pytest.fixture(scope="session")
def fakestore_client() -> Generator[APIClient, None, None]:
    client = APIClient(SETTINGS.fakestore_api_base_url)
    yield client
    client.close()


@pytest.fixture(scope="session")
def ae_api_client() -> Generator[APIClient, None, None]:
    client = APIClient(SETTINGS.ae_api_base_url)
    yield client
    client.close()


@pytest.fixture(scope="function")
def db_client(request: pytest.FixtureRequest) -> Generator[DatabaseClient, None, None]:
    engine = str(request.config.getoption("--db-engine"))
    client = DatabaseClient(engine=engine)
    yield client
    client.rollback()
    client.close()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    """Attach failure screenshot automatically to both Allure and pytest-html."""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed and SETTINGS.screenshot_on_failure:
        web_driver = item.funcargs.get("driver")
        if web_driver is not None:
            try:
                screenshot_path: Path = capture_screenshot(web_driver, f"FAIL_{item.name}")
                # Attach inline screenshot to pytest-html if plugin is active
                pytest_html = item.config.pluginmanager.getplugin("html")
                if pytest_html is not None:
                    encoded = base64.b64encode(screenshot_path.read_bytes()).decode("utf-8")
                    extra = getattr(report, "extras", [])
                    extra.append(
                        pytest_html.extras.image(
                            encoded, name=f"Failure Screenshot: {item.name}"
                        )
                    )
                    report.extras = extra
            except Exception as exc:
                logger.warning("Could not capture failure screenshot: %s", exc)
