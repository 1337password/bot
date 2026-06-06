class IntelXInvalidDID(Exception):
    """Raised when a DID is not a valid UUID."""

class IntelXFileNotFound(Exception):
    """Raised when a DID resolves to no records in IntelX."""

class IntelXInsufficientFunds(Exception):
    """Raised when reach the daily limits."""
