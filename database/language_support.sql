
-- ==========================================
-- HOMEKART ENGLISH AND TELUGU SUPPORT
-- ==========================================

USE homekart;

-- Verify table structure

DESCRIBE categories;

DESCRIBE subcategories;

DESCRIBE products;

-- Verify bilingual categories

SELECT
    category_id,
    category_name,
    category_name_te
FROM categories;

-- Verify bilingual subcategories

SELECT
    subcategory_id,
    category_id,
    subcategory_name,
    subcategory_name_te
FROM subcategories;

-- Check missing Telugu translations

SELECT *
FROM categories
WHERE category_name_te IS NULL
   OR TRIM(category_name_te) = '';

SELECT *
FROM subcategories
WHERE subcategory_name_te IS NULL
   OR TRIM(subcategory_name_te) = '';

-- Verify database character encoding

SELECT
    DEFAULT_CHARACTER_SET_NAME,
    DEFAULT_COLLATION_NAME
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'homekart';

-- ==========================================
-- END LANGUAGE VERIFICATION
-- ==========================================
