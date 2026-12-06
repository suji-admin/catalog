from dataclasses import dataclass

import pytest

from catalog.models import Category, Product, Tag


@dataclass
class Catalog:
    carry: Product
    folding: Product
    docking: Product
    keyboard: Product
    desk: Product
    basic: Product


@pytest.fixture
def catalog(db):
    monitors = Category.objects.create(name="Monitors")
    keyboards = Category.objects.create(name="Keyboards")
    portable = Tag.objects.create(name="Portable")
    usb_c = Tag.objects.create(name="USB-C")
    travel_description = "Fits in a laptop bag."

    def product(name, category, description, *tags):
        item = Product.objects.create(name=name, category=category, description=description)
        item.tags.set(tags)
        return item

    # Only Carry Screen satisfies all three filters in the combined-search test.
    return Catalog(
        carry=product("Carry Screen", monitors, travel_description, portable, usb_c),
        folding=product("Folding Screen", monitors, travel_description, portable),
        docking=product("Docking Monitor", monitors, travel_description, usb_c),
        keyboard=product("Travel Keyboard", keyboards, travel_description, portable, usb_c),
        desk=product("Desk Screen", monitors, "Display for a shared desk.", portable, usb_c),
        basic=product("Basic Monitor", monitors, "Matte office display."),
    )
