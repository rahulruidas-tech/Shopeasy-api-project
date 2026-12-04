"""
Small helpers for the HTTP layer: Request object, reading and sending JSON.
"""

import json
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

from src.errors import ApiError

MAX_BODY_BYTES = 1_000_000


@dataclass
class Request:
    method: str
    path: str
    query: dict  # {"max_price": "100"}  (values are always strings)
    body: object = None  # parsed JSON (dict, list, ...) or None


def json_default(value):
    """
    json.dumps cannot handle Decimal or dates, so we convert them (see the JSON chapter).
    """

    if isinstance(value, Decimal):
        return str(value)  # money as a string: "799.00"

    if isinstance(value, (date, datetime)):
        return value.isoformat()  # "2026-03-15"

    raise TypeError(f"Cannot serialize {type(value).__name__}")


def read_json_body(handler):
    try:
        length = int(handler.headers.get("Content-Length") or 0)
    except ValueError:
        raise ApiError(400, "Invalid Content-Length header")

    if length == 0:
        return None

    if length > MAX_BODY_BYTES:
        raise ApiError(413, "Request body too large")

    raw = handler.rfile.read(length)

    try:
        return json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ApiError(400, "Invalid JSON")


def send_json(handler, status, payload=None):
    body = (
        b"" if payload is None else json.dumps(payload, default=json_default).encode()
    )

    handler.send_response(status)

    if body:
        handler.send_header("Content-Type", "application/json")

    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()

    if body:
        handler.wfile.write(body)
