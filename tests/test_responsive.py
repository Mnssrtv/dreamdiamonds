import pytest
from pages.home_page import HomePage


@pytest.mark.parametrize("width,height", [
    (1920, 1080),
    (1024, 768),
    (375, 812),
])
def test_responsive(driver, width, height):
    home = HomePage(driver)

    driver.set_page_load_timeout(90)   # ⬅ prevent renderer timeout
    home.set_viewport(width, height)

    home.open("/")
    home.wait_ready()
