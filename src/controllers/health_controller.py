from src.router import route


@route("GET", "/health")
def health(request):
    """TODO: Write a valid health check"""
    return 200, {"status": "ok"}
