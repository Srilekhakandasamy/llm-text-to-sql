import logging
from sqlalchemy import text, inspect
from sqlalchemy.orm import Session
from app.database.models import Database, User

logger = logging.getLogger(__name__)

# Target execution tables DDL
SQLITE_CREATE_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS employees (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      role VARCHAR(255) NOT NULL,
      email VARCHAR(255) UNIQUE NOT NULL,
      manager_id INTEGER REFERENCES employees(id) ON DELETE SET NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS customers (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      city VARCHAR(255) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS orders (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
      employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL,
      order_date DATE NOT NULL,
      amount NUMERIC(10, 2) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS payments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
      payment_date DATE NOT NULL,
      amount NUMERIC(10, 2) NOT NULL,
      payment_method VARCHAR(100) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      price NUMERIC(10, 2) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS product_orders (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
      quantity INTEGER NOT NULL,
      order_date DATE NOT NULL
    );
    """
]

POSTGRES_CREATE_TABLES = [
    """
    CREATE TABLE IF NOT EXISTS employees (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      role VARCHAR(255) NOT NULL,
      email VARCHAR(255) UNIQUE NOT NULL,
      manager_id INTEGER REFERENCES employees(id) ON DELETE SET NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS customers (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      city VARCHAR(255) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS orders (
      id SERIAL PRIMARY KEY,
      customer_id INTEGER REFERENCES customers(id) ON DELETE CASCADE,
      employee_id INTEGER REFERENCES employees(id) ON DELETE SET NULL,
      order_date DATE NOT NULL,
      amount NUMERIC(10, 2) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS payments (
      id SERIAL PRIMARY KEY,
      order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
      payment_date DATE NOT NULL,
      amount NUMERIC(10, 2) NOT NULL,
      payment_method VARCHAR(100) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS products (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      price NUMERIC(10, 2) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS product_orders (
      id SERIAL PRIMARY KEY,
      product_id INTEGER REFERENCES products(id) ON DELETE CASCADE,
      quantity INTEGER NOT NULL,
      order_date DATE NOT NULL
    );
    """
]

CUSTOMERS_DB_SCHEMA = {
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
}

ECOMMERCE_DB_SCHEMA = {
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
}

def seed_db(db: Session, engine):
    """Create target execution tables and seed initial database metadata and data."""
    is_sqlite = engine.url.drivername.startswith("sqlite")
    logger.info("Starting database seeding (sqlite=%s)...", is_sqlite)

    # 1. Create target execution tables
    create_statements = SQLITE_CREATE_TABLES if is_sqlite else POSTGRES_CREATE_TABLES
    for stmt in create_statements:
        try:
            db.execute(text(stmt))
        except Exception as e:
            logger.error("Failed to run DDL: %s. Error: %s", stmt.strip().split('\n')[1], e)
    db.commit()

    # 2. Seed Databases metadata
    try:
        # Check if customers_db exists
        cust_db = db.query(Database).filter(Database.id == "customers_db").first()
        if not cust_db:
            logger.info("Seeding customers_db metadata...")
            cust_db = Database(
                id="customers_db",
                name="Business DB",
                description="Sample enterprise dataset containing customers, products, orders, payments, and employees.",
                schema_info=CUSTOMERS_DB_SCHEMA,
                is_active=True
            )
            db.add(cust_db)

        # Check if ecommerce_db exists
        ecom_db = db.query(Database).filter(Database.id == "ecommerce_db").first()
        if not ecom_db:
            logger.info("Seeding ecommerce_db metadata...")
            ecom_db = Database(
                id="ecommerce_db",
                name="Ecommerce DB",
                description="Sample product inventory and purchase quantities",
                schema_info=ECOMMERCE_DB_SCHEMA,
                is_active=True
            )
            db.add(ecom_db)
        db.commit()
    except Exception as e:
        logger.error("Failed to seed database metadata: %s", e)
        db.rollback()

    # 3. Seed Default User (if not exists)
    try:
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            logger.info("Seeding default admin user...")
            # For local/testing development convenience, seed a user.
            # Real production environments should have standard user registration.
            from passlib.hash import bcrypt
            hashed = bcrypt.hash("admin123")
            admin_user = User(
                username="admin",
                email="admin@example.com",
                hashed_password=hashed,
                is_active=True
            )
            db.add(admin_user)
            db.commit()
    except Exception as e:
        logger.error("Failed to seed default user: %s", e)
        db.rollback()

    # 4. Seed execution rows (if tables are empty)
    try:
        # Check if employees has data
        inspect_res = inspect(engine)
        if "employees" in inspect_res.get_table_names():
            emp_count = db.execute(text("SELECT COUNT(*) FROM employees")).scalar()
            if emp_count == 0:
                logger.info("Seeding employees table...")
                db.execute(text(
                    "INSERT INTO employees (id, name, role, email, manager_id) VALUES "
                    "(1, 'Sarah Jenkins', 'CEO', 'sarah.j@enterprise.com', NULL), "
                    "(2, 'Michael Chang', 'Sales VP', 'michael.c@enterprise.com', 1), "
                    "(3, 'Robert Kelly', 'Account Manager', 'robert.k@enterprise.com', 2), "
                    "(4, 'Emily Watson', 'Sales Representative', 'emily.w@enterprise.com', 2), "
                    "(5, 'David Miller', 'Support Specialist', 'david.m@enterprise.com', 1)"
                ))

            # Customers
            cust_count = db.execute(text("SELECT COUNT(*) FROM customers")).scalar()
            if cust_count == 0:
                logger.info("Seeding customers table...")
                db.execute(text(
                    "INSERT INTO customers (id, name, city) VALUES "
                    "(1, 'Alice Smith', 'New York'), "
                    "(2, 'Bob Jones', 'Los Angeles'), "
                    "(3, 'Charlie Brown', 'Chicago'), "
                    "(4, 'Diana Prince', 'New York'), "
                    "(5, 'Evan Wright', 'Boston'), "
                    "(6, 'Fiona Gallagher', 'Chicago'), "
                    "(7, 'George Clark', 'San Francisco'), "
                    "(8, 'Hannah Abbott', 'Boston'), "
                    "(9, 'Ian Malcolm', 'Los Angeles'), "
                    "(10, 'Julia Roberts', 'New York')"
                ))

            # Orders
            orders_count = db.execute(text("SELECT COUNT(*) FROM orders")).scalar()
            if orders_count == 0:
                logger.info("Seeding orders table...")
                db.execute(text(
                    "INSERT INTO orders (id, customer_id, employee_id, order_date, amount) VALUES "
                    "(1, 1, 3, '2026-05-01', 120.50), "
                    "(2, 1, 4, '2026-05-15', 45.00), "
                    "(3, 2, 3, '2026-05-02', 250.00), "
                    "(4, 3, 4, '2026-05-03', 15.75), "
                    "(5, 4, 3, '2026-05-04', 350.00), "
                    "(6, 5, 4, '2026-05-06', 89.99), "
                    "(7, 6, 3, '2026-05-07', 12.50), "
                    "(8, 7, 4, '2026-05-10', 450.00), "
                    "(9, 8, 3, '2026-05-12', 75.25), "
                    "(10, 9, 4, '2026-05-14', 110.00), "
                    "(11, 10, 3, '2026-05-15', 500.00), "
                    "(12, 2, 4, '2026-05-16', 30.00), "
                    "(13, 3, 3, '2026-05-18', 65.40), "
                    "(14, 5, 4, '2026-05-20', 120.00), "
                    "(15, 7, 3, '2026-05-22', 95.00)"
                ))

            # Payments
            payments_count = db.execute(text("SELECT COUNT(*) FROM payments")).scalar()
            if payments_count == 0:
                logger.info("Seeding payments table...")
                db.execute(text(
                    "INSERT INTO payments (id, order_id, payment_date, amount, payment_method) VALUES "
                    "(1, 1, '2026-05-02', 120.50, 'Credit Card'), "
                    "(2, 2, '2026-05-16', 45.00, 'PayPal'), "
                    "(3, 3, '2026-05-02', 250.00, 'Credit Card'), "
                    "(4, 4, '2026-05-04', 15.75, 'Debit Card'), "
                    "(5, 5, '2026-05-04', 350.00, 'Bank Transfer'), "
                    "(6, 6, '2026-05-06', 89.99, 'Credit Card'), "
                    "(7, 7, '2026-05-08', 12.50, 'PayPal'), "
                    "(8, 8, '2026-05-10', 450.00, 'Credit Card'), "
                    "(9, 9, '2026-05-13', 75.25, 'Credit Card'), "
                    "(10, 10, '2026-05-14', 110.00, 'Debit Card'), "
                    "(11, 11, '2026-05-15', 500.00, 'Bank Transfer'), "
                    "(12, 12, '2026-05-17', 30.00, 'PayPal'), "
                    "(13, 13, '2026-05-19', 65.40, 'Credit Card'), "
                    "(14, 14, '2026-05-20', 120.00, 'Credit Card'), "
                    "(15, 15, '2026-05-23', 95.00, 'PayPal')"
                ))

            # Products
            products_count = db.execute(text("SELECT COUNT(*) FROM products")).scalar()
            if products_count == 0:
                logger.info("Seeding products table...")
                db.execute(text(
                    "INSERT INTO products (id, name, price) VALUES "
                    "(1, 'Laptop Pro', 1200.00), "
                    "(2, 'Wireless Mouse', 25.00), "
                    "(3, 'HD Monitor', 300.00), "
                    "(4, 'Mechanical Keyboard', 85.00), "
                    "(5, 'Noise-Cancelling Headphones', 150.00), "
                    "(6, 'USB-C Docking Station', 90.00), "
                    "(7, 'Smart Phone X', 800.00), "
                    "(8, 'Bluetooth Speaker', 45.00), "
                    "(9, 'Webcam 4K', 120.00), "
                    "(10, 'External SSD 1TB', 110.00)"
                ))

            # Product Orders
            po_count = db.execute(text("SELECT COUNT(*) FROM product_orders")).scalar()
            if po_count == 0:
                logger.info("Seeding product_orders table...")
                db.execute(text(
                    "INSERT INTO product_orders (id, product_id, quantity, order_date) VALUES "
                    "(1, 1, 1, '2026-05-01'), "
                    "(2, 2, 2, '2026-05-02'), "
                    "(3, 3, 1, '2026-05-03'), "
                    "(4, 5, 2, '2026-05-04'), "
                    "(5, 4, 1, '2026-05-05'), "
                    "(6, 1, 1, '2026-05-06'), "
                    "(7, 6, 3, '2026-05-07'), "
                    "(8, 7, 1, '2026-05-08'), "
                    "(9, 8, 4, '2026-05-09'), "
                    "(10, 9, 1, '2026-05-10'), "
                    "(11, 10, 2, '2026-05-11'), "
                    "(12, 2, 1, '2026-05-12'), "
                    "(13, 5, 1, '2026-05-13'), "
                    "(14, 3, 2, '2026-05-14'), "
                    "(15, 7, 2, '2026-05-15')"
                ))

            # Reset PK sequences for postgres
            if not is_sqlite:
                logger.info("Resetting PostgreSQL PK sequences...")
                db.execute(text("SELECT setval('employees_id_seq', COALESCE((SELECT MAX(id)+1 FROM employees), 1), false)"))
                db.execute(text("SELECT setval('customers_id_seq', COALESCE((SELECT MAX(id)+1 FROM customers), 1), false)"))
                db.execute(text("SELECT setval('orders_id_seq', COALESCE((SELECT MAX(id)+1 FROM orders), 1), false)"))
                db.execute(text("SELECT setval('payments_id_seq', COALESCE((SELECT MAX(id)+1 FROM payments), 1), false)"))
                db.execute(text("SELECT setval('products_id_seq', COALESCE((SELECT MAX(id)+1 FROM products), 1), false)"))
                db.execute(text("SELECT setval('product_orders_id_seq', COALESCE((SELECT MAX(id)+1 FROM product_orders), 1), false)"))

            db.commit()
            logger.info("Database seeding complete.")
    except Exception as e:
        logger.error("Failed to seed execution data: %s", e)
        db.rollback()
