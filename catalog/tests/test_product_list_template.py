from bs4 import BeautifulSoup
from django.template.loader import render_to_string

from catalog.models import Category, Tag


def _render_page(rf, *, query="", **context):
    request = rf.get("/products/", {"q": query})
    html = render_to_string("catalog/product_list.html", context, request=request)
    return BeautifulSoup(html, "html.parser")


def test_search_input_keeps_the_submitted_description(rf):
    page = _render_page(rf, query="cable & adapter")

    assert page.select_one('form[method="get"] input[name="q"]')["value"] == "cable & adapter"


def test_category_dropdown_marks_only_the_selected_option(rf):
    page = _render_page(
        rf,
        categories=[Category(name="Keyboards"), Category(name="Monitors")],
        selected_category="Monitors",
    )

    options = page.select('select[name="category"] option')
    assert {o["value"]: o.has_attr("selected") for o in options} == {
        "": False,
        "Keyboards": False,
        "Monitors": True,
    }


def test_tag_checkboxes_keep_multiple_selections(rf):
    page = _render_page(
        rf,
        tags=[Tag(name="Portable"), Tag(name="USB-C"), Tag(name="Wired")],
        selected_tags=["Portable", "USB-C"],
    )

    boxes = page.select('input[type="checkbox"][name="tag"]')
    assert {box["value"]: box.has_attr("checked") for box in boxes} == {
        "Portable": True,
        "USB-C": True,
        "Wired": False,
    }


def test_product_details_appear_in_their_own_result(rf, catalog):
    products = [catalog.folding, catalog.keyboard, catalog.desk]
    page = _render_page(rf, products=products)

    rows = {
        row.find("h2").get_text(strip=True): row.get_text(" ", strip=True)
        for row in page.select(".product-results li")
    }
    assert set(rows) == {product.name for product in products}
    for product in products:
        details = rows[product.name]
        assert product.description in details
        assert product.category.name in details
        for tag in product.tags.all():
            assert tag.name in details


def test_untagged_product_shows_a_fallback(rf, catalog):
    page = _render_page(rf, products=[catalog.basic])

    row = page.select_one(".product-results li")
    assert "No tags" in row.get_text(" ", strip=True)


def test_empty_results_explain_that_nothing_matched(rf):
    page = _render_page(rf, products=[])

    assert "No products found." in page.select_one(".product-results").get_text(strip=True)
