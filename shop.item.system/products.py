import sqlite3

from database import get_connection


def execute_change(sql, values=()):
    """Run one database change and return the number of affected rows."""
    connection = get_connection()
    try:
        with connection:
            result = connection.execute(sql, values)
            return result.rowcount
    finally:
        connection.close()


def add_product(name, buying_price, selling_price, quantity):
    """Add a product; return False if it violates a database constraint."""
    sql = """
        INSERT INTO products (name, buying_price, selling_price, quantity)
        VALUES (?, ?, ?, ?)
    """
    try:
        execute_change(sql, (name, buying_price, selling_price, quantity))
        return True
    except sqlite3.IntegrityError:
        return False


def list_products():
    """Return all products sorted by name."""
    connection = get_connection()
    try:
        return connection.execute(
            "SELECT * FROM products ORDER BY name"
        ).fetchall()
    finally:
        connection.close()


def update_product(product_id, name, buying_price, selling_price, quantity):
    """Update a product; return False if its name or values are invalid."""
    sql = """
        UPDATE products
        SET name = ?, buying_price = ?, selling_price = ?, quantity = ?
        WHERE id = ?
    """
    values = (name, buying_price, selling_price, quantity, product_id)

    try:
        return execute_change(sql, values) == 1
    except sqlite3.IntegrityError:
        return False


def delete_product(product_id):
    """Delete a product unless sales records still refer to it."""
    sql = "DELETE FROM products WHERE id = ?"
    try:
        return execute_change(sql, (product_id,)) == 1
    except sqlite3.IntegrityError:
        return False


def restock_product(product_id, amount):
    """Add units to an existing product's stock."""
    if amount < 1:
        return False

    sql = "UPDATE products SET quantity = quantity + ? WHERE id = ?"
    return execute_change(sql, (amount, product_id)) == 1


if __name__ == "__main__":
    sample_added = add_product("TV 32 inch", 12000, 15000, 5)
    print("Added sample product:", sample_added)

    for product in list_products():
        print(
            product["id"],
            product["name"],
            product["selling_price"],
            product["quantity"],
        )
