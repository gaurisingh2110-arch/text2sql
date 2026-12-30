-- Deterministic sample data: everyone who runs this gets the same rows.

TRUNCATE order_items, orders, products, customers RESTART IDENTITY CASCADE;

INSERT INTO customers (full_name, email, city, signup_date)
SELECT f.n || ' ' || l.n,
       lower(f.n || '.' || l.n) || '@example.com',
       (ARRAY['Delhi','Gurugram','Mumbai','Bengaluru','Pune','Jaipur'])[1 + ((f.i * 7 + l.i) % 6)::int],
       DATE '2025-01-01' + ((f.i * 37 + l.i * 11) % 500)::int
FROM unnest(ARRAY['Aarav','Diya','Kabir','Isha','Rohan','Meera','Arjun','Sana','Vivaan','Anaya'])
         WITH ORDINALITY AS f(n, i)
CROSS JOIN unnest(ARRAY['Sharma','Verma','Iyer','Khan','Mehta','Nair'])
         WITH ORDINALITY AS l(n, i)
ORDER BY f.i, l.i;

INSERT INTO products (name, category, price, is_active) VALUES
 ('Wireless Mouse','Electronics',799,TRUE),
 ('Mechanical Keyboard','Electronics',3499,TRUE),
 ('USB-C Hub','Electronics',1899,TRUE),
 ('Bluetooth Speaker','Electronics',2499,TRUE),
 ('Wired Earphones','Electronics',499,FALSE),
 ('Notebook Pack','Stationery',249,TRUE),
 ('Gel Pens','Stationery',149,TRUE),
 ('Desk Organiser','Stationery',599,TRUE),
 ('Water Bottle','Home',449,TRUE),
 ('Desk Lamp','Home',1299,TRUE),
 ('Coffee Mug','Home',299,TRUE),
 ('Backpack','Fashion',1999,TRUE),
 ('Hoodie','Fashion',1599,TRUE),
 ('Cap','Fashion',399,TRUE),
 ('Yoga Mat','Fitness',899,TRUE),
 ('Resistance Bands','Fitness',649,TRUE);

-- 500 orders spread across 2026. Customers 56-60 never order.
INSERT INTO orders (customer_id, status, ordered_at, delivered_at, shipping_city)
SELECT s.customer_id,
       s.status,
       s.ordered_at,
       CASE WHEN s.status IN ('delivered','returned')
            THEN s.ordered_at + make_interval(days => 2 + s.g % 6) END,
       CASE WHEN s.g % 9 = 0 THEN 'Chandigarh' ELSE c.city END
FROM (
    SELECT g,
           1 + floor(55 * power(((g * 618) % 1000) / 1000.0, 1.5))::int AS customer_id,
           CASE WHEN g % 17 = 0 THEN 'cancelled'
                WHEN g % 23 = 0 THEN 'returned'
                WHEN g > 485    THEN 'placed'
                WHEN g > 465    THEN 'shipped'
                ELSE 'delivered' END AS status,
           TIMESTAMP '2026-01-01 09:00'
             + make_interval(days => (g - 1) * 360 / 500, mins => (g * 97) % 720) AS ordered_at
    FROM generate_series(1, 500) AS g
) s
JOIN customers c USING (customer_id)
ORDER BY s.g;

-- 1 to 3 line items per order
INSERT INTO order_items (order_id, product_id, quantity, unit_price, discount)
SELECT o.order_id,
       p.product_id,
       1 + (o.order_id + n) % 3,
       p.price,
       CASE WHEN (o.order_id + n) % 5 = 0 THEN round(p.price * 0.10, 2) ELSE 0 END
FROM orders o
CROSS JOIN LATERAL generate_series(1, 1 + o.order_id % 3) AS n
JOIN products p ON p.product_id = 1 + (o.order_id * 5 + n * 3) % 16
ORDER BY o.order_id, n;
