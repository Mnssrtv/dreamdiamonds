from pages.product_page import ProductPage

def test_add_to_cart_and_checkout(driver):
    product = ProductPage(driver)
    product.open(
        "/collections/engagement-rings/products/"
        "love-story-engagement-ring-cushion"
    )

    product.select_dropdown("Metal", "Rose Gold")
    product.select_dropdown("Ring Size", "J")
    product.add_to_cart()
    product.go_to_checkout()
