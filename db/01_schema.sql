-- E-commerce schema. The COMMENTs are deliberate: from Day 2 they are
-- read from the database and given to the LLM as context.

DROP TABLE IF EXISTS order_items, orders, products, customers CASCADE;

CREATE TABLE customers (
    customer_id  SERIAL PRIMARY KEY,
    full_name    TEXT NOT NULL,
    email        TEXT NOT NULL UNIQUE,
    city         TEXT NOT NULL,
    signup_date  DATE NOT NULL
);

CREATE TABLE products (
    product_id   SERIAL PRIMARY KEY,
    name         TEXT NOT NULL,
    category     TEXT NOT NULL,
    price        NUMERIC(10,2) NOT NULL CHECK (price > 0),
    is_active    BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE orders (
    order_id      SERIAL PRIMARY KEY,
    customer_id   INT NOT NULL REFERENCES customers(customer_id),
    status        TEXT NOT NULL
                  CHECK (status IN ('placed','shipped','delivered','cancelled','returned')),
    ordered_at    TIMESTAMP NOT NULL,
    delivered_at  TIMESTAMP,
    shipping_city TEXT NOT NULL
);

CREATE TABLE order_items (
    order_item_id SERIAL PRIMARY KEY,
    order_id      INT NOT NULL REFERENCES orders(order_id),
    product_id    INT NOT NULL REFERENCES products(product_id),
    quantity      INT NOT NULL CHECK (quantity > 0),
    unit_price    NUMERIC(10,2) NOT NULL,
    discount      NUMERIC(10,2) NOT NULL DEFAULT 0
);

CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_date     ON orders(ordered_at);
CREATE INDEX idx_items_order     ON order_items(order_id);
CREATE INDEX idx_items_product   ON order_items(product_id);

COMMENT ON TABLE  customers            IS 'Registered shoppers';
COMMENT ON COLUMN customers.city       IS 'Home city of the customer; may differ from the shipping city of an order';
COMMENT ON TABLE  products             IS 'Product catalogue';
COMMENT ON COLUMN products.price       IS 'Current list price in INR; past sale prices are in order_items.unit_price';
COMMENT ON COLUMN products.is_active   IS 'False means discontinued';
COMMENT ON TABLE  orders               IS 'One row per order';
COMMENT ON COLUMN orders.status        IS 'One of: placed, shipped, delivered, cancelled, returned';
COMMENT ON COLUMN orders.ordered_at    IS 'When the order was placed';
COMMENT ON COLUMN orders.delivered_at  IS 'Set only for delivered and returned orders';
COMMENT ON COLUMN orders.shipping_city IS 'City the order was shipped to';
COMMENT ON TABLE  order_items          IS 'Line items belonging to an order';
COMMENT ON COLUMN order_items.unit_price IS 'Price per unit in INR at the time of purchase';
COMMENT ON COLUMN order_items.discount IS 'Total discount in INR on this line, not per unit';
