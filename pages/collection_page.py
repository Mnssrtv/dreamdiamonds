import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException

from pages.base_page import BasePage


class CollectionPage(BasePage):
    PRODUCT_LINKS = (By.CSS_SELECTOR, "a[href*='/products/']")

    def get_product_links(self):
        urls = []
        for a in self.driver.find_elements(*self.PRODUCT_LINKS):
            href = a.get_attribute("href")
            if href and href not in urls:
                urls.append(href)
        return urls

    # ---------- Drawer ----------
    def _drawer_root(self):
        # Prefer the real scrollable drawer + filter form first (matches your screenshot)
        candidates = [
            (By.CSS_SELECTOR, ".drawer__scrollable"),
            (By.CSS_SELECTOR, "form.filter-form"),
            (By.CSS_SELECTOR, ".drawer__content"),
            (By.CSS_SELECTOR, "[role='dialog']"),
            (By.CSS_SELECTOR, ".drawer"),
            (By.CSS_SELECTOR, ".facets"),
            (By.CSS_SELECTOR, "details[open]"),
        ]
        for by, sel in candidates:
            for el in self.driver.find_elements(by, sel):
                try:
                    if el.is_displayed():
                        return el
                except Exception:
                    continue
        return None

    def open_filters(self):
        triggers = [
            (By.CSS_SELECTOR, "button[aria-label*='filter' i]"),
            (By.CSS_SELECTOR, "button[title*='filter' i]"),
            (By.XPATH, "//button[contains(translate(.,'FILTER','filter'),'filter')]"),
            (By.XPATH, "//summary[contains(translate(.,'FILTER','filter'),'filter')]"),
        ]
        for by, sel in triggers:
            for el in self.driver.find_elements(by, sel):
                try:
                    if el.is_displayed() and el.is_enabled():
                        self.scroll_into_view(el)
                        self.click_js(el)
                        WebDriverWait(self.driver, 10).until(lambda d: self._drawer_root() is not None)
                        return True
                except Exception:
                    continue

        self.safe_screenshot("filter_open_not_found")
        raise AssertionError("❌ Could not open filter drawer")

    def expand_all_sections(self):
        root = self._drawer_root() or self.driver
        clicked = 0

        # Shopify themes commonly use buttons with aria-controls + aria-expanded
        triggers = root.find_elements(By.CSS_SELECTOR, "button[aria-controls], summary, .collapsible-trigger")

        for t in triggers:
            try:
                if not t.is_displayed():
                    continue

                txt = (t.text or "").strip().lower()
                if txt in ("filter", "filters", "x", ""):
                    continue

                # If aria-expanded exists and is already true, skip (prevents closing)
                aria_expanded = (t.get_attribute("aria-expanded") or "").strip().lower()
                if aria_expanded == "true":
                    continue

                # If it has "is-open" class, skip
                cls = (t.get_attribute("class") or "").lower()
                if "is-open" in cls or "open" == cls:
                    continue

                self.scroll_into_view(t)
                self.click_js(t)
                time.sleep(0.25)
                clicked += 1
            except Exception:
                continue

        return clicked

    def click_option_anywhere(self, value_contains: str):
        """
        Older generic method kept for compatibility.
        """
        root = self._drawer_root() or self.driver
        want = value_contains.strip().lower()

        def text_lower(el):
            try:
                return (el.text or "").strip().lower()
            except Exception:
                return ""

        def inner_text(el):
            try:
                return (self.driver.execute_script("return (arguments[0].innerText || '').trim();", el) or "").strip()
            except Exception:
                return ""

        for _ in range(10):
            try:
                root = self._drawer_root() or self.driver

                inputs = root.find_elements(By.CSS_SELECTOR, "input[type='checkbox'], input[type='radio']")
                for inp in inputs:
                    try:
                        if not inp.is_displayed():
                            continue

                        attrs = " ".join([
                            (inp.get_attribute("value") or ""),
                            (inp.get_attribute("name") or ""),
                            (inp.get_attribute("id") or ""),
                            (inp.get_attribute("aria-label") or ""),
                            (inp.get_attribute("data-value") or ""),
                        ]).strip().lower()

                        lab = None
                        inp_id = inp.get_attribute("id")
                        if inp_id:
                            labs = root.find_elements(By.CSS_SELECTOR, f"label[for='{inp_id}']")
                            if labs:
                                lab = labs[0]

                        if not lab:
                            try:
                                lab = inp.find_element(By.XPATH, "./ancestor::label[1]")
                            except Exception:
                                lab = None

                        lab_text = ""
                        if lab:
                            lab_text = (text_lower(lab) + " " + inner_text(lab)).strip().lower()

                        if (want in lab_text) or (want in attrs):
                            if lab and lab.is_displayed():
                                self.scroll_into_view(lab)
                                self.click_js(lab)
                            else:
                                self.driver.execute_script("arguments[0].click();", inp)

                            time.sleep(0.7)
                            return True

                    except StaleElementReferenceException:
                        continue
                    except Exception:
                        continue

                found = self.driver.execute_script(
                    """
                    const root = arguments[0];
                    const want = arguments[1];
                    const all = root.querySelectorAll('label,button,a,span,div,li');
                    for (const el of all) {
                      const t = (el.innerText || '').trim().toLowerCase();
                      if (t && t.includes(want)) { el.scrollIntoView({block:'center'}); el.click(); return true; }
                    }
                    return false;
                    """,
                    root, want
                )
                if found:
                    time.sleep(0.7)
                    return True

                time.sleep(0.4)

            except StaleElementReferenceException:
                time.sleep(0.4)

        self.safe_screenshot(f"option_not_found_{value_contains}")
        raise AssertionError(f"❌ Could not find option in filter drawer: {value_contains}")

    # ---------- Best method for Shopify facet inputs ----------
    def click_filter_value(self, value: str):
        root = self._drawer_root() or self.driver
        value = (value or "").strip()
        if not value:
            raise AssertionError("❌ click_filter_value called with empty value")

        want = value.lower()

        # Try 1: click by input @value (exact/contains)
        xpaths = [
            f""".//input[(@type='checkbox' or @type='radio')
                 and translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')='{want}']""",
            f""".//input[(@type='checkbox' or @type='radio')
                 and contains(translate(@value,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'),'{want}')]""",
        ]

        for xp in xpaths:
            for _ in range(4):
                try:
                    root = self._drawer_root() or self.driver
                    inputs = root.find_elements(By.XPATH, xp)
                    if not inputs:
                        break

                    inp = inputs[0]

                    # Already selected? don't toggle off
                    try:
                        if inp.is_selected():
                            return True
                    except Exception:
                        pass

                    # Prefer clicking label
                    try:
                        label = inp.find_element(By.XPATH, "./ancestor::label[1]")
                        self.scroll_into_view(label)
                        self.click_js(label)
                    except Exception:
                        self.driver.execute_script("arguments[0].click();", inp)

                    time.sleep(0.8)
                    return True

                except StaleElementReferenceException:
                    time.sleep(0.2)
                except Exception:
                    time.sleep(0.2)

        # Try 2: label innerText contains (best for "Solitaire (12)")
        try:
            root = self._drawer_root() or self.driver
            found = self.driver.execute_script(
                """
                const root = arguments[0];
                const want = arguments[1];
                const labels = root.querySelectorAll('label');
                for (const lab of labels) {
                  const t = (lab.innerText || '').trim().toLowerCase();
                  if (t && t.includes(want)) {
                    lab.scrollIntoView({block:'center'});
                    lab.click();
                    return true;
                  }
                }
                return false;
                """,
                root, want
            )
            if found:
                time.sleep(0.8)
                return True
        except Exception:
            pass

        # On failure: capture available options (so you SEE what exists)
        options = []
        try:
            root = self._drawer_root() or self.driver
            options = self.driver.execute_script(
                """
                const root = arguments[0];
                const out = [];
                root.querySelectorAll('label').forEach(lab => {
                  const t = (lab.innerText || '').trim();
                  if (t) out.push(t);
                });
                return out.slice(0, 80);
                """,
                root
            ) or []
        except Exception:
            pass

        self.safe_screenshot(f"filter_value_not_found_{value}")

        raise AssertionError(
            f"❌ Filter value not found/clickable: {value}\n"
            f"🔎 First visible options in drawer (up to 80):\n- " + "\n- ".join(options[:80])
        )

    # ---------- Required by your failing test ----------
    def set_filters_and_validate(self, filters=None, *, expand_sections=True, timeout=15, **kwargs):
        """
        Apply filters in the collection drawer and validate that the page updates.

        Supports BOTH:
          1) page.set_filters_and_validate(["Round", "1.04"])
          2) page.set_filters_and_validate(shape="Round", carat="1.04", metal="White Gold")
             (any keyword is accepted; values are what matter)
          3) page.set_filters_and_validate(filters={"Shape": ["Round"]})
        """

        # ---- normalize all incoming filters into a flat list of strings ----
        flat = []

        # a) positional filters
        if filters is not None:
            if isinstance(filters, str):
                flat.append(filters)
            elif isinstance(filters, dict):
                for _, vals in filters.items():
                    if isinstance(vals, (list, tuple, set)):
                        flat.extend([str(v) for v in vals])
                    else:
                        flat.append(str(vals))
            elif isinstance(filters, (list, tuple, set)):
                flat.extend([str(v) for v in filters])
            else:
                flat.append(str(filters))

        # b) keyword filters like shape="Round", carat="1.04"
        for _, val in kwargs.items():
            if val is None:
                continue
            if isinstance(val, (list, tuple, set)):
                flat.extend([str(v) for v in val if str(v).strip()])
            else:
                flat.append(str(val))

        flat = [f.strip() for f in flat if str(f).strip()]
        if not flat:
            raise AssertionError("❌ set_filters_and_validate called with no filters")

        # ---- snapshot BEFORE ----
        before_url = self.driver.current_url
        before_links = self.get_product_links()

        # ---- open + expand ----
        self.open_filters()
        if expand_sections:
            try:
                self.expand_all_sections()
            except Exception:
                pass

        # ---- apply each filter value ----
        for f in flat:
            self.click_filter_value(f)

        # ---- helpers for validation ----
        def any_selected():
            try:
                root = self._drawer_root() or self.driver
                inputs = root.find_elements(By.CSS_SELECTOR, "input[type='checkbox'], input[type='radio']")
                for inp in inputs:
                    try:
                        if inp.is_selected():
                            return True
                        aria = (inp.get_attribute("aria-checked") or "").strip().lower()
                        if aria == "true":
                            return True
                    except Exception:
                        continue
            except Exception:
                pass

            try:
                root = self._drawer_root() or self.driver
                pressed = root.find_elements(By.CSS_SELECTOR, "[aria-pressed='true'], .active, .is-active, .selected")
                return any(el.is_displayed() for el in pressed)
            except Exception:
                return False

        def changed(_):
            try:
                if self.driver.current_url != before_url:
                    return True
            except Exception:
                pass

            try:
                after_links = self.get_product_links()
                if after_links != before_links:
                    return True
            except Exception:
                pass

            return any_selected()

        try:
            WebDriverWait(self.driver, timeout).until(changed)
        except TimeoutException:
            self.safe_screenshot("filters_not_applied_or_no_change")
            raise AssertionError(
                f"❌ Filters did not appear to apply / no detectable change.\n"
                f"Filters: {flat}\n"
                f"URL before: {before_url}\n"
                f"URL after:  {self.driver.current_url}\n"
                f"Links before: {len(before_links)}\n"
                f"Links after:  {len(self.get_product_links())}"
            )

        return True
