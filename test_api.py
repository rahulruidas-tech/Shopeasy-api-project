"""
ShopEasy API test client.

Usage
-----
    python test_api.py                         # interactive menu
    python test_api.py --all                   # run every test group
    python test_api.py --group products errors # run chosen groups
    python test_api.py --list                  # show available groups
    python test_api.py --base-url http://localhost:8000 --all

Exit code is 0 when every check passed and 1 otherwise (handy for automation).
"""

import argparse
import sys
import time

import requests

BASE_URL = "http://localhost:8000"
TIMEOUT = 10
stats = {"passed": 0, "failed": 0, "skipped": 0}


# ----- helpers -----
def call(method, path, **kwargs):
    """
    Send one HTTP request to the API. kwargs go straight to requests (json=, params=, data=...).
    """
    return requests.request(method, BASE_URL + path, timeout=TIMEOUT, **kwargs)


def section(title):
    print(f"\n=== {title} " + "=" * max(3, 60 - len(title)))


def record(ok, label, detail=""):
    stats["passed" if ok else "failed"] += 1
    print(
        ("  PASS  " if ok else "  FAIL  ") + label + ("" if ok else f"   -> {detail}")
    )

    return ok


def expect(label, response, status, predicate=None):
    """
    Check the status code and (optionally) the JSON body with a small function.

    expect("GET /products", r, 200, lambda body: isinstance(body, list))
    """
    if response.status_code != status:
        return record(
            False,
            label,
            f"expected {status}, got {response.status_code}: {response.text[:120]}",
        )

    if predicate is not None:
        try:
            ok = bool(predicate(response.json()))
        except Exception as exc:  # bad JSON, missing key, wrong type...
            return record(False, label, f"body check crashed: {exc!r}")

        if not ok:
            return record(False, label, f"unexpected body: {response.text[:120]}")

    return record(True, label)


def skip(label):
    stats["skipped"] += 1
    print(f"  SKIP  {label}   (not implemented yet)")


def unique(prefix):
    return f"{prefix}-{int(time.time() * 1000)}"


# ----- test groups -----
def test_health():
    section("HEALTH")
    r = call("GET", "/health")
    expect("GET /health -> 200 and database up", r, 200, lambda b: b["status"] == "ok")


def test_products():
    section("PRODUCTS")

    r = call("GET", "/products")
    expect(
        "GET /products -> 200 and a list",
        r,
        200,
        lambda b: isinstance(b, list) and len(b) > 0,
    )

    r = call("GET", "/products", params={"max_price": 100})
    expect(
        "GET /products?max_price=100 -> only cheap items",
        r,
        200,
        lambda b: all(float(p["price"]) <= 100 for p in b),
    )

    r = call("GET", "/products", params={"max_price": "abc"})
    expect("GET /products?max_price=abc -> 400", r, 400)

    r = call("GET", "/products", params={"sort": "-price"})
    expect(
        "GET /products?sort=-price -> descending prices",
        r,
        200,
        lambda b: [float(p["price"]) for p in b]
        == sorted((float(p["price"]) for p in b), reverse=True),
    )

    r = call(
        "POST",
        "/products",
        json={"name": unique("Test Stapler"), "price": 45.0, "stock": 100},
    )

    if not expect("POST /products -> 201 and has id", r, 201, lambda b: "id" in b):
        return

    product_id = r.json()["id"]

    r = call("GET", f"/products/{product_id}")
    expect("GET /products/{id} -> 200", r, 200, lambda b: b["id"] == product_id)

    r = call("PATCH", f"/products/{product_id}", json={"price": 55.5})
    expect(
        "PATCH /products/{id} price -> 200 and changed",
        r,
        200,
        lambda b: float(b["price"]) == 55.5,
    )

    r = call("PATCH", f"/products/{product_id}", json={})
    expect("PATCH /products/{id} empty body -> 400", r, 400)

    r = call("POST", "/products", json={"name": "No price"})
    expect("POST /products missing price -> 400", r, 400)

    r = call("POST", "/products", json={"name": "Bad price", "price": -5})
    expect("POST /products negative price -> 422", r, 422)

    r = call("GET", "/products/999999")
    expect("GET /products/999999 -> 404", r, 404)

    r = call("DELETE", f"/products/{product_id}")
    expect("DELETE /products/{id} -> 204", r, 204)

    r = call("GET", f"/products/{product_id}")
    expect("GET deleted product -> 404", r, 404)

    r = call("DELETE", f"/products/{product_id}")
    expect("DELETE same product again -> 404", r, 404)



def test_customers():
    section("CUSTOMERS")

    data = {
        "name": "Test Customer",
        "email": unique("test") + "@mail.com",
        "city": "Kolkata"
    }

    expect("List customers", call("GET", "/customers"), 200,
           lambda b: isinstance(b, list))

    expect("Filter customers", call("GET", "/customers?city=Kolkata"), 200,
           lambda b: all(c["city"] == "Kolkata" for c in b))

    r = call("POST", "/customers", json=data)
    if not expect("Create customer", r, 201, lambda b: "id" in b):
        return

    path = f"/customers/{r.json()['id']}"

    expect("Get customer", call("GET", path), 200)
    expect("Duplicate email", call("POST", "/customers", json=data), 409)
    expect("Missing email", call("POST", "/customers", json={"name": "Test"}), 400)
    expect("Invalid email", call("POST", "/customers",
           json={"name": "Test", "email": "invalid"}), 422)
    expect("Update customer", call("PATCH", path, json={"city": "Delhi"}), 200,
           lambda b: b["city"] == "Delhi")
    expect("Unknown customer", call("GET", "/customers/999999"), 404)
    expect("Delete customer", call("DELETE", path), 204)
    expect("Get deleted customer", call("GET", path), 404)


def test_orders():
    section("ORDERS")

    expect("List orders", call("GET", "/orders"), 200)
    expect("Filter pending orders", call("GET", "/orders?status=pending"), 200,
           lambda b: all(o["status"] == "pending" for o in b))
    expect("Invalid customer filter", call("GET", "/orders?customer_id=abc"), 400)
    expect("Invalid status filter", call("GET", "/orders?status=invalid"), 400)
    expect("Unknown order", call("GET", "/orders/999999"), 404)

    r = call("POST", "/customers", json={
        "name": "Order Test", "email": unique("order") + "@mail.com"
    })
    if not expect("Create test customer", r, 201):
        return
    cid = r.json()["id"]

    r = call("POST", "/products", json={
        "name": unique("Test Product"), "price": 100, "stock": 20
    })
    if not expect("Create test product", r, 201):
        call("DELETE", f"/customers/{cid}")
        return
    pid = r.json()["id"]

    product_path = f"/products/{pid}"

    def stock():
        r = call("GET", product_path)
        r.raise_for_status()
        return r.json()["stock"]

    def place_order(quantity, customer=cid, product=pid):
        return call("POST", "/orders", json={
            "customer_id": customer,
            "items": [{"product_id": product, "quantity": quantity}]
        })

    expect("Empty items", call("POST", "/orders",
           json={"customer_id": cid, "items": []}), 422)
    expect("Unknown customer", place_order(1, customer=999999), 404)
    expect("Unknown product", place_order(1, product=999999), 404)
    expect("Invalid quantity", place_order(0), 422)
    expect("Insufficient stock", place_order(21), 409)
    record(stock() == 20, "Stock unchanged after rejection")

    r = place_order(5)
    if not expect("Create order", r, 201,
                  lambda b: b["status"] == "pending"):
        call("DELETE", product_path)
        call("DELETE", f"/customers/{cid}")
        return

    oid = r.json()["id"]
    path = f"/orders/{oid}"

    record(stock() == 15, "Stock reduced correctly")
    expect("Get order details", call("GET", path), 200,
           lambda b: float(b["total"]) == 500)
    expect("Filter customer orders", call("GET", f"/orders?customer_id={cid}"),
           200, lambda b: any(o["id"] == oid for o in b))
    expect("Delete customer with orders", call("DELETE", f"/customers/{cid}"), 409)
    expect("Delete pending order", call("DELETE", path), 409)
    expect("Invalid order status", call("PATCH", path,
           json={"status": "invalid"}), 422)
    expect("Cancel order", call("PATCH", path,
           json={"status": "cancelled"}), 200,
           lambda b: b["status"] == "cancelled")

    record(stock() == 20, "Stock restored correctly")

    expect("Invalid status transition", call("PATCH", path,
           json={"status": "delivered"}), 409)
    expect("Delete cancelled order", call("DELETE", path), 204)
    expect("Get deleted order", call("GET", path), 404)
    expect("Cleanup product", call("DELETE", product_path), 204)
    expect("Cleanup customer", call("DELETE", f"/customers/{cid}"), 204)


def test_order_items():
    section("ORDER ITEMS")

    r = call("GET", "/orders")
    if not expect("Get orders", r, 200, lambda b: len(b) > 0):
        return

    oid = r.json()[0]["id"]
    r = call("GET", f"/orders/{oid}/items")

    if not expect("Get order items", r, 200, lambda b: isinstance(b, list)):
        return

    items = r.json()

    record(len(items) > 0, "Order contains items")
    record(all(float(i["line_total"]) ==
               float(i["price"]) * i["quantity"]
               for i in items), "Correct line totals")

    expect("Correct order total", call("GET", f"/orders/{oid}"), 200,
           lambda b: float(b["total"]) ==
           sum(float(i["line_total"]) for i in items))

    expect("Unknown order items", call("GET", "/orders/999999/items"), 404)


def test_errors():
    section("GENERAL ERROR HANDLING")
    r = call("GET", "/does-not-exist")
    expect("GET unknown route -> 404 with JSON error", r, 404, lambda b: "error" in b)

    r = call("DELETE", "/products")
    expect("DELETE /products (no id) -> 405", r, 405)

    r = call(
        "POST",
        "/products",
        data="{not json",
        headers={"Content-Type": "application/json"},
    )
    expect("POST invalid JSON -> 400", r, 400)

    r = call("POST", "/products", json=["a", "list", "not", "an", "object"])
    expect("POST JSON array instead of object -> 400", r, 400)


GROUPS = {
    "health": test_health,
    "products": test_products,
    "customers": test_customers,
    "orders": test_orders,
    "items": test_order_items,
    "errors": test_errors,
}


# ----- runner -----
def run_groups(names):
    stats.update(passed=0, failed=0, skipped=0)
    try:
        for name in names:
            GROUPS[name]()
    except requests.exceptions.ConnectionError:
        print(f"\nCannot reach the API at {BASE_URL}. Is `python server.py` running?")
        return False

    print("\n" + "-" * 64)
    print(
        f"RESULT: {stats['passed']} passed, {stats['failed']} failed, {stats['skipped']} skipped"
    )

    return stats["failed"] == 0


def menu():
    names = list(GROUPS)

    while True:
        print("\nShopEasy API tester   (target: " + BASE_URL + ")")

        for i, name in enumerate(names, start=1):
            print(f"  {i}. {name}")

        print("  A. run ALL        Q. quit")
        choice = input("Choose: ").strip().lower()

        if choice == "q":
            return

        if choice == "a":
            run_groups(names)
        elif choice.isdigit() and 1 <= int(choice) <= len(names):
            run_groups([names[int(choice) - 1]])
        else:
            print("Please type a number from the list, A, or Q.")


def main():
    global BASE_URL

    parser = argparse.ArgumentParser(description="Test every ShopEasy API endpoint.")

    parser.add_argument(
        "--base-url",
        default=BASE_URL,
        help="API address (default: %(default)s)",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="run every test group",
    )
    parser.add_argument(
        "--group",
        nargs="+",
        choices=list(GROUPS),
        metavar="GROUP",
        help="run only these groups: " + ", ".join(GROUPS),
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="list the available groups and exit",
    )

    args = parser.parse_args()
    BASE_URL = args.base_url.rstrip("/")

    if args.list:
        print("\n".join(GROUPS))
        return 0

    if args.all or args.group:
        return 0 if run_groups(list(GROUPS) if args.all else args.group) else 1

    menu()
    return 0


if __name__ == "__main__":
    sys.exit(main())
