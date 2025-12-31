from pages.product_page import ProductPage

def test_wishlist(driver):
    product = ProductPage(driver)
    product.open(
        "/collections/engagement-rings/products/"
        "love-story-engagement-ring-cushion"
    )
    product.toggle_wishlist()
