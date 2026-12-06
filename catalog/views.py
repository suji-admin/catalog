from django.shortcuts import render

from .models import Category, Product, Tag


def filter_products(products, *, category_name="", tag_names=(), search_text=""):
    if category_name:
        products = products.filter(category__name=category_name)

    # Each selected tag narrows the queryset, so a product must match them all.
    for tag_name in tag_names:
        products = products.filter(tags__name=tag_name)

    search_text = search_text.strip()
    if search_text:
        products = products.filter(description__icontains=search_text)

    return products


def product_list(request):
    category_name = request.GET.get("category", "")
    selected_tags = request.GET.getlist("tag")
    products = filter_products(
        Product.objects.select_related("category").prefetch_related("tags"),
        category_name=category_name,
        tag_names=selected_tags,
        search_text=request.GET.get("q", ""),
    )

    context = {
        "products": products,
        "categories": Category.objects.order_by("name"),
        "selected_category": category_name,
        "tags": Tag.objects.order_by("name"),
        "selected_tags": selected_tags,
    }
    return render(request, "catalog/product_list.html", context)
