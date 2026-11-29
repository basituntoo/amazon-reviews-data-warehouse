
import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# --------------------------------------------------
# 1. PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

REVIEWS_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "reviews_Clothing_Shoes_and_Jewelry_5.csv"
)

METADATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "metadata_category_clothing_shoes_and_jewelry_only.csv"
)

DATABASE = "amazon_reviews_dw"
DB_USER = "postgres"
DB_HOST = "localhost"
DB_PORT = 5432

CHUNK_SIZE = 10000


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def create_database_connection():

    password = getpass.getpass(
        "Enter your PostgreSQL password: "
    )

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=DB_USER,
        password=password,
        host=DB_HOST,
        port=DB_PORT,
        database=DATABASE,
    )

    engine = create_engine(connection_url)

    # Check that the database connection works
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    print("Successfully connected to PostgreSQL.")

    return engine


# --------------------------------------------------
# 3. CHECK BRONZE TABLES
# --------------------------------------------------

def check_tables_are_empty(engine):

    query = text("""
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'bronze'
          AND table_name IN (
              'raw_reviews',
              'raw_product_metadata'
          );
    """)

    with engine.connect() as connection:
        existing_tables = connection.execute(query).fetchall()

    if existing_tables:
        raise RuntimeError(
            "Bronze tables already exist. "
            "Stopping to avoid overwriting existing data."
        )

    print("Bronze tables do not exist yet. Safe to proceed.")


# --------------------------------------------------
# 4. CREATE BRONZE TABLES
# --------------------------------------------------

def create_bronze_tables(engine):

    statements = [

"""
CREATE TABLE bronze.raw_reviews (
    source_row_id TEXT,
    reviewer_id TEXT,
    asin TEXT,
    reviewer_name TEXT,
    helpful TEXT,
    review_text TEXT,
    overall TEXT,
    summary TEXT,
    unix_review_time TEXT,
    review_time TEXT,
    ingested_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
""",

        """
        CREATE TABLE bronze.raw_product_metadata (
            metadataid TEXT,
            asin TEXT,
            salesrank TEXT,
            imurl TEXT,
            categories TEXT,
            title TEXT,
            description TEXT,
            price TEXT,
            related TEXT,
            brand TEXT,
            ingested_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
        );
        """
    ]

    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))

    print("Bronze tables created successfully.")


# --------------------------------------------------
# 5. LOAD CSV FILE INTO POSTGRESQL
# --------------------------------------------------

def load_csv(engine, file_path, table_name):

    total_rows = 0

    print(f"\nLoading {file_path.name}...")

    for chunk in pd.read_csv(
        file_path,
        dtype=str,
        chunksize=CHUNK_SIZE,
        keep_default_na=False,
        encoding="utf-8"
    ):
        # Preserve the original CSV index as source_row_id
               # Rename original CSV columns to match PostgreSQL
        if table_name == "raw_reviews":
            chunk = chunk.rename(columns={
                "Unnamed: 0": "source_row_id",
                "reviewerID": "reviewer_id",
                "reviewerName": "reviewer_name",
                "reviewText": "review_text",
                "unixReviewTime": "unix_review_time",
                "reviewTime": "review_time"
            })

        chunk.to_sql(
            name=table_name,
            con=engine,
            schema="bronze",
            if_exists="append",
            index=False,
            method="multi",
            chunksize=1000
        )

        total_rows += len(chunk)

        print(f"Loaded {total_rows:,} rows...")

    print(
        f"Finished loading {table_name}: "
        f"{total_rows:,} rows."
    )

    return total_rows


# --------------------------------------------------
# 6. MAIN ETL PROCESS
# --------------------------------------------------

def main():

    print("Starting Bronze ingestion...")

    # Check that source files exist
    if not REVIEWS_FILE.exists():
        raise FileNotFoundError(REVIEWS_FILE)

    if not METADATA_FILE.exists():
        raise FileNotFoundError(METADATA_FILE)

    engine = create_database_connection()

    try:

        check_tables_are_empty(engine)

        create_bronze_tables(engine)

        reviews_count = load_csv(
            engine,
            REVIEWS_FILE,
            "raw_reviews"
        )

        metadata_count = load_csv(
            engine,
            METADATA_FILE,
            "raw_product_metadata"
        )

        print("\nBRONZE INGESTION COMPLETED")

        print(f"Reviews loaded: {reviews_count:,}")
        print(f"Products loaded: {metadata_count:,}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
