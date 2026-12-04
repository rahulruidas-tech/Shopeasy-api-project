
from src.router import route
from src.errors import ApiError
from src.models import order

from src.views import (
    order_summary_view,
    order_detail_view,
    item_view
)

from src.validators import (
    require_object,
    require_fields,
    check_int
)


def query_value(request, name):
    value = request.query.get(name)

    if isinstance(value, list):
        return value[0] if value else None

    return value


# GET ALL ORDERS
@route("GET", "/orders")
def list_orders(request):
    status = query_value(request, "status")
    customer_id = query_value(request, "customer_id")

    if status is not None:
        if status not in ("pending", "delivered", "cancelled"):
            raise ApiError(400, "Invalid status filter")

    if customer_id is not None:
        try:
            customer_id = int(customer_id)

            if customer_id <= 0:
                raise ValueError

        except (ValueError, TypeError):
            raise ApiError(400, "Invalid customer_id")

    rows = order.get_all(
        status=status,
        customer_id=customer_id
    )

    return 200, [order_summary_view(row) for row in rows]


# GET SINGLE ORDER
@route("GET", "/orders/<int:order_id>")
def get_order(request, order_id):
    row = order.get_by_id(order_id)

    if row is None:
        raise ApiError(404, "Order not found")

    return 200, order_detail_view(row)


# CREATE ORDER
@route("POST", "/orders")
def create_order(request):
    data = request.body

    require_object(data)
    require_fields(data, "customer_id", "items")

    check_int(
        data["customer_id"],
        "customer_id",
        minimum=1
    )

    items = data["items"]

    if not isinstance(items, list) or not items:
        raise ApiError(422, "Items must be a non-empty list")

    for item in items:
        require_object(item)
        require_fields(item, "product_id", "quantity")

        check_int(
            item["product_id"],
            "product_id",
            minimum=1
        )

        check_int(
            item["quantity"],
            "quantity",
            minimum=1
        )

    try:
        row = order.create(
            customer_id=data["customer_id"],
            items=items
        )

        return 201, order_detail_view(row)

    except order.OrderError as e:
        raise ApiError(e.status, e.message)


# UPDATE ORDER STATUS
@route("PATCH", "/orders/<int:order_id>")
def update_order(request, order_id):
    data = request.body

    require_object(data)
    require_fields(data, "status")
    try:
        row = order.update_status(
            order_id,
            data["status"]
        )

        return 200, order_detail_view(row)

    except order.OrderError as e:
        raise ApiError(e.status, e.message)


# DELETE CANCELLED ORDER
@route("DELETE", "/orders/<int:order_id>")
def delete_order(request, order_id):
    try:
        order.delete(order_id)

        return 204, None

    except order.OrderError as e:
        raise ApiError(e.status, e.message)


# GET ORDER ITEMS
@route("GET", "/orders/<int:order_id>/items")
def list_order_items(request, order_id):
    items = order.get_items(order_id)

    if items is None:
        raise ApiError(404, "Order not found")

    return 200, [item_view(item) for item in items]
