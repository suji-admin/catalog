from django.shortcuts import render

from .models import Category, Product, Tag


def product_list(request):
    query = request.GET.get("q", "").strip()
    category_name = request.GET.get("category", "")
    selected_tags = request.GET.getlist("tag")

    products = Product.objects.select_related("category").prefetch_related("tags")

    if query:
        products = products.filter(description__icontains=query)

    if category_name:
        products = products.filter(category__name=category_name)

    # Each selected tag narrows the queryset, so a product must match them all.
    for tag_name in selected_tags:
        products = products.filter(tags__name=tag_name)

    context = {
        "products": products,
        "categories": Category.objects.order_by("name"),
        "selected_category": category_name,
        "tags": Tag.objects.order_by("name"),
        "selected_tags": selected_tags,
    }
    return render(request, "catalog/product_list.html", context)
