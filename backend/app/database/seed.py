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
    """,
    """
    CREATE TABLE IF NOT EXISTS books (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title VARCHAR(255) NOT NULL,
      author VARCHAR(255) NOT NULL,
      genre VARCHAR(100) NOT NULL,
      published_year INTEGER NOT NULL,
      quantity INTEGER NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS members (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      email VARCHAR(255) UNIQUE NOT NULL,
      join_date DATE NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS loans (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
      member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
      loan_date DATE NOT NULL,
      return_date DATE,
      status VARCHAR(50) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS departments (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      budget NUMERIC(12, 2) NOT NULL,
      location VARCHAR(255) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS staff (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      email VARCHAR(255) UNIQUE NOT NULL,
      hire_date DATE NOT NULL,
      salary NUMERIC(10, 2) NOT NULL,
      department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS projects (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name VARCHAR(255) NOT NULL,
      budget NUMERIC(12, 2) NOT NULL,
      department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL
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
    """,
    """
    CREATE TABLE IF NOT EXISTS books (
      id SERIAL PRIMARY KEY,
      title VARCHAR(255) NOT NULL,
      author VARCHAR(255) NOT NULL,
      genre VARCHAR(100) NOT NULL,
      published_year INTEGER NOT NULL,
      quantity INTEGER NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS members (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      email VARCHAR(255) UNIQUE NOT NULL,
      join_date DATE NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS loans (
      id SERIAL PRIMARY KEY,
      book_id INTEGER REFERENCES books(id) ON DELETE CASCADE,
      member_id INTEGER REFERENCES members(id) ON DELETE CASCADE,
      loan_date DATE NOT NULL,
      return_date DATE,
      status VARCHAR(50) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS departments (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      budget NUMERIC(12, 2) NOT NULL,
      location VARCHAR(255) NOT NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS staff (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      email VARCHAR(255) UNIQUE NOT NULL,
      hire_date DATE NOT NULL,
      salary NUMERIC(10, 2) NOT NULL,
      department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL
    );
    """,
    """
    CREATE TABLE IF NOT EXISTS projects (
      id SERIAL PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      budget NUMERIC(12, 2) NOT NULL,
      department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL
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

LIBRARY_DB_SCHEMA = {
    "tables": [
      {"name": "books", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "title", "type": "TEXT"},
        {"name": "author", "type": "TEXT"},
        {"name": "genre", "type": "TEXT"},
        {"name": "published_year", "type": "INTEGER"},
        {"name": "quantity", "type": "INTEGER"}
      ]},
      {"name": "members", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "email", "type": "TEXT"},
        {"name": "join_date", "type": "DATE"}
      ]},
      {"name": "loans", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "book_id", "type": "INTEGER"},
        {"name": "member_id", "type": "INTEGER"},
        {"name": "loan_date", "type": "DATE"},
        {"name": "return_date", "type": "DATE"},
        {"name": "status", "type": "TEXT"}
      ]}
    ],
    "foreign_keys": [
      {"from_table": "loans", "from_column": "book_id", "to_table": "books", "to_column": "id"},
      {"from_table": "loans", "from_column": "member_id", "to_table": "members", "to_column": "id"}
    ]
}

HR_DB_SCHEMA = {
    "tables": [
      {"name": "departments", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "budget", "type": "NUMERIC"},
        {"name": "location", "type": "TEXT"}
      ]},
      {"name": "staff", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "email", "type": "TEXT"},
        {"name": "hire_date", "type": "DATE"},
        {"name": "salary", "type": "NUMERIC"},
        {"name": "department_id", "type": "INTEGER"}
      ]},
      {"name": "projects", "columns": [
        {"name": "id", "type": "INTEGER"},
        {"name": "name", "type": "TEXT"},
        {"name": "budget", "type": "NUMERIC"},
        {"name": "department_id", "type": "INTEGER"}
      ]}
    ],
    "foreign_keys": [
      {"from_table": "staff", "from_column": "department_id", "to_table": "departments", "to_column": "id"},
      {"from_table": "projects", "from_column": "department_id", "to_table": "departments", "to_column": "id"}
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

        # Check if library_db exists
        lib_db = db.query(Database).filter(Database.id == "library_db").first()
        if not lib_db:
            logger.info("Seeding library_db metadata...")
            lib_db = Database(
                id="library_db",
                name="Library DB",
                description="Sample public library dataset containing books, members, and active/completed loans.",
                schema_info=LIBRARY_DB_SCHEMA,
                is_active=True
            )
            db.add(lib_db)

        # Check if hr_db exists
        hr_db_obj = db.query(Database).filter(Database.id == "hr_db").first()
        if not hr_db_obj:
            logger.info("Seeding hr_db metadata...")
            hr_db_obj = Database(
                id="hr_db",
                name="HR & Projects DB",
                description="Sample corporate HR database containing departments, staff members, and projects.",
                schema_info=HR_DB_SCHEMA,
                is_active=True
            )
            db.add(hr_db_obj)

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

            # Books
            if "books" in inspect_res.get_table_names():
                books_count = db.execute(text("SELECT COUNT(*) FROM books")).scalar()
                if books_count == 0:
                    logger.info("Seeding books table...")
                    db.execute(text(
                        "INSERT INTO books (id, title, author, genre, published_year, quantity) VALUES "
                        "(1, 'The Great Gatsby', 'F. Scott Fitzgerald', 'Fiction', 1925, 3), "
                        "(2, '1984', 'George Orwell', 'Dystopian', 1949, 5), "
                        "(3, 'To Kill a Mockingbird', 'Harper Lee', 'Classic', 1960, 2), "
                        "(4, 'The Hobbit', 'J.R.R. Tolkien', 'Fantasy', 1937, 4), "
                        "(5, 'A Brief History of Time', 'Stephen Hawking', 'Science', 1988, 1)"
                    ))

            # Members
            if "members" in inspect_res.get_table_names():
                members_count = db.execute(text("SELECT COUNT(*) FROM members")).scalar()
                if members_count == 0:
                    logger.info("Seeding members table...")
                    db.execute(text(
                        "INSERT INTO members (id, name, email, join_date) VALUES "
                        "(1, 'John Doe', 'john.doe@email.com', '2025-01-15'), "
                        "(2, 'Jane Smith', 'jane.smith@email.com', '2025-03-22'), "
                        "(3, 'Sam Brown', 'sam.brown@email.com', '2026-02-10'), "
                        "(4, 'Lucy Heart', 'lucy.h@email.com', '2026-05-01')"
                    ))

            # Loans
            if "loans" in inspect_res.get_table_names():
                loans_count = db.execute(text("SELECT COUNT(*) FROM loans")).scalar()
                if loans_count == 0:
                    logger.info("Seeding loans table...")
                    db.execute(text(
                        "INSERT INTO loans (id, book_id, member_id, loan_date, return_date, status) VALUES "
                        "(1, 1, 1, '2026-05-10', '2026-05-24', 'Returned'), "
                        "(2, 2, 1, '2026-05-15', NULL, 'Active'), "
                        "(3, 3, 2, '2026-05-12', '2026-05-20', 'Returned'), "
                        "(4, 4, 3, '2026-05-20', NULL, 'Active'), "
                        "(5, 1, 4, '2026-05-22', NULL, 'Active')"
                    ))

            # Departments
            if "departments" in inspect_res.get_table_names():
                depts_count = db.execute(text("SELECT COUNT(*) FROM departments")).scalar()
                if depts_count == 0:
                    logger.info("Seeding departments table...")
                    db.execute(text(
                        "INSERT INTO departments (id, name, budget, location) VALUES "
                        "(1, 'Engineering', 500000.00, 'New York'), "
                        "(2, 'Human Resources', 120000.00, 'Chicago'), "
                        "(3, 'Marketing', 250000.00, 'San Francisco'), "
                        "(4, 'Finance', 300000.00, 'New York')"
                    ))

            # Staff
            if "staff" in inspect_res.get_table_names():
                staff_count = db.execute(text("SELECT COUNT(*) FROM staff")).scalar()
                if staff_count == 0:
                    logger.info("Seeding staff table...")
                    db.execute(text(
                        "INSERT INTO staff (id, name, email, hire_date, salary, department_id) VALUES "
                        "(1, 'Alice Johnson', 'alice.j@company.com', '2024-03-01', 95000.00, 1), "
                        "(2, 'Bob Williams', 'bob.w@company.com', '2024-08-15', 80000.00, 1), "
                        "(3, 'Carol Davis', 'carol.d@company.com', '2025-01-10', 65000.00, 2), "
                        "(4, 'Dave Miller', 'dave.m@company.com', '2025-06-01', 75000.00, 3), "
                        "(5, 'Eve Wilson', 'eve.w@company.com', '2026-02-15', 110000.00, 4)"
                    ))

            # Projects
            if "projects" in inspect_res.get_table_names():
                proj_count = db.execute(text("SELECT COUNT(*) FROM projects")).scalar()
                if proj_count == 0:
                    logger.info("Seeding projects table...")
                    db.execute(text(
                        "INSERT INTO projects (id, name, budget, department_id) VALUES "
                        "(1, 'Project Alpha', 150000.00, 1), "
                        "(2, 'Project Beta', 80000.00, 1), "
                        "(3, 'Talent Acquisition', 30000.00, 2), "
                        "(4, 'Global Campaign', 120000.00, 3)"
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
                db.execute(text("SELECT setval('books_id_seq', COALESCE((SELECT MAX(id)+1 FROM books), 1), false)"))
                db.execute(text("SELECT setval('members_id_seq', COALESCE((SELECT MAX(id)+1 FROM members), 1), false)"))
                db.execute(text("SELECT setval('loans_id_seq', COALESCE((SELECT MAX(id)+1 FROM loans), 1), false)"))
                db.execute(text("SELECT setval('departments_id_seq', COALESCE((SELECT MAX(id)+1 FROM departments), 1), false)"))
                db.execute(text("SELECT setval('staff_id_seq', COALESCE((SELECT MAX(id)+1 FROM staff), 1), false)"))
                db.execute(text("SELECT setval('projects_id_seq', COALESCE((SELECT MAX(id)+1 FROM projects), 1), false)"))

            db.commit()
            logger.info("Database seeding complete.")
    except Exception as e:
        logger.error("Failed to seed execution data: %s", e)
        db.rollback()
