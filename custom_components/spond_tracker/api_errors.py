"""Classify explicit authentication failures without exposing response bodies."""

from aiohttp import ClientResponseError

from .spond_client import SpondHTTPError


def is_auth_error(error: Exception) -> bool:
    """Only explicit HTTP authentication statuses require reauthentication."""
    return isinstance(error, (ClientResponseError, SpondHTTPError)) and error.status in (401, 403)
