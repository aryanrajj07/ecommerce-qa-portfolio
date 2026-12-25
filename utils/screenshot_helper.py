"""Screenshot capture helper integrated with Allure and pytest-html."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import allure
from selenium.webdriver.remote.webdriver import WebDriver

from config.settings import SETTINGS
from utils.logger import get_logger

logger = get_logger(__name__)


def capture_screenshot(driver: WebDriver, name: str) -> Path:
    """Save a PNG screenshot under reports/screenshots and attach to Allure."""
    SETTINGS.screenshots_dir.mkdir(parents=True, exist_ok=True)
    safe_name = "".join(c if c.isalnum() or c in {"-", "_"} else "_" for c in name)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    filepath = SETTINGS.screenshots_dir / f"{safe_name}_{timestamp}.png"

    png_bytes = driver.get_screenshot_as_png()
    filepath.write_bytes(png_bytes)
    logger.info("Saved screenshot: %s", filepath)

    try:
        allure.attach(
            png_bytes,
            name=name,
            attachment_type=allure.attachment_type.PNG,
        )
    except Exception:
        pass

    return filepath
