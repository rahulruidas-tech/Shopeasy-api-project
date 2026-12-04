-- Run once after schema.sql, in a fresh database with empty tables.
BEGIN;
DO $$ BEGIN
IF EXISTS (SELECT 1 FROM customers) OR EXISTS (SELECT 1 FROM products) OR EXISTS (SELECT 1 FROM orders) OR EXISTS (SELECT 1 FROM order_items) THEN RAISE EXCEPTION 'Sample data requires empty tables'; END IF;
END $$;
INSERT INTO customers (id,name,email,city) VALUES (1,'Asha Roy','asha@mail.com','Kolkata'),(2,'Amit Das','amit@mail.com','Delhi'),(3,'Priya Sen','priya@mail.com','Mumbai'),(4,'Rohan Paul','rohan@mail.com','Kolkata'),(5,'Neha Sharma','neha@mail.com','Bangalore');
INSERT INTO products (id,name,price,stock) VALUES (1,'Pen',10,100),(2,'Notebook',60,50),(3,'Mouse',499,30),(4,'Keyboard',799,20),(5,'USB Cable',150,40),(6,'Stapler',45,25);
INSERT INTO orders (id,customer_id,order_date,status) VALUES (1,1,'2026-12-03','delivered'),(2,2,'2026-12-03','pending'),(3,3,'2026-12-03','cancelled');
INSERT INTO order_items (id,order_id,product_id,quantity) VALUES (1,1,1,10),(2,1,2,2),(3,2,3,1),(4,3,4,1);
SELECT setval(pg_get_serial_sequence('customers','id'), (SELECT MAX(id) FROM customers));
SELECT setval(pg_get_serial_sequence('products','id'), (SELECT MAX(id) FROM products));
SELECT setval(pg_get_serial_sequence('orders','id'), (SELECT MAX(id) FROM orders));
SELECT setval(pg_get_serial_sequence('order_items','id'), (SELECT MAX(id) FROM order_items));
COMMIT;
