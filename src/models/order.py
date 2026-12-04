from src.db import get_cursor

class OrderError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message

def get_all(status=None, customer_id=None):
    query = """
        SELECT o.id, o.customer_id,
               c.name AS customer_name,
               o.order_date, o.status,
               COALESCE(SUM(p.price * oi.quantity), 0) AS total
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.id
        WHERE 1 = 1
    """

    params = []

    if status is not None:
        query += " AND o.status = %s"
        params.append(status)

    if customer_id is not None:
        query += " AND o.customer_id = %s"
        params.append(customer_id)

    query += """
        GROUP BY o.id, c.name
        ORDER BY o.id
    """

    with get_cursor() as cur:
        cur.execute(query, params)
        return cur.fetchall()

def _get_items(cur, order_id):
    cur.execute(
        """
        SELECT oi.id, oi.product_id,
               p.name AS product_name,
               p.price, oi.quantity,
               p.price * oi.quantity AS line_total
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s
        ORDER BY oi.id
        """,
        (order_id,)
    )

    return cur.fetchall()

def get_items(order_id):
    with get_cursor() as cur:
        cur.execute(
            "SELECT id FROM orders WHERE id = %s",
            (order_id,)
        )

        if cur.fetchone() is None:
            return None

        return _get_items(cur, order_id)

def get_by_id(order_id):
    with get_cursor() as cur:
        cur.execute(
            """
            SELECT o.*, c.name AS customer_name,
                   c.email AS customer_email
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            WHERE o.id = %s
            """,
            (order_id,)
        )

        order = cur.fetchone()

        if order is None:
            return None

        order = dict(order)
        order["items"] = _get_items(cur, order_id)

        order["total"] = sum(
            item["line_total"]
            for item in order["items"]
        )

        return order

def create(customer_id, items):
    with get_cursor(commit=True) as cur:

        cur.execute(
            "SELECT id FROM customers WHERE id = %s FOR KEY SHARE",
            (customer_id,)
        )

        if cur.fetchone() is None:
            raise OrderError(404, "Customer not found")

        if not items:
            raise OrderError(422, "Items cannot be empty")

        product_ids = set()

        for item in items:
            product_id = item["product_id"]
            quantity = item["quantity"]

            if quantity <= 0:
                raise OrderError(422, "Invalid quantity")

            if product_id in product_ids:
                raise OrderError(422, "Duplicate product")

            product_ids.add(product_id)

        for item in sorted(items, key=lambda x: x["product_id"]):
            product_id = item["product_id"]
            quantity = item["quantity"]

            cur.execute(
                """
                SELECT id, stock
                FROM products
                WHERE id = %s
                FOR UPDATE
                """,
                (product_id,)
            )

            product = cur.fetchone()

            if product is None:
                raise OrderError(404, "Product not found")

            if product["stock"] < quantity:
                raise OrderError(409, "Insufficient stock")

        cur.execute(
            """
            INSERT INTO orders (customer_id, status)
            VALUES (%s, 'pending')
            RETURNING id
            """,
            (customer_id,)
        )

        order_id = cur.fetchone()["id"]

        for item in items:
            cur.execute(
                """
                INSERT INTO order_items
                    (order_id, product_id, quantity)
                VALUES (%s, %s, %s)
                """,
                (
                    order_id,
                    item["product_id"],
                    item["quantity"]
                )
            )

            cur.execute(
                """
                UPDATE products
                SET stock = stock - %s
                WHERE id = %s
                """,
                (
                    item["quantity"],
                    item["product_id"]
                )
            )

    return get_by_id(order_id)

def update_status(order_id, status):
    if status not in ("delivered", "cancelled"):
        raise OrderError(422, "Invalid status")

    with get_cursor(commit=True) as cur:
        cur.execute(
            """
            SELECT id, status
            FROM orders
            WHERE id = %s
            FOR UPDATE
            """,
            (order_id,)
        )

        order = cur.fetchone()

        if order is None:
            raise OrderError(404, "Order not found")

        if order["status"] != "pending":
            raise OrderError(409, "Invalid status transition")

        if status == "cancelled":
            cur.execute(
                """
                SELECT product_id, quantity
                FROM order_items
                WHERE order_id = %s
                ORDER BY product_id
                """,
                (order_id,)
            )

            items = cur.fetchall()

            for item in items:
                cur.execute(
                    """
                    UPDATE products
                    SET stock = stock + %s
                    WHERE id = %s
                    """,
                    (
                        item["quantity"],
                        item["product_id"]
                    )
                )

        cur.execute(
            """
            UPDATE orders
            SET status = %s
            WHERE id = %s
            """,
            (status, order_id)
        )

    return get_by_id(order_id)

def delete(order_id):
    with get_cursor(commit=True) as cur:
        cur.execute(
            """
            SELECT status
            FROM orders
            WHERE id = %s
            FOR UPDATE
            """,
            (order_id,)
        )

        order = cur.fetchone()

        if order is None:
            raise OrderError(404, "Order not found")

        if order["status"] != "cancelled":
            raise OrderError(
                409,
                "Only cancelled orders can be deleted"
            )

        cur.execute(
            "DELETE FROM order_items WHERE order_id = %s",
            (order_id,)
        )

        cur.execute(
            "DELETE FROM orders WHERE id = %s",
            (order_id,)
        )

        return True
