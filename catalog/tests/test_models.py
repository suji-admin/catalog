import pytest
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from catalog.models import Category, Product, Tag


pytestmark = pytest.mark.django_db


def test_category_display_name_is_its_name():
    category = Category(name="Monitors")

    assert str(category) == "Monitors"


def test_product_display_name_is_its_name():
    product = Product(name="Carry Screen")

    assert str(product) == "Carry Screen"


def test_category_with_products_is_protected(catalog):
    with pytest.raises(ProtectedError):
        catalog.carry.category.delete()


def test_empty_category_can_be_deleted():
    category = Category.objects.create(name="Unused")
    category_id = category.pk

    category.delete()

    assert not Category.objects.filter(pk=category_id).exists()


def test_duplicate_category_name_is_rejected():
    Category.objects.create(name="Monitors")

    with pytest.raises(IntegrityError), transaction.atomic():
        Category.objects.create(name="Monitors")


def test_duplicate_tag_name_is_rejected():
    Tag.objects.create(name="Portable")

    with pytest.raises(IntegrityError), transaction.atomic():
        Tag.objects.create(name="Portable")


def test_product_can_be_saved_without_tags():
    category = Category.objects.create(name="Monitors")
    product = Product.objects.create(name="Basic Monitor", description="Matte display.", category=category)

    assert not Product.objects.get(pk=product.pk).tags.exists()
