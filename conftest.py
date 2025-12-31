import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options


@pytest.fixture
def driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-extensions")

    # ✅ critical: don't wait forever for full load
    options.page_load_strategy = "eager"

    drv = webdriver.Chrome(options=options)
    drv.set_page_load_timeout(45)
    drv.set_script_timeout(45)
    drv.implicitly_wait(3)

    yield drv
    drv.quit()
