"""Domain-level errors translated into stable HTTP error responses."""

class WalletError(Exception):
    """An expected wallet failure with its public HTTP representation.

    Args:
        status_code: HTTP status code for the API response.
        code: Stable machine-readable error identifier.
        message: Safe human-readable explanation.
    """

    def __init__(self, *, status_code: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
