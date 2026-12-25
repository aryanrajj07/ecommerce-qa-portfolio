"""Base Page Object containing reusable Selenium actions and explicit waits."""

from __future__ import annotations

from selenium.common.exceptions import ElementClickInterceptedException, TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from config.settings import SETTINGS
from utils.logger import get_logger

logger = get_logger(__name__)


class BasePage:
    """Base class inherited by all page objects."""

    def __init__(self, driver: WebDriver, base_url: str | None = None) -> None:
        self.driver = driver
        self.base_url = (base_url or SETTINGS.base_url).rstrip("/")
        self.wait = WebDriverWait(driver, SETTINGS.explicit_wait)

    def open(self, path: str = "/") -> None:
        url = f"{self.base_url}/{path.lstrip('/')}" if path != "/" else f"{self.base_url}/"
        logger.info("Navigating to %s", url)
        self.driver.get(url)
        self.dismiss_overlays()

    def dismiss_overlays(self) -> None:
        """Hide Google vignette/anchor ad overlays that frequently intercept clicks."""
        script = """
        document.querySelectorAll(
          'ins.adsbygoogle, iframe[id^="aswift_"], div[id^="google_ads_iframe"], .fc-consent-root'
        ).forEach(el => {
          el.style.display = 'none';
          el.style.visibility = 'hidden';
          el.style.pointerEvents = 'none';
        });
        """
        try:
            self.driver.execute_script(script)
        except Exception:
            pass

    def find(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_visible(self, locator: tuple[str, str]) -> WebElement:
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator: tuple[str, str]) -> list[WebElement]:
        return self.driver.find_elements(*locator)

    def click(self, locator: tuple[str, str]) -> None:
        self.dismiss_overlays()
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        try:
            element.click()
        except ElementClickInterceptedException:
            logger.warning("Click intercepted on %s; retrying with JavaScript click.", locator)
            self.dismiss_overlays()
            self.driver.execute_script("arguments[0].click();", element)

    def type_text(self, locator: tuple[str, str], text: str, clear: bool = True) -> None:
        element = self.find_visible(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        if clear:
            element.clear()
        element.send_keys(text)

    def select_by_visible_text(self, locator: tuple[str, str], text: str) -> None:
        element = self.find(locator)
        Select(element).select_by_visible_text(text)

    def get_text(self, locator: tuple[str, str]) -> str:
        return self.find_visible(locator).text.strip()

    def is_visible(self, locator: tuple[str, str], timeout: int = 5) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def hover(self, locator: tuple[str, str]) -> None:
        element = self.find_visible(locator)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        ActionChains(self.driver).move_to_element(element).perform()

    def current_url(self) -> str:
        return self.driver.current_url

    def title(self) -> str:
        return self.driver.title
