"""
CONTROLLER layer for products: reads the request, calls the model, picks the status code.
"""

import src.validators as v
from src.db import ForeignKeyViolation
from src.errors import ApiError
from src.models import product as model
from src.router import route
from src.views import product_view


@route("GET", "/products")
def list_products(request):
    q = request.query
    sort = q.get("sort", "id")

    if sort not in model.SORT_OPTIONS:
        raise ApiError(400, f"sort must be one of: {', '.join(model.SORT_OPTIONS)}")

    rows = model.get_all(
        max_price=v.query_number(q, "max_price"),
        min_price=v.query_number(q, "min_price"),
        in_stock=q.get("in_stock", "").lower() == "true",
        sort=sort,
    )

    return 200, [product_view(r) for r in rows]


@route("GET", "/products/<int:product_id>")
def get_product(request, product_id):
    row = model.get_by_id(product_id)

    if row is None:
        raise ApiError(404, f"Product {product_id} not found")

    return 200, product_view(row)


@route("POST", "/products")
def create_product(request):
    body = v.require_object(request.body)
    v.require_fields(body, "name", "price")
    name = v.check_text(body["name"], "name")
    price = v.check_number(body["price"], "price", minimum=0)
    stock = v.check_int(body.get("stock", 0), "stock", minimum=0)

    return 201, product_view(model.create(name, price, stock))


@route("PATCH", "/products/<int:product_id>")
def update_product(request, product_id):
    body = v.require_object(request.body)
    fields = {k: body[k] for k in ("name", "price", "stock") if k in body}

    if not fields:
        raise ApiError(400, "Send at least one of: name, price, stock")

    if "name" in fields:
        fields["name"] = v.check_text(fields["name"], "name")

    if "price" in fields:
        v.check_number(fields["price"], "price", minimum=0)

    if "stock" in fields:
        v.check_int(fields["stock"], "stock", minimum=0)

    row = model.update(product_id, fields)
    if row is None:
        raise ApiError(404, f"Product {product_id} not found")

    return 200, product_view(row)


@route("DELETE", "/products/<int:product_id>")
def delete_product(request, product_id):
    try:
        deleted = model.delete(product_id)
    except ForeignKeyViolation:
        raise ApiError(409, "Product is part of existing orders and cannot be deleted")

    if not deleted:
        raise ApiError(404, f"Product {product_id} not found")

    return 204, None
