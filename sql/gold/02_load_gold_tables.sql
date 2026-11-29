
BEGIN;

-- 1. Load product dimension
INSERT INTO gold.dim_product (
    asin, product_title, brand, price
)
SELECT
    asin, title, brand, price
FROM silver.silver_products
ON CONFLICT (asin) DO NOTHING;


-- 2. Load category dimension
INSERT INTO gold.dim_category (
    category_path,
    category_level_1,
    category_level_2,
    category_level_3,
    category_level_4,
    category_level_5,
    category_level_6,
    category_level_7
)
SELECT DISTINCT
    category_path,
    split_part(category_path, ' > ', 1),
    NULLIF(split_part(category_path, ' > ', 2), ''),
    NULLIF(split_part(category_path, ' > ', 3), ''),
    NULLIF(split_part(category_path, ' > ', 4), ''),
    NULLIF(split_part(category_path, ' > ', 5), ''),
    NULLIF(split_part(category_path, ' > ', 6), ''),
    NULLIF(split_part(category_path, ' > ', 7), '')
FROM silver.silver_product_categories
ON CONFLICT (category_path) DO NOTHING;


-- 3. Load date dimension
INSERT INTO gold.dim_date (
    date_key,
    full_date,
    day_of_month,
    month_number,
    month_name,
    quarter_number,
    year_number,
    day_of_week
)
SELECT DISTINCT
    TO_CHAR(review_date, 'YYYYMMDD')::INTEGER,
    review_date,
    EXTRACT(DAY FROM review_date)::INTEGER,
    EXTRACT(MONTH FROM review_date)::INTEGER,
    TO_CHAR(review_date, 'Month'),
    EXTRACT(QUARTER FROM review_date)::INTEGER,
    EXTRACT(YEAR FROM review_date)::INTEGER,
    TO_CHAR(review_date, 'Day')
FROM silver.silver_reviews
WHERE review_date IS NOT NULL
ON CONFLICT (date_key) DO NOTHING;


-- 4. Load product-category bridge
INSERT INTO gold.bridge_product_category (
    product_key,
    category_key
)
SELECT
    p.product_key,
    c.category_key
FROM silver.silver_product_categories sc
JOIN gold.dim_product p
    ON sc.asin = p.asin
JOIN gold.dim_category c
    ON sc.category_path = c.category_path
ON CONFLICT (product_key, category_key) DO NOTHING;


-- 5. Load reviews fact table
INSERT INTO gold.fact_reviews (
    source_review_id,
    product_key,
    date_key,
    reviewer_id,
    rating,
    helpful_votes,
    total_votes,
    review_text,
    summary
)
SELECT
    r.review_id,
    p.product_key,
    TO_CHAR(r.review_date, 'YYYYMMDD')::INTEGER,
    r.reviewer_id,
    r.rating,
    r.helpful_votes,
    r.total_votes,
    r.review_text,
    r.summary
FROM silver.silver_reviews r
JOIN gold.dim_product p
    ON r.asin = p.asin
JOIN gold.dim_date d
    ON r.review_date = d.full_date
WHERE r.review_date IS NOT NULL
ON CONFLICT (source_review_id) DO NOTHING;

COMMIT;
