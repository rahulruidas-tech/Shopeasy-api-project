-- Insert customers
INSERT INTO customers (name, email, city)
VALUES
    ('Asha Roy', 'asha@mail.com', 'Kolkata'),
    ('Amit Das', 'amit@mail.com', 'Delhi'),
    ('Priya Sen', 'priya@mail.com', 'Mumbai'),
    ('Rohan Paul', 'rohan@mail.com', 'Kolkata'),
    ('Neha Sharma', 'neha@mail.com', 'Bangalore');

-- Insert products
INSERT INTO products (name, price, stock)
VALUES
    ('Pen', 10.00, 100),
    ('Notebook', 60.00, 50),
    ('Mouse', 499.00, 30),
    ('Keyboard', 799.00, 20),
    ('USB Cable', 150.00, 40),
    ('Stapler', 45.00, 25);

-- Insert orders
INSERT INTO orders (customer_id, order_date, status)
VALUES
    (1, CURRENT_DATE, 'delivered'),
    (2, CURRENT_DATE, 'pending'),
    (3, CURRENT_DATE, 'cancelled');

-- Insert order items and adjust stock
BEGIN;

INSERT INTO order_items (order_id, product_id, quantity)
VALUES
    (1, 1, 10),
    (1, 2, 2),
    (2, 3, 1),
    (3, 4, 1);

UPDATE products SET stock = stock - 10 WHERE id = 1;
UPDATE products SET stock = stock - 2 WHERE id = 2;
UPDATE products SET stock = stock - 1 WHERE id = 3;

COMMIT;
