
-- AMAZON REVIEWS DATA WAREHOUSE
-- GOLD DATA QUALITY TESTS

-- TEST 1: Check duplicate reviews
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT source_review_id) AS unique_reviews,
    COUNT(*) - COUNT(DISTINCT source_review_id)
        AS duplicate_reviews
FROM gold.fact_reviews;


-- TEST 2: Check invalid ratings
SELECT COUNT(*) AS invalid_rating_count
FROM gold.fact_reviews
WHERE rating IS NULL
   OR rating < 1
   OR rating > 5;


-- TEST 3: Check reviews with missing dates in Silver
SELECT COUNT(*) AS missing_review_dates
FROM silver.silver_reviews
WHERE review_date IS NULL;


-- TEST 4: Check product completeness
SELECT
    COUNT(*) AS total_products,
    COUNT(asin) AS products_with_asin,
    COUNT(*) FILTER (
        WHERE brand IS NOT NULL AND TRIM(brand) <> ''
    ) AS products_with_brand,
    COUNT(*) FILTER (
        WHERE brand IS NULL OR TRIM(brand) = ''
    ) AS products_without_brand
FROM gold.dim_product;


-- TEST 5: Check fact table referential integrity
SELECT
    COUNT(*) FILTER (
        WHERE p.product_key IS NULL
    ) AS invalid_product_keys,
    COUNT(*) FILTER (
        WHERE d.date_key IS NULL
    ) AS invalid_date_keys
FROM gold.fact_reviews f
LEFT JOIN gold.dim_product p
    ON f.product_key = p.product_key
LEFT JOIN gold.dim_date d
    ON f.date_key = d.date_key;


-- TEST 6: Check bridge table referential integrity
SELECT
    COUNT(*) FILTER (
        WHERE p.product_key IS NULL
    ) AS invalid_product_keys,
    COUNT(*) FILTER (
        WHERE c.category_key IS NULL
    ) AS invalid_category_keys
FROM gold.bridge_product_category b
LEFT JOIN gold.dim_product p
    ON b.product_key = p.product_key
LEFT JOIN gold.dim_category c
    ON b.category_key = c.category_key;
