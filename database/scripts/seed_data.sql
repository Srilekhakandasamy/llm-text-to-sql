-- Text-to-SQL sample data seeding
-- Runs automatically on first container start via docker-entrypoint-initdb.d

BEGIN;

-- Customer / Orders schema metadata (now with Customers, Products, Orders, Payments, Employees)
INSERT INTO databases (id, name, description, schema_info, is_active)
VALUES (
  'customers_db',
  'Business DB',
  'Sample enterprise dataset containing customers, products, orders, payments, and employees.',
  '{
    "tables": [
      {"name": "employees", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "role", "type": "TEXT"},
        {"name": "email", "type": "TEXT"},
        {"name": "manager_id", "type": "INTEGER"}
      ]},
      {"name": "customers", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "city", "type": "TEXT"}
      ]},
      {"name": "orders", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "customer_id", "type": "INTEGER"},
        {"name": "employee_id", "type": "INTEGER"},
        {"name": "order_date", "type": "DATE"},
        {"name": "amount", "type": "NUMERIC"}
      ]},
      {"name": "payments", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "order_id", "type": "INTEGER"},
        {"name": "payment_date", "type": "DATE"},
        {"name": "amount", "type": "NUMERIC"},
        {"name": "payment_method", "type": "TEXT"}
      ]},
      {"name": "products", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "price", "type": "NUMERIC"}
      ]}
    ],
    "foreign_keys": [
      {"from_table": "employees", "from_column": "manager_id", "to_table": "employees", "to_column": "id"},
      {"from_table": "orders", "from_column": "customer_id", "to_table": "customers", "to_column": "id"},
      {"from_table": "orders", "from_column": "employee_id", "to_table": "employees", "to_column": "id"},
      {"from_table": "payments", "from_column": "order_id", "to_table": "orders", "to_column": "id"}
    ]
  }'::jsonb,
  TRUE
)
ON CONFLICT (id) DO UPDATE SET schema_info = EXCLUDED.schema_info, name = EXCLUDED.name, description = EXCLUDED.description;

-- E-commerce schema metadata (keep for backwards compatibility)
INSERT INTO databases (id, name, description, schema_info, is_active)
VALUES (
  'ecommerce_db',
  'Ecommerce DB',
  'Sample product inventory and purchase quantities',
  '{
    "tables": [
      {"name": "products", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "price", "type": "NUMERIC"}
      ]},
      {"name": "product_orders", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "product_id", "type": "INTEGER"},
        {"name": "quantity", "type": "INTEGER"},
        {"name": "order_date", "type": "DATE"}
      ]}
    ],
    "foreign_keys": [
      {"from_table": "product_orders", "from_column": "product_id", "to_table": "products", "to_column": "id"}
    ]
  }'::jsonb,
  TRUE
)
ON CONFLICT (id) DO NOTHING;

-- Seed execution tables

-- Employees
INSERT INTO employees (id, name, role, email, manager_id) VALUES
(1, 'Sarah Jenkins', 'CEO', 'sarah.j@enterprise.com', NULL),
(2, 'Michael Chang', 'Sales VP', 'michael.c@enterprise.com', 1),
(3, 'Robert Kelly', 'Account Manager', 'robert.k@enterprise.com', 2),
(4, 'Emily Watson', 'Sales Representative', 'emily.w@enterprise.com', 2),
(5, 'David Miller', 'Support Specialist', 'david.m@enterprise.com', 1)
ON CONFLICT (id) DO NOTHING;

-- Customers
INSERT INTO customers (id, name, city) VALUES
(1, 'Alice Smith', 'New York'),
(2, 'Bob Jones', 'Los Angeles'),
(3, 'Charlie Brown', 'Chicago'),
(4, 'Diana Prince', 'New York'),
(5, 'Evan Wright', 'Boston'),
(6, 'Fiona Gallagher', 'Chicago'),
(7, 'George Clark', 'San Francisco'),
(8, 'Hannah Abbott', 'Boston'),
(9, 'Ian Malcolm', 'Los Angeles'),
(10, 'Julia Roberts', 'New York')
ON CONFLICT (id) DO NOTHING;

-- Orders
INSERT INTO orders (id, customer_id, employee_id, order_date, amount) VALUES
(1, 1, 3, '2026-05-01', 120.50),
(2, 1, 4, '2026-05-15', 45.00),
(3, 2, 3, '2026-05-02', 250.00),
(4, 3, 4, '2026-05-03', 15.75),
(5, 4, 3, '2026-05-04', 350.00),
(6, 5, 4, '2026-05-06', 89.99),
(7, 6, 3, '2026-05-07', 12.50),
(8, 7, 4, '2026-05-10', 450.00),
(9, 8, 3, '2026-05-12', 75.25),
(10, 9, 4, '2026-05-14', 110.00),
(11, 10, 3, '2026-05-15', 500.00),
(12, 2, 4, '2026-05-16', 30.00),
(13, 3, 3, '2026-05-18', 65.40),
(14, 5, 4, '2026-05-20', 120.00),
(15, 7, 3, '2026-05-22', 95.00)
ON CONFLICT (id) DO NOTHING;

-- Payments
INSERT INTO payments (id, order_id, payment_date, amount, payment_method) VALUES
(1, 1, '2026-05-02', 120.50, 'Credit Card'),
(2, 2, '2026-05-16', 45.00, 'PayPal'),
(3, 3, '2026-05-02', 250.00, 'Credit Card'),
(4, 4, '2026-05-04', 15.75, 'Debit Card'),
(5, 5, '2026-05-04', 350.00, 'Bank Transfer'),
(6, 6, '2026-05-06', 89.99, 'Credit Card'),
(7, 7, '2026-05-08', 12.50, 'PayPal'),
(8, 8, '2026-05-10', 450.00, 'Credit Card'),
(9, 9, '2026-05-13', 75.25, 'Credit Card'),
(10, 10, '2026-05-14', 110.00, 'Debit Card'),
(11, 11, '2026-05-15', 500.00, 'Bank Transfer'),
(12, 12, '2026-05-17', 30.00, 'PayPal'),
(13, 13, '2026-05-19', 65.40, 'Credit Card'),
(14, 14, '2026-05-20', 120.00, 'Credit Card'),
(15, 15, '2026-05-23', 95.00, 'PayPal')
ON CONFLICT (id) DO NOTHING;

-- Products
INSERT INTO products (id, name, price) VALUES
(1, 'Laptop Pro', 1200.00),
(2, 'Wireless Mouse', 25.00),
(3, 'HD Monitor', 300.00),
(4, 'Mechanical Keyboard', 85.00),
(5, 'Noise-Cancelling Headphones', 150.00),
(6, 'USB-C Docking Station', 90.00),
(7, 'Smart Phone X', 800.00),
(8, 'Bluetooth Speaker', 45.00),
(9, 'Webcam 4K', 120.00),
(10, 'External SSD 1TB', 110.00)
ON CONFLICT (id) DO NOTHING;

-- Product Orders
INSERT INTO product_orders (id, product_id, quantity, order_date) VALUES
(1, 1, 1, '2026-05-01'),
(2, 2, 2, '2026-05-02'),
(3, 3, 1, '2026-05-03'),
(4, 5, 2, '2026-05-04'),
(5, 4, 1, '2026-05-05'),
(6, 1, 1, '2026-05-06'),
(7, 6, 3, '2026-05-07'),
(8, 7, 1, '2026-05-08'),
(9, 8, 4, '2026-05-09'),
(10, 9, 1, '2026-05-10'),
(11, 10, 2, '2026-05-11'),
(12, 2, 1, '2026-05-12'),
(13, 5, 1, '2026-05-13'),
(14, 3, 2, '2026-05-14'),
(15, 7, 2, '2026-05-15')
ON CONFLICT (id) DO NOTHING;

-- Reset PK sequences since we seeded manual IDs
SELECT setval('employees_id_seq', COALESCE((SELECT MAX(id)+1 FROM employees), 1), false);
SELECT setval('customers_id_seq', COALESCE((SELECT MAX(id)+1 FROM customers), 1), false);
SELECT setval('orders_id_seq', COALESCE((SELECT MAX(id)+1 FROM orders), 1), false);
SELECT setval('payments_id_seq', COALESCE((SELECT MAX(id)+1 FROM payments), 1), false);
SELECT setval('products_id_seq', COALESCE((SELECT MAX(id)+1 FROM products), 1), false);
SELECT setval('product_orders_id_seq', COALESCE((SELECT MAX(id)+1 FROM product_orders), 1), false);

COMMIT;


