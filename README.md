# Amazon Reviews Data Warehouse

A data engineering case study that transforms Amazon customer reviews and product metadata into an analytical data warehouse using Python, PostgreSQL and SQL.

## 1. Project Overview

This project builds a data warehouse using the Amazon Reviews dataset for the **Clothing, Shoes and Jewelry** category.

The objective is to transform raw customer reviews and product metadata into clean, structured and analysis-ready data.

The project follows:
- Medallion Architecture (Bronze, Silver and Gold)
- Kimball dimensional modelling
- Python-based ETL
- PostgreSQL for data storage
- SQL for transformations and analytics

## 2. Business Questions

The warehouse supports two main analytical requirements:

1. What is the average customer review rating for each product category, per month?
2. What is the average customer review rating for each brand, per month?

The analysis also includes the number of reviews contributing to each average.

## 3. Architecture

```text
Amazon Reviews CSV Files
          |
          v
    BRONZE LAYER
    Raw data ingestion
          |
          v
    SILVER LAYER
    Data cleaning
    Standardisation
    Category parsing
    Data validation
          |
          v
     GOLD LAYER
     Dimensional model
          |
          v
   Business Analytics
   Category ratings/month
   Brand ratings/month
```

### Bronze Layer

Stores the original source data in PostgreSQL.

Tables:
- `bronze.raw_reviews`
- `bronze.raw_product_metadata`

The original source columns are retained, with standardised column names and ingestion timestamps.

### Silver Layer

Cleans and standardises the source data.

Tables:
- `silver.silver_reviews`
- `silver.silver_products`
- `silver.silver_product_categories`

Transformations include:
- Standardising text fields and missing values.
- Converting Unix timestamps into review dates.
- Converting ratings and numeric fields into appropriate data types.
- Parsing nested product category data.
- Extracting helpful and total votes.
- Validating review ratings and identifiers.

### Gold Layer

Implements a Kimball-style dimensional data warehouse.

Tables:

| Table | Purpose |
|---|---|
| `gold.fact_reviews` | Central review fact table |
| `gold.dim_product` | Product information |
| `gold.dim_category` | Product category information |
| `gold.dim_date` | Date attributes |
| `gold.bridge_product_category` | Handles products belonging to multiple categories |

**Fact table grain:** One row represents one customer review.

A bridge table handles the many-to-many relationship between products and categories.

A review is counted once for every category associated with its product in category-level analysis. Therefore, category totals can overlap and are not additive.

## 4. Data Model

The dimensional model uses:
- One fact table.
- Three dimension tables.
- One bridge table.

See [`diagrams/gold_warehouse_erd.md`](diagrams/gold_warehouse_erd.md) for the entity relationship diagram.

## 5. Technology Stack

- Python
- PostgreSQL
- SQL
- Pandas
- SQLAlchemy
- Psycopg2
- Git and GitHub

## 6. Project Structure

```text
amazon-reviews-data-warehouse/
│
├── diagrams/
│   └── gold_warehouse_erd.md
│
├── scripts/
│   ├── bronze/
│   │   └── load_bronze.py
│   ├── silver/
│   │   └── build_silver.py
│   ├── gold/
│   │   └── build_gold.py
│   └── run_pipeline.py
│
├── sql/
│   ├── silver/
│   │   └── 01_create_silver_tables.sql
│   └── gold/
│       ├── 01_create_gold_tables.sql
│       └── 02_load_gold_tables.sql
│
├── tests/
│   └── 01_gold_data_quality.sql
│
├── data/
│   └── raw/  (source CSV files, not committed)
│
├── requirements.txt
└── .gitignore
```

## 7. Dataset

The project uses two Amazon Reviews source files:

- `reviews_Clothing_Shoes_and_Jewelry_5.csv`
- `metadata_category_clothing_shoes_and_jewelry_only.csv`

Dataset characteristics:

| Dataset | Rows |
|---|---:|
| Reviews | 278,677 |
| Product metadata | 23,033 |
| Product-category assignments | 56,381 |
| Unique categories | 2,053 |

The dataset contains historical reviews from March 2003 to July 2014.

Raw CSV files are not included in this repository.

## 8. Data Quality

Data quality checks include:

- Duplicate review detection.
- Rating validation (ratings must be between 1 and 5).
- Missing review date checks.
- Product completeness checks.
- Fact table referential integrity.
- Bridge table referential integrity.

The saved SQL checks are available in:

`tests/01_gold_data_quality.sql`

All saved Gold quality checks were executed successfully against the local PostgreSQL database.

Missing product brands are retained as NULL in the Silver layer. For brand-level reporting, missing brands are grouped under `Unknown`.

## 9. Running the Project

### Prerequisites

- Python 3.10 or later
- PostgreSQL
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/basituntoo/amazon-reviews-data-warehouse.git
cd amazon-reviews-data-warehouse
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Prepare the dataset

Download the two source CSV files and place them in:

```text
data/raw/
```

### Step 4: Prepare PostgreSQL

Create a PostgreSQL database named:

```text
amazon_reviews_dw
```

The Python scripts currently connect to a local PostgreSQL instance using the `postgres` user and prompt for the database password.

The `psql` command-line client must also be available for the master pipeline.

### Step 5: Run the ETL pipeline

```bash
python scripts/run_pipeline.py
```

The master pipeline executes the stages in order:

1. Bronze ingestion.
2. Silver table creation.
3. Silver transformation.
4. Gold table creation.
5. Gold data loading.

**Important:** This pipeline is designed for an empty database. The Bronze and Silver scripts include safeguards against loading into already-populated tables. Do not rerun it against an existing populated database without preparing a fresh database.

### Step 6: Run data quality checks

```bash
psql -U postgres -d amazon_reviews_dw -f tests/01_gold_data_quality.sql
```

## 10. Analytical Queries

The Gold warehouse supports the following analyses:

**Average rating by category and month**

Joins the review fact table with the date dimension, product-category bridge and category dimension.

**Average rating by brand and month**

Joins the review fact table with the product and date dimensions. Missing brands are grouped under `Unknown`.

Both analyses calculate average ratings and review counts.

## 11. Future Improvements

Potential extensions include:

- Automating data quality tests as pipeline assertions.
- Adding incremental loading and update handling.
- Implementing pipeline logging and monitoring.
- Adding automated integration tests.
- Migrating the warehouse to Google BigQuery.
- Building a dashboard for business users.

## 12. Author

**Abdul Basit Untoo**

Data Engineer | SQL | Python | PostgreSQL | Data Warehousing

GitHub: [basituntoo](https://github.com/basituntoo)
