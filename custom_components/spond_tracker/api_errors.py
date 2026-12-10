"""Classify failures from the pinned Spond client without exposing response bodies."""

from aiohttp import ClientResponseError
from spond import AuthenticationError

from .spond_client import SpondHTTPError


def is_auth_error(error: Exception) -> bool:
    """Recognize documented authentication errors and explicit HTTP statuses."""
    if isinstance(error, AuthenticationError):
        return True
    if isinstance(error, (ClientResponseError, SpondHTTPError)):
        return error.status in (401, 403)
    # spond 1.2.1 raises ValueError with this exact prefix in get_events().
    # Never search the untrusted response body for words such as "invalid".
    return isinstance(error, ValueError) and str(error).startswith(
        ("Request failed with status 401:", "Request failed with status 403:")
    )
