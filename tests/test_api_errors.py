"""Tests for error classification from the native HTTP client."""

from unittest.mock import MagicMock

import pytest
from aiohttp import ClientResponseError

from custom_components.spond_tracker.api_errors import is_auth_error
from custom_components.spond_tracker.spond_client import SpondHTTPError


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (SpondHTTPError(401), True),
        (SpondHTTPError(403), True),
        (SpondHTTPError(429), False),
        (SpondHTTPError(503), False),
        (ValueError("Request failed with status 401: rejected"), False),
        (ValueError("Request failed with status 403: rejected"), False),
        (ValueError("Request failed with status 500: invalid response"), False),
        (ValueError("invalid event data"), False),
        (TimeoutError("timeout"), False),
    ],
)
def test_native_error_classification(error, expected):
    assert is_auth_error(error) is expected


@pytest.mark.parametrize(
    ("status", "expected"), [(401, True), (403, True), (429, False), (503, False)]
)
def test_http_status_classification(status, expected):
    error = ClientResponseError(MagicMock(), (), status=status)
    assert is_auth_error(error) is expected
