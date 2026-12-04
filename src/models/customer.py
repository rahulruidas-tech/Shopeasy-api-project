
from src.db import get_cursor


def get_all(city=None):
    query = "SELECT * FROM customers"
    params = []

    if city:
        query += " WHERE LOWER(city) = LOWER(%s)"
        params.append(city)

    query += " ORDER BY id"

    with get_cursor() as cur:
        cur.execute(query, params)
        return cur.fetchall()


def get_by_id(customer_id):
    with get_cursor() as cur:
        cur.execute(
            "SELECT * FROM customers WHERE id = %s",
            (customer_id,)
        )
        return cur.fetchone()


def create(name, email, city=None):
    with get_cursor(commit=True) as cur:
        cur.execute(
            """
            INSERT INTO customers (name, email, city)
            VALUES (%s, %s, %s)
            RETURNING *
            """,
            (name, email, city)
        )
        return cur.fetchone()


def update(customer_id, data):
    allowed_fields = ("name", "email", "city")
    fields = []
    values = []

    for field in allowed_fields:
        if field in data:
            fields.append(f"{field} = %s")
            values.append(data[field])

    if not fields:
        return get_by_id(customer_id)

    values.append(customer_id)

    query = (
        "UPDATE customers SET "
        + ", ".join(fields)
        + " WHERE id = %s RETURNING *"
    )

    with get_cursor(commit=True) as cur:
        cur.execute(query, values)
        return cur.fetchone()


def delete(customer_id):
    with get_cursor(commit=True) as cur:
        cur.execute(
            "DELETE FROM customers WHERE id = %s",
            (customer_id,)
        )
        return cur.rowcount > 0
