from .models import Product


def search_products(*, category_name="", tag_names=(), search_text=""):
    """Build the product list from validated filter values."""
    products = Product.objects.select_related("category").prefetch_related("tags")

    if category_name:
        products = products.filter(category__name=category_name)

    # Each filter narrows the previous result, so every selected tag must match.
    for name in tag_names:
        products = products.filter(tags__name=name)

    if search_text:
        products = products.filter(description__icontains=search_text)

    return products
