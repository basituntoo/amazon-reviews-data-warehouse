
CREATE SCHEMA IF NOT EXISTS gold;

-- 1. Product dimension
CREATE TABLE IF NOT EXISTS gold.dim_product (
    product_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    asin TEXT NOT NULL UNIQUE,
    product_title TEXT,
    brand TEXT,
    price NUMERIC
);

-- 2. Category dimension
CREATE TABLE IF NOT EXISTS gold.dim_category (
    category_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    category_path TEXT NOT NULL UNIQUE,
    category_level_1 TEXT,
    category_level_2 TEXT,
    category_level_3 TEXT,
    category_level_4 TEXT,
    category_level_5 TEXT,
    category_level_6 TEXT,
    category_level_7 TEXT
);

-- 3. Date dimension
CREATE TABLE IF NOT EXISTS gold.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    day_of_month INTEGER,
    month_number INTEGER,
    month_name TEXT,
    quarter_number INTEGER,
    year_number INTEGER,
    day_of_week TEXT
);

-- 4. Product-category bridge
CREATE TABLE IF NOT EXISTS gold.bridge_product_category (
    product_key BIGINT NOT NULL,
    category_key BIGINT NOT NULL,
    PRIMARY KEY (product_key, category_key),
    FOREIGN KEY (product_key)
        REFERENCES gold.dim_product(product_key),
    FOREIGN KEY (category_key)
        REFERENCES gold.dim_category(category_key)
);

-- 5. Reviews fact table
CREATE TABLE IF NOT EXISTS gold.fact_reviews (
    review_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_review_id BIGINT NOT NULL UNIQUE,
    product_key BIGINT NOT NULL
        REFERENCES gold.dim_product(product_key),
    date_key INTEGER NOT NULL
        REFERENCES gold.dim_date(date_key),
    reviewer_id TEXT,
    rating NUMERIC NOT NULL CHECK (rating >= 1 AND rating <= 5),
    helpful_votes INTEGER,
    total_votes INTEGER,
    review_text TEXT,
    summary TEXT
);
