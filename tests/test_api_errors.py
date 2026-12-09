"""Tests for error classification matching the pinned Spond SDK."""

from unittest.mock import MagicMock

import pytest
from aiohttp import ClientResponseError
from spond import AuthenticationError

from custom_components.spond_tracker.api_errors import is_auth_error


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (AuthenticationError("rejected"), True),
        (ValueError("Request failed with status 401: rejected"), True),
        (ValueError("Request failed with status 403: rejected"), True),
        (ValueError("Request failed with status 500: invalid response"), False),
        (ValueError("invalid event data"), False),
        (TimeoutError("timeout"), False),
    ],
)
def test_sdk_error_classification(error, expected):
    assert is_auth_error(error) is expected


@pytest.mark.parametrize(
    ("status", "expected"), [(401, True), (403, True), (429, False), (503, False)]
)
def test_http_status_classification(status, expected):
    error = ClientResponseError(MagicMock(), (), status=status)
    assert is_auth_error(error) is expected
