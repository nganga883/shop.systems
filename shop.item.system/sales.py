from database import get_connection


PAYMENT_METHODS = ("Cash", "M-Pesa", "Bank")


def sell_product(product_id, amount, selling_price=None, payment_method="Cash"):
    """Record a sale and reduce stock as one database transaction."""
    invalid_amount = amount < 1
    invalid_price = selling_price is not None and selling_price < 0
    invalid_payment = payment_method not in PAYMENT_METHODS
    if invalid_amount or invalid_price or invalid_payment:
        return False

    connection = get_connection()
    try:
        with connection:
            stock_update = connection.execute(
                """
                UPDATE products
                SET quantity = quantity - ?
                WHERE id = ? AND quantity >= ?
                """,
                (amount, product_id, amount),
            )

            if stock_update.rowcount == 0:
                return False

            connection.execute(
                """
                INSERT INTO sales (
                    product_id,
                    quantity,
                    buying_price,
                    selling_price,
                    payment_method
                )
                SELECT
                    id,
                    ?,
                    buying_price,
                    COALESCE(?, selling_price),
                    ?
                FROM products
                WHERE id = ?
                """,
                (amount, selling_price, payment_method, product_id),
            )

        return True
    finally:
        connection.close()


def _period_condition(period):
    """Return the SQL date condition for a day or month report."""
    if period == "month":
        return "strftime('%Y-%m', s.sold_at) = ?"
    return "date(s.sold_at) = ?"


def _period_values(value, payment_method):
    """Return query values for a period and optional payment filter."""
    values = [value]
    if payment_method:
        values.append(payment_method)
    return values


def summary_for_period(period, value, payment_method=None):
    """Return money received and profit for a day or month."""
    condition = _period_condition(period)
    values = _period_values(value, payment_method)
    if payment_method:
        condition += " AND s.payment_method = ?"

    sql = f"""
        SELECT
            COALESCE(SUM(s.quantity * s.selling_price), 0) AS total,
            COALESCE(
                SUM(s.quantity * (s.selling_price - s.buying_price)),
                0
            ) AS profit
        FROM sales AS s
        WHERE {condition}
    """

    connection = get_connection()
    try:
        row = connection.execute(sql, values).fetchone()
        return row["total"], row["profit"]
    finally:
        connection.close()


def summary_for_day(day):
    """Return money received and profit for an ISO date (YYYY-MM-DD)."""
    return summary_for_period("day", day)


def today_summary():
    """Return today's money received and profit."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT date('now', 'localtime') AS day"
        ).fetchone()
    finally:
        connection.close()

    return summary_for_period("day", row["day"])


def sold_items_for_period(period, value, payment_method=None):
    """List products sold for a day or month, with current stock levels."""
    condition = _period_condition(period)
    values = _period_values(value, payment_method)
    if payment_method:
        condition += " AND s.payment_method = ?"

    sql = f"""
        SELECT
            p.id,
            p.name,
            p.quantity AS stock_left,
            SUM(s.quantity) AS quantity_sold,
            SUM(s.quantity * s.selling_price) AS sales_total,
            SUM(s.quantity * (s.selling_price - s.buying_price)) AS profit,
            s.payment_method
        FROM sales AS s
        JOIN products AS p ON p.id = s.product_id
        WHERE {condition}
        GROUP BY p.id, p.name, p.quantity, s.payment_method
        ORDER BY quantity_sold DESC, p.name
    """

    connection = get_connection()
    try:
        return connection.execute(sql, values).fetchall()
    finally:
        connection.close()


def sold_items_for_day(day):
    """Return sold items for one day for older callers."""
    return sold_items_for_period("day", day)


if __name__ == "__main__":
    print("Sold:", sell_product(1, 1))
    money_received, profit = today_summary()
    print("Today's money:", money_received)
    print("Today's profit:", profit)
