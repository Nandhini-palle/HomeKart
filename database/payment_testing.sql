
-- HOMEKART PAYMENT TESTING


USE homekart;

-- 1. Verify payment tables

SHOW TABLES LIKE 'payment%';

SHOW TABLES LIKE 'demo_payments';

-- 2. Verify demo payment table structure

DESCRIBE demo_payments;

-- 3. Display all demo payments

SELECT *
FROM demo_payments
ORDER BY demo_payment_id DESC;

-- 4. Customer payment history

SELECT
    d.demo_payment_id,
    u.full_name,
    d.reference,
    d.payment_method,
    d.amount,
    d.outcome,
    d.created_at
FROM demo_payments d
JOIN users u
    ON d.user_id = u.user_id
ORDER BY d.created_at DESC;

-- 5. Successful demo payments

SELECT *
FROM demo_payments
WHERE outcome = 'success';

-- 6. Failed demo payments

SELECT *
FROM demo_payments
WHERE outcome = 'failure';

-- 7. Payment method analytics

SELECT
    payment_method,
    outcome,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_amount
FROM demo_payments
GROUP BY payment_method, outcome;

-- 8. Overall payment summary

SELECT
    COUNT(*) AS total_transactions,
    COUNT(CASE WHEN outcome = 'success'
        THEN 1 END) AS successful_payments,
    COUNT(CASE WHEN outcome = 'failure'
        THEN 1 END) AS failed_payments,
    COALESCE(SUM(CASE WHEN outcome = 'success'
        THEN amount ELSE 0 END), 0) AS successful_demo_amount
FROM demo_payments;

-- END PAYMENT TESTING