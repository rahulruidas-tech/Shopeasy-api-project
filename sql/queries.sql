-- Read-only verification queries.
SELECT * FROM customers ORDER BY id;
SELECT * FROM products ORDER BY id;
SELECT * FROM orders ORDER BY id;
SELECT * FROM order_items ORDER BY id;
SELECT * FROM customers WHERE city = 'Kolkata';
SELECT * FROM products WHERE price <= 100 AND stock > 0 ORDER BY price;
SELECT * FROM orders WHERE status = 'pending';
SELECT o.id, c.name AS customer_name, o.status, COALESCE(SUM(p.price * oi.quantity),0) AS total
FROM orders o JOIN customers c ON c.id=o.customer_id
LEFT JOIN order_items oi ON oi.order_id=o.id LEFT JOIN products p ON p.id=oi.product_id
GROUP BY o.id,c.name ORDER BY o.id;
SELECT oi.order_id,p.name AS product_name,p.price,oi.quantity,p.price*oi.quantity AS line_total
FROM order_items oi JOIN products p ON p.id=oi.product_id ORDER BY oi.order_id,oi.id;
SELECT COUNT(*) FROM customers;
SELECT COUNT(*) FROM products;
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM order_items;
