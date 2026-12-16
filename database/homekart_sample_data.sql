-- Fictional demo data only; run after tables1.sql.

USE homekart;

SET NAMES utf8mb4;

START TRANSACTION;

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Lakshmi','homekart.demo1@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo1@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Amma''s Kitchen','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Amma''s Kitchen');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Amma''s Kitchen');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'LB Nagar','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Mango Pickle','Fictional demo listing',250,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Food' AND s.subcategory_name='Vegetarian Pickles' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Mango Pickle');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Mango Pickle' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Chicken Pickle','Fictional demo listing',450,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Food' AND s.subcategory_name='Non Vegetarian Pickles' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Chicken Pickle');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Murukulu','Fictional demo listing',150,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Food' AND s.subcategory_name='Snacks' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Murukulu');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Priya','homekart.demo2@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo2@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Sweet Moments','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Sweet Moments');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Sweet Moments');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Dilsukhnagar','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Chocolate Gift Box','Fictional demo listing',350,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Food' AND s.subcategory_name='Chocolates' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Chocolate Gift Box');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Chocolate Gift Box' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Besan Laddu','Fictional demo listing',200,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Food' AND s.subcategory_name='Laddus' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Besan Laddu');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Kaju Katli','Fictional demo listing',400,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Food' AND s.subcategory_name='Sweets' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Kaju Katli');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Anjali','homekart.demo3@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo3@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Creative Hands','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Creative Hands');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Creative Hands');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Kothapet','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Handmade Clay Pot','Fictional demo listing',499,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Clay Arts' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Handmade Clay Pot');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Handmade Clay Pot' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Canvas Painting','Fictional demo listing',650,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Paintings' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Canvas Painting');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Paper Rose Set','Fictional demo listing',180,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Paper Flowers' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Paper Rose Set');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Beaded Bracelet','Fictional demo listing',220,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Bead Jewellery' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Beaded Bracelet');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Festive Hamper','Fictional demo listing',850,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Gift Hampers' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Festive Hamper');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Wedding Gift Set','Fictional demo listing',1500,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Marriage Combos' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Wedding Gift Set');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Personalized Frame','Fictional demo listing',550,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Art and Craft' AND s.subcategory_name='Customized Gifts' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Personalized Frame');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Divya','homekart.demo4@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo4@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Glow Beauty Studio','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Glow Beauty Studio');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Glow Beauty Studio');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Nagole','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Party Makeup','Fictional demo listing',1200,5,'1 session' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Beauty' AND s.subcategory_name='Makeup' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Party Makeup');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Party Makeup' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Hair Styling','Fictional demo listing',600,5,'1 session' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Beauty' AND s.subcategory_name='Hairstyle' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Hair Styling');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Saree Draping Session','Fictional demo listing',500,5,'1 session' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Beauty' AND s.subcategory_name='Saree Draping' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Saree Draping Session');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Mehendi Session','Fictional demo listing',700,5,'1 session' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Beauty' AND s.subcategory_name='Mehendi' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Mehendi Session');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Beauty Package','Fictional demo listing',2000,5,'1 session' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Beauty' AND s.subcategory_name='Beauty Combos' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Beauty Package');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Bridal Makeup Package','Fictional demo listing',3500,5,'1 session' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Beauty' AND s.subcategory_name='Bridal Makeup' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Bridal Makeup Package');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Kavitha','homekart.demo5@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo5@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Blossom Flowers','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Blossom Flowers');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Blossom Flowers');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Uppal','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Rose Bouquet','Fictional demo listing',450,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Real Flowers' AND s.subcategory_name='Bouquets' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Rose Bouquet');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Rose Bouquet' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Jasmine Garland','Fictional demo listing',250,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Real Flowers' AND s.subcategory_name='Garlands' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Jasmine Garland');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Jasmine Veni','Fictional demo listing',150,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Real Flowers' AND s.subcategory_name='Hair Veni' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Jasmine Veni');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Traditional Poola Jada','Fictional demo listing',800,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Real Flowers' AND s.subcategory_name='Poola Jada' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Traditional Poola Jada');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Flower Decor Package','Fictional demo listing',2500,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Real Flowers' AND s.subcategory_name='Flower Decorations' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Flower Decor Package');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Sneha','homekart.demo6@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo6@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Elegant Jewellery','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Elegant Jewellery');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Elegant Jewellery');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Habsiguda','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Handmade Earrings','Fictional demo listing',299,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Jewellery' AND s.subcategory_name='Earrings' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Handmade Earrings');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Handmade Earrings' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Silk Thread Bangles','Fictional demo listing',350,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Jewellery' AND s.subcategory_name='Bangles' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Silk Thread Bangles');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Beaded Necklace','Fictional demo listing',650,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Jewellery' AND s.subcategory_name='Necklaces' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Beaded Necklace');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Sirisha','homekart.demo7@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo7@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Traditional Threads','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Traditional Threads');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Traditional Threads');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Kukatpally','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Traditional Cotton Saree','Fictional demo listing',1200,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Clothing' AND s.subcategory_name='Sarees' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Traditional Cotton Saree');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Traditional Cotton Saree' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Cotton Kurti','Fictional demo listing',750,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Clothing' AND s.subcategory_name='Kurtis' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Cotton Kurti');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Painted Dupatta','Fictional demo listing',900,20,'1 item' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Clothing' AND s.subcategory_name='Hand Painted Clothing' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Painted Dupatta');

INSERT INTO users (full_name,email,password_hash,role) VALUES ('Padma','homekart.demo8@example.com','DEMO_LOGIN_DISABLED','seller') ON DUPLICATE KEY UPDATE user_id=user_id;

SET @uid=(SELECT user_id FROM users WHERE email='homekart.demo8@example.com' AND role='seller');

INSERT INTO businesses (user_id,brand_name,description) SELECT @uid,'Natural Home Foods','Fictional demo business' WHERE @uid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM businesses WHERE user_id=@uid AND brand_name='Natural Home Foods');

SET @bid=(SELECT MIN(business_id) FROM businesses WHERE user_id=@uid AND brand_name='Natural Home Foods');

INSERT INTO business_locations (business_id,area,city,state,delivery_radius_km) SELECT @bid,'Miyapur','Hyderabad','Telangana',10 WHERE @bid IS NOT NULL AND NOT EXISTS (SELECT 1 FROM business_locations WHERE business_id=@bid);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Turmeric Powder','Fictional demo listing',120,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Groceries' AND s.subcategory_name='Spices' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Turmeric Powder');

INSERT INTO discounts (product_id,discount_percentage,start_date,end_date,is_active) SELECT p.product_id,10,NOW(),DATE_ADD(NOW(),INTERVAL 30 DAY),TRUE FROM products p WHERE p.business_id=@bid AND p.product_name='Turmeric Powder' AND NOT EXISTS (SELECT 1 FROM discounts d WHERE d.product_id=p.product_id AND d.discount_percentage=10);

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Garam Masala','Fictional demo listing',180,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Groceries' AND s.subcategory_name='Homemade Masalas' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Garam Masala');

INSERT INTO products (business_id,subcategory_id,product_name,description,price,stock_quantity,unit) SELECT @bid,s.subcategory_id,'Organic Millet Mix','Fictional demo listing',220,20,'1 pack' FROM subcategories s JOIN categories c ON c.category_id=s.category_id WHERE @bid IS NOT NULL AND c.category_name='Groceries' AND s.subcategory_name='Organic Products' AND NOT EXISTS (SELECT 1 FROM products WHERE business_id=@bid AND product_name='Organic Millet Mix');

COMMIT;

SELECT COUNT(*) AS demo_sellers FROM users WHERE email LIKE 'homekart.demo%@example.com';

SELECT b.brand_name,p.product_name,p.price,p.stock_quantity FROM products p JOIN businesses b ON b.business_id=p.business_id JOIN users u ON u.user_id=b.user_id WHERE u.email LIKE 'homekart.demo%@example.com' ORDER BY b.brand_name,p.product_name;
