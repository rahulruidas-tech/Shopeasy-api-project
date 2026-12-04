
def product_view(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "price": str(row["price"]),
        "stock": row["stock"]
    }


def customer_view(row):
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "city": row["city"],
        "created_at": row["created_at"].isoformat()
    }


def item_view(row):
    return {
        "id": row["id"],
        "product_id": row["product_id"],
        "product_name": row["product_name"],
        "price": str(row["price"]),
        "quantity": row["quantity"],
        "line_total": str(row["line_total"])
    }


def order_summary_view(row):
    return {
        "id": row["id"],
        "customer_id": row["customer_id"],
        "customer_name": row["customer_name"],
        "order_date": row["order_date"].isoformat(),
        "status": row["status"],
        "total": str(row["total"])
    }


def order_detail_view(row):
    return {
        "id": row["id"],
        "customer": {
            "id": row["customer_id"],
            "name": row["customer_name"],
            "email": row["customer_email"]
        },
        "order_date": row["order_date"].isoformat(),
        "status": row["status"],
        "items": [
            item_view(item)
            for item in row["items"]
        ],
        "total": str(row["total"])
    }
