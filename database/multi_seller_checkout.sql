-- ==========================================
-- HOMEKART MULTI-SELLER CHECKOUT
-- DATABASE STRUCTURE VERIFICATION
-- ==========================================

USE homekart;

SHOW TABLES;

DESCRIBE orders;

DESCRIBE order_items;

DESCRIBE businesses;

DESCRIBE products;

DESCRIBE cart;

DESCRIBE delivery_schedules;

DESCRIBE demo_payments;

-- Display products with their sellers

SELECT
    p.product_id,
    p.product_name,
    b.business_id,
    b.brand_name,
    p.price,
    p.stock_quantity
FROM products p
JOIN businesses b
    ON p.business_id = b.business_id
ORDER BY b.business_id;

-- Display cart items grouped by seller

SELECT
    c.user_id,
    b.business_id,
    b.brand_name,
    COUNT(*) AS product_count,
    SUM(c.quantity) AS total_quantity,
    SUM(c.quantity * p.price) AS subtotal
FROM cart c
JOIN products p
    ON c.product_id = p.product_id
JOIN businesses b
    ON p.business_id = b.business_id
GROUP BY
    c.user_id,
    b.business_id,
    b.brand_name;

-- ==========================================
-- END STRUCTURE VERIFICATION
-- ==========================================
-- ==========================================
-- HOMEKART MULTI-SELLER CHECKOUT UPGRADE
-- ==========================================

USE homekart;

-- 1. Combined checkout information

CREATE TABLE IF NOT EXISTS checkout_groups (

    checkout_id INT AUTO_INCREMENT PRIMARY KEY,

    user_id INT NOT NULL,

    checkout_reference VARCHAR(64) NOT NULL UNIQUE,

    total_amount DECIMAL(12,2) NOT NULL,

    payment_method ENUM(
        'Cash on Delivery',
        'UPI',
        'Card'
    ) NOT NULL,

    payment_status ENUM(
        'Pending',
        'Paid',
        'Failed'
    ) DEFAULT 'Pending',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(user_id)

);

-- 2. Connect individual seller orders
--    to the combined checkout

CREATE TABLE IF NOT EXISTS checkout_group_orders (

    checkout_id INT NOT NULL,

    order_id INT NOT NULL UNIQUE,

    business_id INT NOT NULL,

    PRIMARY KEY (checkout_id, order_id),

    FOREIGN KEY (checkout_id)
        REFERENCES checkout_groups(checkout_id),

    FOREIGN KEY (order_id)
        REFERENCES orders(order_id),

    FOREIGN KEY (business_id)
        REFERENCES businesses(business_id)

);

-- 3. Verify newly created tables

SHOW TABLES LIKE 'checkout%';

DESCRIBE checkout_groups;

DESCRIBE checkout_group_orders;

-- 4. Display checkout records

SELECT * FROM checkout_groups;

SELECT * FROM checkout_group_orders;

-- ==========================================
-- END MULTI-SELLER DATABASE UPGRADE
-- ==========================================