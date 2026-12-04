-- Read-only verification queries.
SELECT * FROM customers ORDER BY id;

SELECT * FROM products ORDER BY id;

SELECT * FROM orders ORDER BY id;

SELECT * FROM order_items ORDER BY id;

SELECT * FROM customers WHERE city = 'Kolkata';

SELECT * FROM products WHERE price <= 100 AND stock > 0 ORDER BY price;

SELECT * FROM orders WHERE status = 'pending';

LEFT JOIN order_items oi ON oi.order_id=o.id LEFT JOIN products p ON p.id=oi.product_id
GROUP BY o.id,c.name ORDER BY o.id;

SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM products;
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM order_items;
