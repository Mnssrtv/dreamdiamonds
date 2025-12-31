from pages.collection_page import CollectionPage


def test_collection_opens_and_has_products(driver):
    collection = CollectionPage(driver)
    collection.open("/collections/engagement-rings")
    collection.wait_ready()

    products = collection.get_product_links()
    assert products, "❌ No products found on collection page"
