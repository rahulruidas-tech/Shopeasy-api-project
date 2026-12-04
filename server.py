"""
Entry point + HTTP layer. Run with:  python server.py
"""

import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import src.config as config

# Importing a controller module REGISTERS its routes (the @route decorators run on import).
import src.controllers.health_controller  # noqa: F401
import src.controllers.product_controller  # noqa: F401
import src.controllers.customer_controller  # noqa: F401
import src.controllers.order_controller  # noqa: F401
import src.router as router
from src.errors import ApiError
from src.http_utils import Request, read_json_body, send_json

# TODO: import controllers.customer_controller, order_controller, etc...


class Handler(BaseHTTPRequestHandler):
    def _handle(self):
        try:
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            func, url_params = router.dispatch(self.command, path)  # routing
            body = (
                read_json_body(self)
                if self.command in ("POST", "PUT", "PATCH")
                else None
            )
            query = {k: values[0] for k, values in parse_qs(parsed.query).items()}
            request = Request(self.command, path, query, body)
            status, payload = func(request, **url_params)  # controller
        except ApiError as err:
            status, payload = err.status, {"error": err.message}
        except Exception:
            traceback.print_exc()  # full details stay on the server
            status, payload = 500, {"error": "Internal server error"}

        send_json(self, status, payload)  # response
        print(f"{self.command} {self.path} -> {status}")  # request log

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _handle

    def log_message(self, *args):
        pass  # silence the default log; we print our own line above


if __name__ == "__main__":
    print(
        f"ShopEasy API running on http://{config.HOST}:{config.PORT}  (Ctrl+C to stop)"
    )
    ThreadingHTTPServer((config.HOST, config.PORT), Handler).serve_forever()
