import os
import time
import re
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import TimeoutException


class BasePage:
    BASE_URL = "https://dreamdiamonds.com.au"

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 20)

    def open(self, path: str):
        if path.startswith("http"):
            url = path
        else:
            url = self.BASE_URL.rstrip("/") + "/" + path.lstrip("/")
        self.driver.get(url)

    def wait_ready(self, timeout=25):
        # Shopify can keep loading; don't wait for only "complete"
        WebDriverWait(self.driver, timeout).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete")
        )

    def scroll_into_view(self, el):
        self.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)

    def click_js(self, el):
        try:
            el.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", el)

    def safe_screenshot(self, name: str):
        try:
            safe = re.sub(r"[^a-zA-Z0-9_\-\.]+", "_", name)
            os.makedirs("screenshots", exist_ok=True)
            self.driver.save_screenshot(f"screenshots/{safe}.png")
        except Exception:
            pass

    def wait_visible(self, locator, timeout=15):
        try:
            return WebDriverWait(self.driver, timeout).until(
                lambda d: d.find_element(*locator).is_displayed() and d.find_element(*locator)
            )
        except TimeoutException:
            self.safe_screenshot("timeout_wait_visible")
            raise
