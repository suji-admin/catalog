import pytest
from django.urls import reverse

from catalog.models import Category, Product, Tag


pytestmark = pytest.mark.django_db


def _list_products(client, **filters):
    return client.get(reverse("product_list"), filters)


def _assert_products(response, *expected):
    # Sorting ignores presentation order while preserving duplicate results.
    actual_ids = sorted(product.pk for product in response.context["products"])
    assert actual_ids == sorted(product.pk for product in expected)


def test_no_filters_shows_every_product(client, catalog):
    response = _list_products(client)
    _assert_products(
        response, catalog.carry, catalog.folding, catalog.docking,
        catalog.keyboard, catalog.desk, catalog.basic,
    )


def test_search_matches_a_description_substring(client, catalog):
    response = _list_products(client, q="aptop ba")
    _assert_products(response, catalog.carry, catalog.folding, catalog.docking, catalog.keyboard)


def test_search_ignores_case(client, catalog):
    response = _list_products(client, q="LaPtOp BaG")
    _assert_products(response, catalog.carry, catalog.folding, catalog.docking, catalog.keyboard)


def test_search_trims_surrounding_spaces(client, catalog):
    response = _list_products(client, q="  laptop bag  ")
    _assert_products(response, catalog.carry, catalog.folding, catalog.docking, catalog.keyboard)


def test_whitespace_only_search_shows_every_product(client, catalog):
    response = _list_products(client, q="   ")
    _assert_products(
        response, catalog.carry, catalog.folding, catalog.docking,
        catalog.keyboard, catalog.desk, catalog.basic,
    )


def test_search_ignores_a_match_in_the_name_only(client, catalog):
    response = _list_products(client, q="Carry Screen")
    _assert_products(response)


def test_category_matches_its_exact_name(client, catalog):
    accessories = Category.objects.create(name="Monitors and Mounts")
    Product.objects.create(name="Wall Mount", category=accessories, description="Wall bracket")

    response = _list_products(client, category="Monitors")
    _assert_products(
        response, catalog.carry, catalog.folding, catalog.docking, catalog.desk, catalog.basic
    )


def test_single_tag_returns_products_across_categories(client, catalog):
    response = _list_products(client, tag="Portable")
    _assert_products(response, catalog.carry, catalog.folding, catalog.keyboard, catalog.desk)


def test_multiple_tags_require_every_selected_tag(client, catalog):
    response = _list_products(client, tag=["Portable", "USB-C"])
    _assert_products(response, catalog.carry, catalog.keyboard, catalog.desk)


def test_reversed_tag_order_preserves_matches(client, catalog):
    response = _list_products(client, tag=["USB-C", "Portable"])
    _assert_products(response, catalog.carry, catalog.keyboard, catalog.desk)


def test_repeated_tag_returns_each_matching_product_once(client, catalog):
    response = _list_products(client, tag=["Portable", "Portable"])
    _assert_products(response, catalog.carry, catalog.folding, catalog.keyboard, catalog.desk)


def test_description_category_and_tags_narrow_the_same_results(client, catalog):
    response = _list_products(client, q="laptop bag", category="Monitors", tag=["Portable", "USB-C"])
    _assert_products(response, catalog.carry)


def test_unknown_category_returns_no_products(client, catalog):
    response = _list_products(client, category="Cables")
    _assert_products(response)


def test_unknown_tag_alongside_valid_tag_returns_no_products(client, catalog):
    response = _list_products(client, tag=["Portable", "Waterproof"])
    _assert_products(response)


@pytest.mark.parametrize("product_count", [1, 20])
def test_full_product_page_uses_four_queries(client, django_assert_num_queries, product_count):
    category = Category.objects.create(name="Monitors")
    tag = Tag.objects.create(name="Portable")
    for index in range(product_count):
        product = Product.objects.create(
            name=f"Display {index}", category=category, description="Desk display"
        )
        product.tags.add(tag)

    # The client renders the template, including each product's category and tags.
    with django_assert_num_queries(4):
        _list_products(client)


def test_search_over_200_characters_shows_an_error(client):
    response = _list_products(client, q="x" * 201)
    assert "Search must be 200 characters or fewer." in response.content.decode()


def test_unknown_category_shows_an_error(client, catalog):
    response = _list_products(client, category="Cables")
    assert "The selected category does not exist." in response.content.decode()


def test_selecting_two_categories_shows_an_error(client, catalog):
    response = _list_products(client, category=["Monitors", "Keyboards"])
    assert "Choose only one category." in response.content.decode()


def test_unknown_tag_shows_an_error_even_with_a_valid_tag(client, catalog):
    response = _list_products(client, tag=["Portable", "Waterproof"])
    assert "One or more selected tags do not exist." in response.content.decode()


def test_blank_and_repeated_tags_count_as_one_selection(client, catalog):
    response = _list_products(client, tag=["", "Portable", "Portable"])
    assert response.context["selected_tags"] == ["Portable"]
