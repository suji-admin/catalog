# Product catalog

A Django and SQLite app for searching desk equipment by description, category, and tags.

## Setup and run

Requires Python 3.10 or newer. Tested with Python 3.10.9. From the cloned repository, run the following commands on macOS.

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

Every table has an auto-incrementing `INTEGER` primary key named `id`. All columns are `NOT NULL`.

| Table | Other columns | Constraints |
| --- | --- | --- |
| `catalog_category` | `name VARCHAR(100)` | Unique name |
| `catalog_tag` | `name VARCHAR(100)` | Unique name |
| `catalog_product` | `name VARCHAR(100)`, `description TEXT`, `category_id BIGINT` | `category_id` references a category |
| `catalog_product_tags` | `product_id BIGINT`, `tag_id BIGINT` | Both are foreign keys. Each product–tag pair is unique. |

## Sample data

The sample records were entered through Django admin and exported to `catalog/fixtures/catalog_sample.json`. Loading the fixture restores **5 categories, 10 tags, and 20 products**.

To try all three filters, search for `laptop bag`, select **Monitors**, and check **Portable** and **USB-C**. The only result is **Carry Screen**.

## Assumptions

- Each product belongs to one category.
- Each product can have zero or more tags.
- Selecting two tags means the product must have both tags.
- Search matches a substring anywhere in the description and accepts up to 200 characters after trimming surrounding whitespace.
- Search, one category, and any number of tags can be combined. A product must match all of them.
- If a URL names an unknown category or tag, or more than one category (for example, an edited or outdated link), the page shows an error and no products. A search over 200 characters also shows an error.

## Design decisions

- Category and tag names already have unique indexes. The database uses them to look up the names in a filter.
- Foreign-key indexes help the database find products in a category or linked to a tag.
- A description search can match text in the middle of a word or phrase, where a standard Database index offers little benefit.
- The search adds one `.filter(tags__name=...)` per selected tag. Each call narrows the results to products that also have that tag.
- `select_related("category")` and `prefetch_related("tags")` load each result's category and tags in bulk. A test checks that the page uses 4 queries for both 1 and 20 products.

## Known limitations

- Product results have no guaranteed order or sorting controls. 
- All matches appear on one page without pagination. 
- The site root (`/`) returns HTTP 404. The catalog opens at `/products/`.

## Tests

Run `python -m pytest` with the virtual environment active.

## AI usage

I used OpenAI Codex as a pair programmer. I made the design decisions, chose which tests to include, and reviewed changes before committing them.

| Area | My decisions | Codex’s work |
| --- | --- | --- |
| Data model | Each product has one category and can have several tags. A category cannot be deleted while a product uses it. | Wrote the models in `catalog/models.py` and registered them in Django admin. |
| Search | Products must match every selected tag. I kept search logic separate from the view so I could change the rules in one place. | Wrote the query in `catalog/search.py` and connected it to the view. |
| Validation | I listed edge cases and chose how to handle them. For example, an unknown tag shows an error, while a repeated tag counts once. | Implemented the rules in `catalog/forms.py`. |
| Layout | I chose the filter order, tag layout, and where errors appear. | Wrote the product list template and CSS. |
| Test coverage | I set a 100% line coverage target for models and views. From the cases Codex suggested, I chose which to include, such as checking database query counts. | Suggested test cases and wrote the selected tests in `catalog/tests/`. |
| Test organization | I asked for shared test data to reduce repetition and a leading `_` to mark helpers used only within one test file. | Wrote the shared pytest fixture and helpers. |
| README | I drafted including which sections to include and what each section to include. I modified from Codex draft and confirmed the final README. | Helped write and edit the README. |

**Verification.** I ran the tests locally and checked the filters in the browser.

**Sample data.** I entered the categories, tags, and first product through Django admin. Codex entered the remaining 19 products.