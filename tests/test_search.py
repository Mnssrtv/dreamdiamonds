from pages.home_page import HomePage

def test_search_flow(driver):
    home = HomePage(driver)
    home.search("Halo Ring")
    home.slow_scroll()
