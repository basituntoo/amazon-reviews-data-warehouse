
import ast
import getpass

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# --------------------------------------------------
# 1. DATABASE CONNECTION
# --------------------------------------------------

password = getpass.getpass("Enter PostgreSQL password: ")

connection_url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="amazon_reviews_dw",
)

engine = create_engine(connection_url)

CHUNK_SIZE = 10000


# --------------------------------------------------
# 2. HELPER FUNCTIONS
# --------------------------------------------------

def clean_text(value):
    """Convert empty strings and missing values to None."""
    if pd.isna(value):
        return None

    value = str(value).strip()

    return value if value else None


def to_integer(value):
    """Convert a value to an integer, or None."""
    if pd.isna(value) or str(value).strip() == "":
        return None

    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None


def parse_categories(value):
    """
    Convert the category string into Python lists.

    Example:
    "[['Clothing', 'Women', 'Jeans']]"
    becomes:
    ['Clothing > Women > Jeans']
    """

    if pd.isna(value) or not str(value).strip():
        return []

    try:
        paths = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        return []

    if not isinstance(paths, list):
        return []

    cleaned_paths = set()

    for path in paths:
        if not isinstance(path, list):
            continue

        components = [
            str(component).strip()
            for component in path
            if component is not None and str(component).strip()
        ]

        if components:
            cleaned_paths.add(" > ".join(components))

    return sorted(cleaned_paths)


def parse_helpful(value):
    """
    Convert '[2, 5]' into (2, 5).

    First value = helpful votes.
    Second value = total votes.
    """

    if pd.isna(value) or not str(value).strip():
        return None, None

    try:
        votes = ast.literal_eval(value)

        if isinstance(votes, (list, tuple)) and len(votes) == 2:
            return to_integer(votes[0]), to_integer(votes[1])

    except (ValueError, SyntaxError, TypeError):
        pass

    return None, None


# --------------------------------------------------
# 3. CHECK THAT SILVER TABLES ARE EMPTY
# --------------------------------------------------

with engine.connect() as conn:
    tables = [
        "silver.silver_products",
        "silver.silver_reviews",
        "silver.silver_product_categories",
    ]

    for table in tables:
        count = conn.execute(
            text(f"SELECT COUNT(*) FROM {table}")
        ).scalar_one()

        if count > 0:
            raise RuntimeError(
                f"{table} already contains {count} rows. "
                "Stopping to avoid duplicate data."
            )

print("Silver tables are empty. Starting transformation...")


# --------------------------------------------------
# 4. CLEAN PRODUCT DATA
# --------------------------------------------------

metadata = pd.read_sql_query(
    """
    SELECT asin, title, brand, price,
           salesrank, imurl, description, categories
    FROM bronze.raw_product_metadata
    """,
    engine,
)

products = pd.DataFrame({
    "asin": metadata["asin"].map(clean_text),
    "title": metadata["title"].map(clean_text),
    "brand": metadata["brand"].map(clean_text),
    "price": pd.to_numeric(metadata["price"], errors="coerce"),
    "salesrank": metadata["salesrank"].map(to_integer),
    "image_url": metadata["imurl"].map(clean_text),
    "description": metadata["description"].map(clean_text),
})

products["price"] = products["price"].where(
    products["price"].notna(), None
)

if products["asin"].isna().any():
    raise ValueError("Some products have a missing ASIN.")

if products["asin"].duplicated().any():
    raise ValueError("Duplicate ASINs found in product data.")

print(f"Cleaned {len(products):,} products.")


# --------------------------------------------------
# 5. BUILD PRODUCT-CATEGORY RELATIONSHIPS
# --------------------------------------------------

category_rows = []

for _, row in metadata.iterrows():
    asin = clean_text(row["asin"])

    for category_path in parse_categories(row["categories"]):
        category_rows.append({
            "asin": asin,
            "category_path": category_path,
        })

product_categories = pd.DataFrame(
    category_rows,
    columns=["asin", "category_path"],
).drop_duplicates()

print(
    f"Prepared {len(product_categories):,} "
    "product-category assignments."
)


# --------------------------------------------------
# 6. LOAD PRODUCTS, CATEGORIES AND REVIEWS
# --------------------------------------------------

with engine.begin() as write_conn:

    # Load products first because the other tables
    # have foreign keys pointing to products.

    products.to_sql(
        "silver_products",
        con=write_conn,
        schema="silver",
        if_exists="append",
        index=False,
        chunksize=1000,
        method="multi",
    )

    print("Products loaded.")

    product_categories.to_sql(
        "silver_product_categories",
        con=write_conn,
        schema="silver",
        if_exists="append",
        index=False,
        chunksize=1000,
        method="multi",
    )

    print("Product categories loaded.")

    # Read reviews in manageable chunks.
    with engine.connect() as read_conn:

        review_chunks = pd.read_sql_query(
            """
            SELECT source_row_id, reviewer_id, asin,
                   reviewer_name, helpful, review_text,
                   overall, summary, unix_review_time
            FROM bronze.raw_reviews
            """,
            read_conn,
            chunksize=CHUNK_SIZE,
        )

        total_reviews = 0

        for chunk in review_chunks:

            # Convert Unix timestamp to UTC date.
            review_dates = pd.to_datetime(
                pd.to_numeric(
                    chunk["unix_review_time"],
                    errors="coerce",
                ),
                unit="s",
                utc=True,
                errors="coerce",
            ).dt.date

            ratings = pd.to_numeric(
                chunk["overall"],
                errors="coerce",
            )

            review_ids = pd.to_numeric(
                chunk["source_row_id"],
                errors="coerce",
            )

            asins = chunk["asin"].map(clean_text)

            # Essential validation checks.
            invalid = (
                review_ids.isna()
                | ratings.isna()
                | review_dates.isna()
                | asins.isna()
                | ~ratings.between(1, 5)
            )

            if invalid.any():
                raise ValueError(
                    f"Found {invalid.sum()} invalid reviews. "
                    "The transaction will be rolled back."
                )

            helpful_values = [
                parse_helpful(value)
                for value in chunk["helpful"]
            ]

            clean_reviews = pd.DataFrame({
                "review_id": review_ids.astype("int64"),
                "reviewer_id": chunk["reviewer_id"].map(clean_text),
                "asin": asins,
                "rating": ratings,
                "review_date": review_dates,
                "review_text": chunk["review_text"].map(clean_text),
                "summary": chunk["summary"].map(clean_text),
                "helpful_votes": [
                    value[0] for value in helpful_values
                ],
                "total_votes": [
                    value[1] for value in helpful_values
                ],
            })

            clean_reviews.to_sql(
                "silver_reviews",
                con=write_conn,
                schema="silver",
                if_exists="append",
                index=False,
                chunksize=1000,
                method="multi",
            )

            total_reviews += len(clean_reviews)

            print(f"Loaded {total_reviews:,} reviews...")

print("\nSILVER TRANSFORMATION COMPLETED!")
print(f"Products: {len(products):,}")
print(f"Product-category assignments: {len(product_categories):,}")
print(f"Reviews: {total_reviews:,}")

engine.dispose()
