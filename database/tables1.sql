
CREATE DATABASE IF NOT EXISTS homekart
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE homekart;

SET NAMES utf8mb4;

CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS subcategories (
    subcategory_id INT AUTO_INCREMENT PRIMARY KEY,
    category_id INT NOT NULL,
    subcategory_name VARCHAR(100) NOT NULL,
    FOREIGN KEY (category_id)
        REFERENCES categories(category_id),
    UNIQUE (category_id, subcategory_name)
);

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    role ENUM('customer','seller','admin')
        DEFAULT 'customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS businesses (
    business_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    brand_name VARCHAR(150) NOT NULL,
    description TEXT,
    phone VARCHAR(15),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);

CREATE TABLE IF NOT EXISTS business_locations (
    location_id INT AUTO_INCREMENT PRIMARY KEY,
    business_id INT NOT NULL,
    address VARCHAR(255),
    area VARCHAR(100),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100),
    pincode VARCHAR(10),
    country VARCHAR(100) DEFAULT 'India',
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    delivery_radius_km DECIMAL(6,2) DEFAULT 5.00,
    delivery_available BOOLEAN DEFAULT TRUE,
    pickup_available BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (business_id)
        REFERENCES businesses(business_id)
);

CREATE TABLE IF NOT EXISTS customer_addresses (
    address_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    address_type VARCHAR(30) DEFAULT 'Home',
    address VARCHAR(255),
    area VARCHAR(100),
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100),
    pincode VARCHAR(10),
    country VARCHAR(100) DEFAULT 'India',
    latitude DECIMAL(10,8),
    longitude DECIMAL(11,8),
    FOREIGN KEY (user_id)
        REFERENCES users(user_id)
);

SHOW TABLES;


USE homekart;

-- 7. Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    business_id INT NOT NULL,
    subcategory_id INT NOT NULL,
    product_name VARCHAR(150) NOT NULL,
    description TEXT,
    price DECIMAL(10,2) NOT NULL,
    stock_quantity INT DEFAULT 0,
    unit VARCHAR(50),
    image_url VARCHAR(500),
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (business_id)
        REFERENCES businesses(business_id),

    FOREIGN KEY (subcategory_id)
        REFERENCES subcategories(subcategory_id),

    CHECK (price >= 0),
    CHECK (stock_quantity >= 0)
);

-- 8. Discounts Table
CREATE TABLE IF NOT EXISTS discounts (
    discount_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    discount_percentage DECIMAL(5,2) NOT NULL,
    start_date DATETIME NOT NULL,
    end_date DATETIME NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    CHECK (discount_percentage BETWEEN 0 AND 100),
    CHECK (end_date >= start_date)
);

SHOW TABLES;


USE homekart;

-- 9. Shopping Cart Table
CREATE TABLE IF NOT EXISTS cart (
    cart_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    UNIQUE (user_id, product_id),
    CHECK (quantity > 0)
);

-- 10. Orders Table
CREATE TABLE IF NOT EXISTS orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    address_id INT NOT NULL,
    total_amount DECIMAL(12,2) NOT NULL,

    order_status ENUM(
        'Pending',
        'Confirmed',
        'Preparing',
        'Shipped',
        'Delivered',
        'Cancelled'
    ) DEFAULT 'Pending',

    payment_method ENUM(
        'Cash on Delivery',
        'UPI',
        'Card'
    ) DEFAULT 'Cash on Delivery',

    payment_status ENUM(
        'Pending',
        'Paid',
        'Failed',
        'Refunded'
    ) DEFAULT 'Pending',

    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (address_id)
        REFERENCES customer_addresses(address_id),

    CHECK (total_amount >= 0)
);

-- 11. Order Items Table
CREATE TABLE IF NOT EXISTS order_items (
    order_item_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    discount_amount DECIMAL(10,2) DEFAULT 0,

    subtotal DECIMAL(12,2)
        GENERATED ALWAYS AS
        ((quantity * unit_price) - discount_amount) STORED,

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    CHECK (quantity > 0),
    CHECK (unit_price >= 0),
    CHECK (discount_amount >= 0),
    CHECK (discount_amount <= quantity * unit_price)
);

SHOW TABLES;


USE homekart;

-- 12. Product Reviews and Ratings Table
CREATE TABLE IF NOT EXISTS reviews (
    review_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    rating INT NOT NULL,
    review_text TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    UNIQUE (user_id, product_id),
    CHECK (rating BETWEEN 1 AND 5)
);

-- 13. Favourite Products Table
CREATE TABLE IF NOT EXISTS favourites (
    favourite_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    UNIQUE (user_id, product_id)
);

-- 14. Favourite Businesses Table
CREATE TABLE IF NOT EXISTS favourite_businesses (
    favourite_business_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    business_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (business_id)
        REFERENCES businesses(business_id),

    UNIQUE (user_id, business_id)
);

SHOW TABLES;

USE homekart;

USE homekart;

DESCRIBE categories;

DESCRIBE subcategories;

SHOW COLUMNS FROM categories
LIKE 'category_name_te';

SHOW COLUMNS FROM subcategories
LIKE 'subcategory_name_te';

USE homekart;

SET NAMES utf8mb4;

SET @sql = IF(
    EXISTS (
        SELECT 1
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'categories'
        AND COLUMN_NAME = 'category_name_te'
    ),
    'SELECT "Category Telugu column already exists"',
    'ALTER TABLE categories ADD COLUMN category_name_te VARCHAR(150) CHARACTER SET utf8mb4'
);

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @sql = IF(
    EXISTS (
        SELECT 1
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'subcategories'
        AND COLUMN_NAME = 'subcategory_name_te'
    ),
    'SELECT "Subcategory Telugu column already exists"',
    'ALTER TABLE subcategories ADD COLUMN subcategory_name_te VARCHAR(150) CHARACTER SET utf8mb4'
);

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;


USE homekart;

-- Check total tables
SELECT COUNT(*) AS total_tables
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'homekart'
AND TABLE_TYPE = 'BASE TABLE';

-- Check all table names
SHOW TABLES;

-- Check category columns
DESCRIBE categories;

-- Check subcategory columns
DESCRIBE subcategories;

-- Check product columns
DESCRIBE products;

-- Check total categories
SELECT COUNT(*) AS total_categories
FROM categories;

-- Check total subcategories
SELECT COUNT(*) AS total_subcategories
FROM subcategories;

-- Check category-wise data
SELECT
    c.category_name,
    COUNT(s.subcategory_id) AS total_subcategories
FROM categories c
LEFT JOIN subcategories s
ON c.category_id = s.category_id
GROUP BY c.category_id, c.category_name;


INSERT INTO categories
(category_name, category_name_te)
VALUES
('Food', 'ఇంటి ఆహారం'),
('Art and Craft', 'కళలు మరియు చేతిపనులు'),
('Beauty', 'అందం మరియు అలంకరణ'),
('Real Flowers', 'తాజా పూలు'),
('Jewellery', 'ఆభరణాలు'),
('Clothing', 'దుస్తులు'),
('Groceries', 'కిరాణా సరుకులు')
ON DUPLICATE KEY UPDATE
category_name_te = VALUES(category_name_te);

SELECT * FROM categories;

INSERT INTO subcategories
(category_id, subcategory_name, subcategory_name_te)
SELECT category_id, 'Vegetarian Pickles', 'శాకాహార పచ్చళ్ళు'
FROM categories WHERE category_name = 'Food'
UNION ALL
SELECT category_id, 'Non Vegetarian Pickles', 'మాంసాహార పచ్చళ్ళు'
FROM categories WHERE category_name = 'Food'
UNION ALL
SELECT category_id, 'Snacks', 'చిరుతిళ్ళు'
FROM categories WHERE category_name = 'Food'
UNION ALL
SELECT category_id, 'Laddus', 'లడ్డూలు'
FROM categories WHERE category_name = 'Food'
UNION ALL
SELECT category_id, 'Chocolates', 'చాక్లెట్లు'
FROM categories WHERE category_name = 'Food'
UNION ALL
SELECT category_id, 'Sweets', 'మిఠాయిలు'
FROM categories WHERE category_name = 'Food'
ON DUPLICATE KEY UPDATE
subcategory_name_te = VALUES(subcategory_name_te);

INSERT INTO subcategories
(category_id, subcategory_name, subcategory_name_te)
SELECT category_id, 'Clay Arts', 'మట్టి కళాకృతులు'
FROM categories WHERE category_name = 'Art and Craft'
UNION ALL
SELECT category_id, 'Paintings', 'చిత్రలేఖనం'
FROM categories WHERE category_name = 'Art and Craft'
UNION ALL
SELECT category_id, 'Paper Flowers', 'కాగితపు పూలు'
FROM categories WHERE category_name = 'Art and Craft'
UNION ALL
SELECT category_id, 'Bead Jewellery', 'పూసల ఆభరణాలు'
FROM categories WHERE category_name = 'Art and Craft'
UNION ALL
SELECT category_id, 'Gift Hampers', 'బహుమతి హాంపర్లు'
FROM categories WHERE category_name = 'Art and Craft'
UNION ALL
SELECT category_id, 'Marriage Combos', 'వివాహ కాంబోలు'
FROM categories WHERE category_name = 'Art and Craft'
UNION ALL
SELECT category_id, 'Customized Gifts', 'ప్రత్యేక బహుమతులు'
FROM categories WHERE category_name = 'Art and Craft'
ON DUPLICATE KEY UPDATE
subcategory_name_te = VALUES(subcategory_name_te);

INSERT INTO subcategories
(category_id, subcategory_name, subcategory_name_te)
SELECT category_id, 'Makeup', 'మేకప్'
FROM categories WHERE category_name = 'Beauty'
UNION ALL
SELECT category_id, 'Hairstyle', 'కేశాలంకరణ'
FROM categories WHERE category_name = 'Beauty'
UNION ALL
SELECT category_id, 'Saree Draping', 'చీర కట్టడం'
FROM categories WHERE category_name = 'Beauty'
UNION ALL
SELECT category_id, 'Mehendi', 'మెహందీ'
FROM categories WHERE category_name = 'Beauty'
UNION ALL
SELECT category_id, 'Beauty Combos', 'అందం కాంబోలు'
FROM categories WHERE category_name = 'Beauty'
UNION ALL
SELECT category_id, 'Bridal Makeup', 'పెళ్లికూతురు అలంకరణ'
FROM categories WHERE category_name = 'Beauty'
ON DUPLICATE KEY UPDATE
subcategory_name_te = VALUES(subcategory_name_te);

INSERT INTO subcategories
(category_id, subcategory_name, subcategory_name_te)
SELECT category_id, 'Bouquets', 'పూల బొకేలు'
FROM categories WHERE category_name = 'Real Flowers'
UNION ALL
SELECT category_id, 'Garlands', 'పూల దండలు'
FROM categories WHERE category_name = 'Real Flowers'
UNION ALL
SELECT category_id, 'Hair Veni', 'పూల వేణి'
FROM categories WHERE category_name = 'Real Flowers'
UNION ALL
SELECT category_id, 'Poola Jada', 'పూల జడ'
FROM categories WHERE category_name = 'Real Flowers'
UNION ALL
SELECT category_id, 'Flower Decorations', 'పూల అలంకరణ'
FROM categories WHERE category_name = 'Real Flowers'
ON DUPLICATE KEY UPDATE
subcategory_name_te = VALUES(subcategory_name_te);

INSERT INTO subcategories
(category_id, subcategory_name, subcategory_name_te)
SELECT category_id, 'Earrings', 'చెవిపోగులు'
FROM categories WHERE category_name = 'Jewellery'
UNION ALL
SELECT category_id, 'Bangles', 'గాజులు'
FROM categories WHERE category_name = 'Jewellery'
UNION ALL
SELECT category_id, 'Necklaces', 'హారాలు'
FROM categories WHERE category_name = 'Jewellery'
UNION ALL
SELECT category_id, 'Sarees', 'చీరలు'
FROM categories WHERE category_name = 'Clothing'
UNION ALL
SELECT category_id, 'Kurtis', 'కుర్తీలు'
FROM categories WHERE category_name = 'Clothing'
UNION ALL
SELECT category_id, 'Hand Painted Clothing', 'చేతితో చిత్రించిన దుస్తులు'
FROM categories WHERE category_name = 'Clothing'
UNION ALL
SELECT category_id, 'Spices', 'మసాలా దినుసులు'
FROM categories WHERE category_name = 'Groceries'
UNION ALL
SELECT category_id, 'Homemade Masalas', 'ఇంట్లో తయారు చేసిన మసాలాలు'
FROM categories WHERE category_name = 'Groceries'
UNION ALL
SELECT category_id, 'Organic Products', 'సేంద్రియ ఉత్పత్తులు'
FROM categories WHERE category_name = 'Groceries'
ON DUPLICATE KEY UPDATE
subcategory_name_te = VALUES(subcategory_name_te);

SELECT * FROM categories;

SELECT * FROM subcategories;

SELECT
    c.category_name,
    c.category_name_te,
    s.subcategory_name,
    s.subcategory_name_te
FROM categories c
JOIN subcategories s
ON c.category_id = s.category_id;

SELECT COUNT(*) AS total_categories
FROM categories;

SELECT COUNT(*) AS total_subcategories
FROM subcategories;

USE homekart;

-- 15. Product Varieties Table
CREATE TABLE IF NOT EXISTS product_varieties (
    variety_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    variety_name VARCHAR(150) NOT NULL,
    variety_name_te VARCHAR(150),
    description TEXT,
    additional_price DECIMAL(10,2) DEFAULT 0,
    is_available BOOLEAN DEFAULT TRUE,

    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

-- 16. Product Customization Table
CREATE TABLE IF NOT EXISTS product_customizations (
    customization_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    customization_type VARCHAR(100) NOT NULL,
    option_name VARCHAR(150) NOT NULL,
    option_name_te VARCHAR(150),
    additional_price DECIMAL(10,2) DEFAULT 0,
    is_available BOOLEAN DEFAULT TRUE,

    FOREIGN KEY (product_id)
        REFERENCES products(product_id)
);

-- Add preparation days safely
SET @sql = IF(
    EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'products'
        AND COLUMN_NAME = 'preparation_days'
    ),
    'SELECT 1',
    'ALTER TABLE products ADD COLUMN preparation_days INT NOT NULL DEFAULT 0'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Add same-day delivery safely
SET @sql = IF(
    EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'products'
        AND COLUMN_NAME = 'same_day_available'
    ),
    'SELECT 1',
    'ALTER TABLE products ADD COLUMN same_day_available BOOLEAN DEFAULT FALSE'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Add scheduled delivery safely
SET @sql = IF(
    EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'products'
        AND COLUMN_NAME = 'scheduled_delivery'
    ),
    'SELECT 1',
    'ALTER TABLE products ADD COLUMN scheduled_delivery BOOLEAN DEFAULT TRUE'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Add customization availability safely
SET @sql = IF(
    EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'products'
        AND COLUMN_NAME = 'customization_available'
    ),
    'SELECT 1',
    'ALTER TABLE products ADD COLUMN customization_available BOOLEAN DEFAULT FALSE'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Add made-to-order support safely
SET @sql = IF(
    EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = 'homekart'
        AND TABLE_NAME = 'products'
        AND COLUMN_NAME = 'made_to_order'
    ),
    'SELECT 1',
    'ALTER TABLE products ADD COLUMN made_to_order BOOLEAN DEFAULT FALSE'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 17. Customer Customization Requests
CREATE TABLE IF NOT EXISTS customization_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    product_id INT NOT NULL,
    customer_requirements TEXT NOT NULL,
    reference_image VARCHAR(500),
    preferred_language ENUM('English', 'Telugu')
        DEFAULT 'English',
    required_date DATE,
    quantity INT NOT NULL DEFAULT 1,
    estimated_price DECIMAL(12,2),
    request_status ENUM(
        'Pending',
        'Accepted',
        'Rejected',
        'Preparing',
        'Completed',
        'Cancelled'
    ) DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    CHECK (quantity > 0)
);

-- 18. Delivery Scheduling Table
CREATE TABLE IF NOT EXISTS delivery_schedules (
    delivery_id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL UNIQUE,
    delivery_type ENUM(
        'Same Day',
        'Scheduled',
        'Standard',
        'Self Pickup'
    ) DEFAULT 'Standard',
    delivery_date DATE,
    delivery_time TIME,
    delivery_charge DECIMAL(10,2) DEFAULT 0,
    delivery_instructions TEXT,
    delivery_status ENUM(
        'Pending',
        'Preparing',
        'Ready',
        'Out for Delivery',
        'Delivered',
        'Cancelled'
    ) DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    CHECK (delivery_charge >= 0)
);

-- 19. Product Combos Table
CREATE TABLE IF NOT EXISTS product_combos (
    combo_id INT AUTO_INCREMENT PRIMARY KEY,
    business_id INT NOT NULL,
    combo_name VARCHAR(150) NOT NULL,
    combo_name_te VARCHAR(150),
    description TEXT,
    combo_price DECIMAL(12,2) NOT NULL,
    preparation_days INT DEFAULT 0,
    customization_available BOOLEAN DEFAULT TRUE,
    image_url VARCHAR(500),
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (business_id)
        REFERENCES businesses(business_id),

    CHECK (combo_price >= 0)
);

-- 20. Combo Items Table
CREATE TABLE IF NOT EXISTS combo_items (
    combo_item_id INT AUTO_INCREMENT PRIMARY KEY,
    combo_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT DEFAULT 1,
    is_optional BOOLEAN DEFAULT FALSE,

    FOREIGN KEY (combo_id)
        REFERENCES product_combos(combo_id),

    FOREIGN KEY (product_id)
        REFERENCES products(product_id),

    UNIQUE (combo_id, product_id),
    CHECK (quantity > 0)
);

USE homekart;

SHOW TABLES;

DESCRIBE products;

SELECT COUNT(*) AS total_tables
FROM information_schema.tables
WHERE table_schema = 'homekart';

USE homekart;

-- Final database verification

SELECT
    (SELECT COUNT(*)
     FROM information_schema.TABLES
     WHERE TABLE_SCHEMA = 'homekart'
     AND TABLE_TYPE = 'BASE TABLE')
     AS total_tables,

    (SELECT COUNT(*) FROM categories)
     AS total_categories,

    (SELECT COUNT(*) FROM subcategories)
     AS total_subcategories;

-- Verify product columns
DESCRIBE products;

-- Verify category distribution
SELECT
    c.category_name,
    c.category_name_te,
    COUNT(s.subcategory_id) AS total_subcategories
FROM categories c
LEFT JOIN subcategories s
ON c.category_id = s.category_id
GROUP BY
    c.category_id,
    c.category_name,
    c.category_name_te;

SHOW TABLES;


USE homekart;

-- 21. Payment Transactions Table

CREATE TABLE IF NOT EXISTS payments (
    payment_id INT AUTO_INCREMENT PRIMARY KEY,

    order_id INT NOT NULL,

    payment_gateway VARCHAR(50)
        NOT NULL DEFAULT 'Razorpay',

    gateway_order_id VARCHAR(150) UNIQUE,

    gateway_payment_id VARCHAR(150) UNIQUE,

    payment_method ENUM(
        'UPI',
        'Card',
        'Net Banking',
        'Cash on Delivery',
        'Wallet'
    ),

    amount DECIMAL(12,2) NOT NULL,

    currency CHAR(3) NOT NULL DEFAULT 'INR',

    payment_status ENUM(
        'Created',
        'Pending',
        'Authorized',
        'Paid',
        'Failed',
        'Partially Refunded',
        'Refunded'
    ) NOT NULL DEFAULT 'Created',

    failure_reason TEXT,

    verified_at DATETIME,

    paid_at DATETIME,

    created_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    CHECK (amount > 0)
);


-- 22. Payment Refunds Table

CREATE TABLE IF NOT EXISTS payment_refunds (
    refund_id INT AUTO_INCREMENT PRIMARY KEY,

    payment_id INT NOT NULL,

    gateway_refund_id VARCHAR(150) UNIQUE,

    refund_amount DECIMAL(12,2) NOT NULL,

    refund_reason TEXT,

    refund_status ENUM(
        'Requested',
        'Processing',
        'Completed',
        'Failed'
    ) NOT NULL DEFAULT 'Requested',

    requested_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    completed_at DATETIME,

    FOREIGN KEY (payment_id)
        REFERENCES payments(payment_id),

    CHECK (refund_amount > 0)
);


-- 23. Payment Webhook Events Table

CREATE TABLE IF NOT EXISTS payment_webhooks (
    webhook_id INT AUTO_INCREMENT PRIMARY KEY,

    gateway_event_id VARCHAR(150)
        NOT NULL UNIQUE,

    event_type VARCHAR(100) NOT NULL,

    gateway_payment_id VARCHAR(150),

    processing_status ENUM(
        'Pending',
        'Processed',
        'Failed'
    ) NOT NULL DEFAULT 'Pending',

    received_at TIMESTAMP
        DEFAULT CURRENT_TIMESTAMP,

    processed_at DATETIME
);


-- Update supported payment methods

ALTER TABLE orders
MODIFY COLUMN payment_method ENUM(
    'Cash on Delivery',
    'UPI',
    'Card',
    'Net Banking',
    'Wallet'
) DEFAULT 'Cash on Delivery';


-- Verify payment tables

DESCRIBE payments;

DESCRIBE payment_refunds;

DESCRIBE payment_webhooks;

SHOW TABLES;


-- Final database verification

SELECT
    (SELECT COUNT(*)
     FROM information_schema.TABLES
     WHERE TABLE_SCHEMA = 'homekart'
     AND TABLE_TYPE = 'BASE TABLE')
     AS total_tables,

    (SELECT COUNT(*) FROM categories)
     AS total_categories,

    (SELECT COUNT(*) FROM subcategories)
     AS total_subcategories;