import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cosmetics.db")

SCHEMA_SQL = """
-- ─── DEPARTMENTS ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS departments (
    department_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE,
    budget          REAL NOT NULL,
    created_at      TEXT DEFAULT (date('now'))
);

-- ─── EMPLOYEES ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS employees (
    employee_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name      TEXT NOT NULL,
    last_name       TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    phone           TEXT,
    department_id   INTEGER REFERENCES departments(department_id),
    job_title       TEXT NOT NULL,
    salary          REAL NOT NULL,
    hire_date       TEXT NOT NULL,
    is_active       INTEGER DEFAULT 1
);

-- ─── SUPPLIERS ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS suppliers (
    supplier_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    contact_name    TEXT,
    email           TEXT,
    phone           TEXT,
    country         TEXT,
    city            TEXT,
    rating          REAL DEFAULT 3.0,
    is_active       INTEGER DEFAULT 1
);

-- ─── CATEGORIES ─────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS categories (
    category_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL UNIQUE,
    description     TEXT,
    parent_id       INTEGER REFERENCES categories(category_id)
);

-- ─── PRODUCTS ───────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS products (
    product_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    sku             TEXT NOT NULL UNIQUE,
    category_id     INTEGER REFERENCES categories(category_id),
    supplier_id     INTEGER REFERENCES suppliers(supplier_id),
    description     TEXT,
    ingredients     TEXT,
    brand           TEXT,
    unit_cost       REAL NOT NULL,
    unit_price      REAL NOT NULL,
    weight_g        REAL,
    is_active       INTEGER DEFAULT 1,
    created_at      TEXT DEFAULT (date('now'))
);

-- ─── INVENTORY ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS inventory (
    inventory_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id      INTEGER NOT NULL REFERENCES products(product_id),
    quantity        INTEGER NOT NULL DEFAULT 0,
    reorder_level   INTEGER DEFAULT 20,
    warehouse_loc   TEXT,
    last_updated    TEXT DEFAULT (datetime('now'))
);

-- ─── CUSTOMERS ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS customers (
    customer_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name      TEXT NOT NULL,
    last_name       TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    phone           TEXT,
    city            TEXT,
    country         TEXT DEFAULT 'Egypt',
    skin_type       TEXT,
    loyalty_points  INTEGER DEFAULT 0,
    joined_date     TEXT DEFAULT (date('now'))
);

-- ─── ORDERS ─────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    order_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id     INTEGER NOT NULL REFERENCES customers(customer_id),
    employee_id     INTEGER REFERENCES employees(employee_id),
    order_date      TEXT NOT NULL,
    status          TEXT DEFAULT 'pending',
    shipping_city   TEXT,
    discount_pct    REAL DEFAULT 0,
    notes           TEXT
);

-- ─── ORDER ITEMS ────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS order_items (
    item_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        INTEGER NOT NULL REFERENCES orders(order_id),
    product_id      INTEGER NOT NULL REFERENCES products(product_id),
    quantity        INTEGER NOT NULL,
    unit_price      REAL NOT NULL,
    discount_pct    REAL DEFAULT 0
);

-- ─── SALES ──────────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sales (
    sale_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id        INTEGER NOT NULL REFERENCES orders(order_id),
    sale_date       TEXT NOT NULL,
    total_amount    REAL NOT NULL,
    tax_amount      REAL DEFAULT 0,
    payment_method  TEXT DEFAULT 'cash',
    is_returned     INTEGER DEFAULT 0
);

-- ─── REVENUE REPORTS ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS revenue_reports (
    report_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    report_month    TEXT NOT NULL,
    total_revenue   REAL NOT NULL,
    total_cost      REAL NOT NULL,
    gross_profit    REAL NOT NULL,
    orders_count    INTEGER NOT NULL,
    new_customers   INTEGER DEFAULT 0,
    created_at      TEXT DEFAULT (datetime('now'))
);
"""

SCHEMA_DESCRIPTION = """
Database: Cosmetics Company (SQLite)

Tables:
1. departments(department_id, name, budget, created_at)
2. employees(employee_id, first_name, last_name, email, phone, department_id→departments, job_title, salary, hire_date, is_active)
3. suppliers(supplier_id, name, contact_name, email, phone, country, city, rating, is_active)
4. categories(category_id, name, description, parent_id→categories)
5. products(product_id, name, sku, category_id→categories, supplier_id→suppliers, description, ingredients, brand, unit_cost, unit_price, weight_g, is_active, created_at)
6. inventory(inventory_id, product_id→products, quantity, reorder_level, warehouse_loc, last_updated)
7. customers(customer_id, first_name, last_name, email, phone, city, country, skin_type, loyalty_points, joined_date)
8. orders(order_id, customer_id→customers, employee_id→employees, order_date, status[pending/processing/shipped/delivered/cancelled], shipping_city, discount_pct, notes)
9. order_items(item_id, order_id→orders, product_id→products, quantity, unit_price, discount_pct)
10. sales(sale_id, order_id→orders, sale_date, total_amount, tax_amount, payment_method[cash/card/online], is_returned)
11. revenue_reports(report_id, report_month[YYYY-MM], total_revenue, total_cost, gross_profit, orders_count, new_customers, created_at)

Key relationships:
- products → categories, suppliers
- employees → departments
- orders → customers, employees
- order_items → orders, products
- sales → orders
- inventory → products
"""

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_connection()
    conn.executescript(SCHEMA_SQL)
    conn.commit()
    conn.close()
    print("✅ Database schema created.")
