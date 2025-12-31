from selenium.webdriver.common.by import By

from pages.home_page import HomePage
from pages.collection_page import CollectionPage
from pages.product_page import ProductPage


ENGAGEMENT_PDP = (
    "/collections/engagement-rings/products/"
    "love-story-engagement-ring-cushion"
)

COLLECTIONS = [
    "/collections/engagement-rings",
    "/collections/tennis-bracelets",
]

SEARCH_QUERY = "Halo Ring"


def test_search_flow(driver):
    home = HomePage(driver)
    home.open("/")
    home.wait_ready()

    home.search(SEARCH_QUERY)

    products = home.wait.until(
        lambda d: d.find_elements(By.CSS_SELECTOR, "a[href*='/products/']")
    )
    assert products, "❌ No products visible in search results"


def test_collections_and_products(driver):
    product = ProductPage(driver)

    product.open(ENGAGEMENT_PDP)
    product.select_dropdown("Metal", "Rose Gold")
    product.select_dropdown("Ring Size", "J")
    product.add_to_cart()
    product.go_to_checkout()

    for col in COLLECTIONS:
        collection = CollectionPage(driver)
        collection.open(col)
        collection.wait_ready()

        product_links = collection.get_product_links()
        assert product_links, f"❌ No products found in collection {col}"
