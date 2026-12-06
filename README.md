# Product catalog

A Django and SQLite app for searching desk equipment by description, category, and tags.

## Setup and run

Requires Python 3.10 or newer. Check with `python3 --version`. Tested with Python 3.10.9.

From the cloned repository, run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python manage.py migrate
python manage.py loaddata catalog_sample
python manage.py runserver
```

Open the [product catalog](http://127.0.0.1:8000/products/). For admin access, run `python manage.py createsuperuser` in a second terminal with the virtual environment active, then sign in to [Django admin](http://127.0.0.1:8000/admin/).

## Data model

All columns are `NOT NULL`. Each table has an auto-incrementing `INTEGER` primary key named `id`.

| Table | Other columns | Indexes |
|---|---|---|
| `catalog_category` | `name VARCHAR(100)` | Unique `name` |
| `catalog_tag` | `name VARCHAR(100)` | Unique `name` |
| `catalog_product` | `name VARCHAR(100)`, `description TEXT`, `category_id BIGINT` | `category_id` |
| `catalog_product_tags` | `product_id BIGINT`, `tag_id BIGINT` | `product_id`, `tag_id`, unique `(product_id, tag_id)` |

Each product belongs to one category and can have zero or more tags. Name indexes support category and tag lookups. Foreign-key indexes support finding the related products and loading their tags. Description search matches substrings anywhere in the text, where a standard index offers little benefit.

## Sample data and assumptions

The fixture contains **5 categories, 10 tags, and 20 products** entered through Django admin.

Description search is case-insensitive and accepts up to 200 characters after trimming. Users may select one category and multiple tags. A product must match **every selected tag**.

To check all three filters, search for `laptop bag`, select **Monitors**, and check **Portable** and **USB-C**. The expected result is **Carry Screen**.

## Tests

Run `python -m pytest` with the virtual environment active.