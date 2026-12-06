from django.shortcuts import render

from .forms import ProductSearchForm
from .models import Category, Product, Tag
from .search import search_products


def product_list(request):
    categories = list(Category.objects.order_by("name"))
    tags = list(Tag.objects.order_by("name"))
    form = ProductSearchForm(request.GET, categories=categories, tags=tags)

    if form.is_valid():
        products = search_products(
            category_name=form.cleaned_data["category"],
            tag_names=form.cleaned_data["tag"],
            search_text=form.cleaned_data["q"],
        )
    else:
        products = Product.objects.none()

    context = {
        "form": form,
        "products": products,
        "categories": categories,
        "selected_category": form.cleaned_data.get("category", ""),
        "tags": tags,
        "selected_tags": form["tag"].value(),
    }
    return render(request, "catalog/product_list.html", context)
