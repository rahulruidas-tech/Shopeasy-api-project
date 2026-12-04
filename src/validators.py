"""
Input checks. Convention used by the whole API:
400 = malformed request (bad JSON, missing field, bad query parameter)
422 = well-formed but the VALUE is not acceptable (negative price, bad email...)
"""

from src.errors import ApiError


def require_object(body):
    if not isinstance(body, dict):
        raise ApiError(400, "Request body must be a JSON object")

    return body


def require_fields(body, *names):
    missing = [n for n in names if n not in body]
    if missing:
        raise ApiError(400, f"Missing required field(s): {', '.join(missing)}")


def check_text(value, field, max_len=120):
    if not isinstance(value, str) or not value.strip():
        raise ApiError(422, f"{field} must be a non-empty string")

    if len(value) > max_len:
        raise ApiError(422, f"{field} must be at most {max_len} characters")

    return value.strip()


def check_number(value, field, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ApiError(422, f"{field} must be a number")

    if value < minimum:
        raise ApiError(422, f"{field} must be at least {minimum}")

    return value


def check_int(value, field, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ApiError(422, f"{field} must be a whole number")

    if value < minimum:
        raise ApiError(422, f"{field} must be at least {minimum}")

    return value


def query_number(query, name):
    """Optional numeric query parameter; a bad value is a 400."""

    raw = query.get(name)
    if raw is None:
        return None

    try:
        return float(raw)
    except ValueError:
        raise ApiError(400, f"{name} must be a number")
