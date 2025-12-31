import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class HomePage(BasePage):

    # HEADER_MENU_ITEMS = (
    #     By.CSS_SELECTOR,
    #     "header a, header summary, header button"
    # )

    import time
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC

    from pages.base_page import BasePage

    class HomePage(BasePage):

        HEADER_MENU_ITEMS = (
            By.CSS_SELECTOR,
            "header a[href], header summary, header button"
        )

        SUB_MENU_ITEMS = (
            By.CSS_SELECTOR,
            "header a[href]"
        )

        def all_header_and_submenus_clickable(self) -> bool:
            """
            Checks:
            - Every visible header menu is clickable
            - If menu opens a submenu, all submenu items are clickable
            """

            header_items = self.driver.find_elements(*self.HEADER_MENU_ITEMS)

            assert header_items, "❌ No header menu items found"

            for item in header_items:
                try:
                    if not item.is_displayed():
                        continue

                    self.scroll_into_view(item)
                    original_url = self.driver.current_url

                    # Click header item
                    self.click_js(item)
                    time.sleep(0.6)

                    # Case 1️⃣: Navigation happened
                    if self.driver.current_url != original_url:
                        self.driver.back()
                        self.wait_ready()
                        continue

                    # Case 2️⃣: Dropdown opened
                    sub_items = item.find_elements(By.XPATH, ".//following-sibling::*//a")

                    for sub in sub_items:
                        try:
                            if sub.is_displayed():
                                self.scroll_into_view(sub)
                                self.click_js(sub)
                                time.sleep(0.5)

                                # Validate navigation
                                if self.driver.current_url != original_url:
                                    self.driver.back()
                                    self.wait_ready()
                        except Exception:
                            raise AssertionError("❌ Submenu item not clickable")

                except Exception:
                    raise AssertionError("❌ Header menu item not clickable")

            return True

    # def header_menu_is_clickable(self) -> bool:
    #     """
    #     Checks if at least one visible header menu item is clickable
    #     """
    #     menu_items = self.driver.find_elements(*self.HEADER_MENU_ITEMS)
    #
    #     for item in menu_items:
    #         try:
    #             if item.is_displayed() and item.is_enabled():
    #                 self.scroll_into_view(item)
    #                 self.click_js(item)
    #                 return True
    #         except Exception:
    #             continue

        # return False

    def set_viewport(self, width: int, height: int):
        self.driver.set_window_size(width, height)
        time.sleep(0.3)

    def slow_scroll(self, steps=6, pause=0.4):
        h = self.driver.execute_script("return document.body.scrollHeight") or 2000
        step = max(300, int(h / max(1, steps)))
        y = 0
        for _ in range(steps):
            y += step
            self.driver.execute_script(f"window.scrollTo(0, {y});")
            time.sleep(pause)
        self.driver.execute_script("window.scrollTo(0, 0);")

    def search(self, query: str):
        self.open("/")
        self.wait_ready()

        triggers = [
            "button[aria-label*='search' i]",
            "summary[aria-label*='search' i]",
            "a[href*='/search']",
        ]

        for sel in triggers:
            for el in self.driver.find_elements(By.CSS_SELECTOR, sel):
                if el.is_displayed():
                    self.click_js(el)
                    time.sleep(0.3)
                    break

        inputs = [
            "input[type='search']",
            "input[name='q']",
        ]

        for sel in inputs:
            try:
                ip = self.driver.find_element(By.CSS_SELECTOR, sel)
                if ip.is_displayed():
                    ip.clear()
                    ip.send_keys(query + "\n")
                    self.wait_ready()
                    return True
            except Exception:
                continue

        self.open(f"/search?q={query.replace(' ', '+')}")
        self.wait_ready()

    def search(self, query: str):
        # Shopify-safe search
        self.open(f"/search?q={query.replace(' ', '+')}")
        self.wait_ready()

    def all_header_and_submenus_clickable(self):
        pass
