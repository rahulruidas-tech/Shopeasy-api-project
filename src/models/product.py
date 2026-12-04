"""
MODEL layer for products: the ONLY place that contains SQL for this table.
"""

from src.db import get_cursor

SORT_OPTIONS = {  # whitelist: never put raw user input into ORDER BY
    "id": "id",
    "name": "name",
    "-name": "name DESC",
    "price": "price",
    "-price": "price DESC",
}


def get_all(max_price=None, min_price=None, in_stock=False, sort="id"):
    sql = "SELECT id, name, price, stock FROM products WHERE 1 = 1"
    params = []

    if max_price is not None:
        sql += " AND price <= %s"
        params.append(max_price)

    if min_price is not None:
        sql += " AND price >= %s"
        params.append(min_price)

    if in_stock:
        sql += " AND stock > 0"

    sql += " ORDER BY " + SORT_OPTIONS[sort]

    with get_cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def get_by_id(product_id):
    with get_cursor() as cur:
        cur.execute(
            "SELECT id, name, price, stock FROM products WHERE id = %s", (product_id,)
        )
        return cur.fetchone()  # None when there is no such row


def create(name, price, stock):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "INSERT INTO products (name, price, stock) VALUES (%s, %s, %s) "
            "RETURNING id, name, price, stock",
            (name, price, stock),
        )
        return cur.fetchone()


def update(product_id, fields):
    """fields: dict with any of name / price / stock. Returns the updated row or None."""

    allowed = ("name", "price", "stock")
    # column names come from OUR whitelist
    columns = [c for c in fields if c in allowed]
    set_clause = ", ".join(f"{c} = %s" for c in columns)
    params = [fields[c] for c in columns] + [product_id]

    with get_cursor(commit=True) as cur:
        cur.execute(
            f"UPDATE products SET {set_clause} WHERE id = %s RETURNING id, name, price, stock",
            params,
        )
        return cur.fetchone()


def delete(product_id):
    """Returns True if a row was deleted."""

    with get_cursor(commit=True) as cur:
        cur.execute("DELETE FROM products WHERE id = %s", (product_id,))
        return cur.rowcount == 1
