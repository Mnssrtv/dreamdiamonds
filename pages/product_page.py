import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class ProductPage(BasePage):

    ADD_TO_CART_BTN = (
        By.CSS_SELECTOR,
        "button[name='add'], button.product-form__submit"
    )

    def select_dropdown(self, label_text: str, value_text: str) -> bool:
        """
        Generic dropdown selector for PDP
        Example: label_text='Metal', value_text='Rose Gold'
        """
        blocks = self.driver.find_elements(By.CSS_SELECTOR, "form, fieldset, section")

        for block in blocks:
            if label_text.lower() in block.text.lower():
                selects = block.find_elements(By.TAG_NAME, "select")
                for sel in selects:
                    dropdown = Select(sel)
                    for option in dropdown.options:
                        if value_text.lower() in option.text.lower():
                            dropdown.select_by_visible_text(option.text)
                            time.sleep(0.5)
                            return True

        return False

    # ✅ Backward-compatible alias (prevents future errors)
    def select_dropdown_value(self, label_text: str, value_text: str) -> bool:
        return self.select_dropdown(label_text, value_text)

    def add_to_cart(self):
        selectors = [
            "button[name='add']",
            "button.product-form__submit",
            "form[action*='/cart/add'] button",
        ]

        for _ in range(10):
            for sel in selectors:
                try:
                    btn = self.driver.find_element(By.CSS_SELECTOR, sel)
                    if btn.is_displayed():
                        disabled = btn.get_attribute("disabled")
                        if disabled is None:
                            self.scroll_into_view(btn)
                            self.click_js(btn)
                            time.sleep(0.8)
                            return True
                except Exception:
                    continue
            time.sleep(0.4)

        self.safe_screenshot("add_to_cart_not_clickable")
        raise AssertionError("❌ Add to Cart button not clickable")


    def go_to_checkout(self) -> None:
        """
        Shopify-safe checkout navigation
        Tries drawer → falls back to direct checkout
        """
        time.sleep(1)
        self.open("/checkout")
        self.wait_ready()

    def toggle_wishlist(self) -> None:
        wishlist_selectors = [
            "[class*='wishlist']",
            "[aria-label*='wishlist']",
            "[data-wishlist]"
        ]

        for sel in wishlist_selectors:
            elements = self.driver.find_elements(By.CSS_SELECTOR, sel)
            for el in elements:
                if el.is_displayed():
                    self.scroll_into_view(el)
                    self.click_js(el)
                    time.sleep(0.5)
                    return

        raise AssertionError("❌ Wishlist button not found")
