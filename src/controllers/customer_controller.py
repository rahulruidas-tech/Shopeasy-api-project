
from psycopg2.errors import UniqueViolation, ForeignKeyViolation

from src.router import route
from src.errors import ApiError
from src.models import customer
from src.views import customer_view
from src.validators import (
    require_object,
    require_fields,
    check_text
)


def validate_email(value):
    check_text(value, "email", max_len=150)

    if "@" not in value:
        raise ApiError(422, "Invalid email address")


@route("GET", "/customers")
def list_customers(request):
    city = request.query.get("city")

    if isinstance(city, list):
        city = city[0] if city else None

    rows = customer.get_all(city=city)
    return 200, [customer_view(row) for row in rows]


@route("GET", "/customers/<int:customer_id>")
def get_customer(request, customer_id):
    row = customer.get_by_id(customer_id)

    if row is None:
        raise ApiError(404, "Customer not found")

    return 200, customer_view(row)


@route("POST", "/customers")
def create_customer(request):
    data = request.body

    require_object(data)
    require_fields(data, "name", "email")

    check_text(data["name"], "name")
    validate_email(data["email"])

    city = data.get("city")

    if city is not None:
        check_text(city, "city", max_len=100)

    try:
        row = customer.create(
            name=data["name"],
            email=data["email"],
            city=city
        )
        return 201, customer_view(row)

    except UniqueViolation:
        raise ApiError(409, "Email already exists")


@route("PATCH", "/customers/<int:customer_id>")
def update_customer(request, customer_id):
    data = request.body
    require_object(data)

    if "name" in data:
        check_text(data["name"], "name")

    if "email" in data:
        validate_email(data["email"])

    if "city" in data and data["city"] is not None:
        check_text(data["city"], "city", max_len=100)

    try:
        row = customer.update(customer_id, data)

        if row is None:
            raise ApiError(404, "Customer not found")

        return 200, row

    except UniqueViolation:
        raise ApiError(409, "Email already exists")


@route("DELETE", "/customers/<int:customer_id>")
def delete_customer(request, customer_id):
    try:
        deleted = customer.delete(customer_id)

        if not deleted:
            raise ApiError(404, "Customer not found")

        return 204, None

    except ForeignKeyViolation:
        raise ApiError(
            409,
            "Cannot delete customer with existing orders"
        )
