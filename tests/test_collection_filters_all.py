from pages.collection_page import CollectionPage


def test_collection_filters_all(driver):
    col = CollectionPage(driver)
    col.open("/collections/engagement-rings")
    col.wait_ready()

    col.set_filters_and_validate(
        shape="Round",
        metal="Rose",
        carat="1",
        category="Solitaire",
    )
