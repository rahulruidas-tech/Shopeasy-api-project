"""
Route table: (HTTP method, URL pattern) -> function.

    @route("GET", "/products/<int:product_id>")
    def detail(request, product_id): ...

The <int:name> syntax is the same idea as Django's path converters.
"""

import re

from src.errors import ApiError

_ROUTES = []  # list of (method, compiled_regex, function)


def route(method, pattern):
    regex = re.compile("^" + re.sub(r"<int:(\w+)>", r"(?P<\1>\\d+)", pattern) + "$")

    def decorator(func):
        _ROUTES.append((method, regex, func))
        return func

    return decorator


def dispatch(method, path):
    """
    Return (function, url_params). 404 = no such URL, 405 = URL exists but not for this method.
    """
    url_exists = False
    for route_method, regex, func in _ROUTES:
        match = regex.match(path)
        if match:
            url_exists = True
            if route_method == method:
                return func, {k: int(v) for k, v in match.groupdict().items()}

    if url_exists:
        raise ApiError(405, f"Method {method} not allowed on {path}")

    raise ApiError(404, "Route not found")
