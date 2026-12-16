USE homekart;

DESCRIBE users;

DESCRIBE businesses;

DESCRIBE products;

DESCRIBE orders;

SELECT role, COUNT(*) AS total_users
FROM users
GROUP BY role;

SELECT order_id,
       total_amount,
       order_status,
       payment_method,
       payment_status
FROM orders;