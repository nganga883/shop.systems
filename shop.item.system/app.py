from datetime import date, datetime

from flask import Flask, flash, redirect, render_template, request, url_for

from database import create_tables
from products import (
    add_product,
    delete_product,
    list_products,
    restock_product,
    update_product,
)
from sales import (
    PAYMENT_METHODS,
    sell_product,
    sold_items_for_period,
    summary_for_period,
)


app = Flask(__name__)
app.secret_key = "shop-item-system-local-key"

# Initialize the database for both direct runs and Flask CLI runs.
create_tables()


def normalize_period(period, value):
    """Return a valid day or month filter value."""
    if period == "month":
        try:
            month = datetime.strptime(value, "%Y-%m")
        except ValueError:
            return "month", date.today().strftime("%Y-%m")
        return "month", month.strftime("%Y-%m")

    try:
        day = date.fromisoformat(value)
    except ValueError:
        day = date.today()
    return "day", day.isoformat()


def report_redirect(anchor):
    """Return to the same report selection after a sale or restock action."""
    period, value = normalize_period(
        request.form.get("report_period", "day"),
        request.form.get("report_period_value", date.today().isoformat()),
    )
    payment_method = request.form.get("report_payment_method", "All")

    if payment_method not in PAYMENT_METHODS and payment_method != "All":
        payment_method = "All"

    report_url = url_for(
        "home",
        period=period,
        period_value=value,
        payment_method=payment_method,
    )
    return redirect(f"{report_url}#{anchor}")


def read_product_form():
    """Read and validate the fields shared by the add and edit forms."""
    name = request.form.get("name", "").strip()
    if not name:
        raise ValueError("Enter a product name.")

    try:
        buying_price = int(request.form.get("buying_price", ""))
        selling_price = int(request.form.get("selling_price", ""))
        quantity = int(request.form.get("quantity", ""))
    except ValueError:
        raise ValueError("Prices and quantity must be whole numbers.") from None

    if min(buying_price, selling_price, quantity) < 0:
        raise ValueError("Prices and quantity cannot be negative.")

    return name, buying_price, selling_price, quantity


@app.route("/app")
def home():
    """Show the dashboard, inventory, and selected sales report."""
    search_query = request.args.get("q", "").strip()
    period, period_value = normalize_period(
        request.args.get("period", "day"),
        request.args.get("period_value", date.today().isoformat()),
    )
    selected_method = request.args.get("payment_method", "All")
    if selected_method not in PAYMENT_METHODS and selected_method != "All":
        selected_method = "All"

    payment_filter = None if selected_method == "All" else selected_method
    all_products = list_products()
    visible_products = all_products

    if search_query:
        normalized_query = search_query.casefold()
        visible_products = [
            product
            for product in all_products
            if normalized_query in product["name"].casefold()
        ]

    total_sales, total_profit = summary_for_period(
        period,
        period_value,
        payment_filter,
    )
    stock_value = sum(
        product["buying_price"] * product["quantity"]
        for product in all_products
    )

    return render_template(
        "index.html",
        products=visible_products,
        total=total_sales,
        profit=total_profit,
        stock_value=stock_value,
        sold_items=sold_items_for_period(
            period,
            period_value,
            payment_filter,
        ),
        selected_period=period,
        period_value=period_value,
        selected_method=selected_method,
        query=search_query,
    )


@app.route("/")
def landing():
    """Introduce the shop system and direct visitors to the workspace."""
    return render_template("landing.html")


@app.route("/products/add", methods=["POST"])
def create_product():
    """Add a product to the inventory."""
    try:
        product_fields = read_product_form()
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("home") + "#add-stock")

    if add_product(*product_fields):
        flash(f"{product_fields[0]} was added to your stock.", "success")
    else:
        flash("That product name already exists. Choose a different name.", "error")

    return redirect(url_for("home") + "#stock")


@app.route("/products/<int:product_id>/update", methods=["POST"])
def edit_product(product_id):
    """Update a product's name, prices, or available quantity."""
    try:
        product_fields = read_product_form()
    except ValueError as error:
        flash(str(error), "error")
        return redirect(url_for("home") + "#stock")

    if update_product(product_id, *product_fields):
        flash(f"{product_fields[0]} was updated.", "success")
    else:
        flash("Could not update the product. Check that its name is unique.", "error")

    return redirect(url_for("home") + "#stock")


@app.route("/products/<int:product_id>/sell", methods=["POST"])
def record_sale(product_id):
    """Record a sale and update the available stock."""
    try:
        quantity = int(request.form.get("quantity", ""))
        selling_price = int(request.form.get("selling_price", ""))
    except ValueError:
        quantity = 0
        selling_price = -1

    payment_method = request.form.get("payment_method", "")
    sale_was_recorded = sell_product(
        product_id,
        quantity,
        selling_price,
        payment_method,
    )

    if sale_was_recorded:
        flash("Sale recorded and stock updated.", "success")
    else:
        flash("Check the quantity, sale price and payment method.", "error")

    return report_redirect("stock")


@app.route("/products/<int:product_id>/delete", methods=["POST"])
def remove_product(product_id):
    """Remove a product that has no recorded sales."""
    if delete_product(product_id):
        flash("Product removed from stock.", "success")
    else:
        flash("This product has sales recorded and cannot be deleted.", "error")

    return redirect(url_for("home") + "#stock")


@app.route("/products/<int:product_id>/restock", methods=["POST"])
def add_stock(product_id):
    """Increase the available quantity for an existing product."""
    try:
        quantity = int(request.form.get("quantity", ""))
    except ValueError:
        quantity = 0

    if restock_product(product_id, quantity):
        flash(f"Added {quantity} units to stock.", "success")
    else:
        flash("Enter a restock quantity greater than zero.", "error")

    return report_redirect("sold-items")


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False,
    )
