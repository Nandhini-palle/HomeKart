USE homekart;

CREATE TABLE IF NOT EXISTS demo_payments (
    demo_payment_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    reference VARCHAR(64) NOT NULL UNIQUE,
    payment_method ENUM('UPI Demo', 'Card Demo') NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    outcome ENUM('success', 'failure') NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

SHOW TABLES LIKE 'demo_payments';

SELECT * FROM demo_payments;