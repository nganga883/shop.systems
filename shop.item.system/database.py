import sqlite3
from pathlib import Path


DATABASE = Path(__file__).resolve().with_name("shop.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL UNIQUE,
    buying_price  INTEGER NOT NULL CHECK (buying_price >= 0),
    selling_price INTEGER NOT NULL CHECK (selling_price >= 0),
    quantity      INTEGER NOT NULL CHECK (quantity >= 0)
);

CREATE TABLE IF NOT EXISTS sales (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id     INTEGER NOT NULL REFERENCES products (id),
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    buying_price   INTEGER NOT NULL,
    selling_price  INTEGER NOT NULL,
    payment_method TEXT    NOT NULL DEFAULT 'Cash'
        CHECK (payment_method IN ('Cash', 'M-Pesa', 'Bank')),
    sold_at        TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""


def get_connection():
    """Open a database connection with row access and foreign keys enabled."""
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_tables():
    """Create the shop tables and migrate older databases when needed."""
    connection = get_connection()
    try:
        connection.executescript(SCHEMA)

        sales_columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(sales)")
        }
        if "payment_method" not in sales_columns:
            connection.execute(
                "ALTER TABLE sales ADD COLUMN payment_method TEXT "
                "NOT NULL DEFAULT 'Cash' "
                "CHECK (payment_method IN ('Cash', 'M-Pesa', 'Bank'))"
            )

        connection.commit()
    finally:
        connection.close()


if __name__ == "__main__":
    create_tables()
    print("Database is ready.")
