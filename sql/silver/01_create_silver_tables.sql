
-- AMAZON REVIEWS DATA WAREHOUSE
-- SILVER LAYER TABLE CREATION

CREATE SCHEMA IF NOT EXISTS silver;

-- 1. Clean product data
CREATE TABLE IF NOT EXISTS silver.silver_products (
    asin TEXT PRIMARY KEY,
    title TEXT,
    brand TEXT,
    price NUMERIC(10,2),
    salesrank BIGINT,
    image_url TEXT,
    description TEXT
);

-- 2. Product-category relationships
CREATE TABLE IF NOT EXISTS silver.silver_product_categories (
    asin TEXT NOT NULL,
    category_path TEXT NOT NULL,
    PRIMARY KEY (asin, category_path),
    FOREIGN KEY (asin)
        REFERENCES silver.silver_products(asin)
);

-- 3. Clean review data
CREATE TABLE IF NOT EXISTS silver.silver_reviews (
    review_id BIGINT PRIMARY KEY,
    reviewer_id TEXT,
    asin TEXT NOT NULL,
    rating NUMERIC(2,1) NOT NULL,
    review_date DATE NOT NULL,
    review_text TEXT,
    summary TEXT,
    helpful_votes INTEGER,
    total_votes INTEGER,
    CONSTRAINT silver_reviews_rating_check
        CHECK (rating >= 1 AND rating <= 5),
    FOREIGN KEY (asin)
        REFERENCES silver.silver_products(asin)
);
