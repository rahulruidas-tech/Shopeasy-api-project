class ApiError(Exception):
    """Raise this anywhere; server.py turns it into a JSON error response."""

    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message
