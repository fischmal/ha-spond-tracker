"""Small Spond HTTP client for the endpoints used by this integration.

Request shape follows the pinned spond 1.2.1 client. No response bodies or
tokens are included in exceptions. A borrowed HA session is never closed here.
"""

from collections.abc import Callable
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from typing import cast

import aiohttp


def retry_delay(value: str | None) -> float | None:
    """Parse Retry-After seconds or HTTP date without retaining raw headers."""
    if not value:
        return None
    try:
        if value.isascii() and value.isdecimal():
            delay = float(value)
        else:
            delay = (parsedate_to_datetime(value) - datetime.now(UTC)).total_seconds()
    except ValueError, TypeError, OverflowError:
        return None
    return min(delay, 86400.0) if delay > 0 else None


class SpondHTTPError(ValueError):
    """Sanitized HTTP failure."""

    def __init__(self, status: int, retry_after: str | None = None) -> None:
        self.retry_after = retry_delay(retry_after) if status in (429, 503) else None
        self.status = status
        super().__init__(f"Spond HTTP {status}")


class Spond:
    """Account-scoped authentication with an optionally borrowed session."""

    _API_BASE_URL = "https://api.spond.com/core/v1/"
    _DT_FORMAT = "%Y-%m-%dT00:00:00.000Z"

    def __init__(
        self,
        username: str,
        password: str,
        *,
        session_factory: Callable[[], aiohttp.ClientSession] | None = None,
        token: str | None = None,
    ) -> None:
        self.username = username
        self.password = password
        self.api_url = self._API_BASE_URL
        self.clientsession = (
            session_factory()
            if session_factory is not None
            else aiohttp.ClientSession(cookie_jar=aiohttp.DummyCookieJar())
        )
        self.token = token

    @property
    def auth_headers(self) -> dict[str, str]:
        return {
            "content-type": "application/json",
            "Authorization": f"Bearer {self.token}",
        }

    async def login(self) -> None:
        """Reuse a token, or authenticate with explicit HTTP status checking."""
        if self.token:
            return
        async with self.clientsession.post(
            f"{self.api_url}auth2/login",
            json={"email": self.username, "password": self.password},
            allow_redirects=False,
        ) as response:
            if response.status != 200:
                raise SpondHTTPError(response.status, response.headers.get("Retry-After"))
            try:
                result = await response.json()
            except ValueError, aiohttp.ContentTypeError:
                raise ValueError("Invalid Spond login response") from None
        access = result.get("accessToken") if isinstance(result, dict) else None
        token = access.get("token") if isinstance(access, dict) else None
        if not isinstance(token, str) or not token:
            # A token-less success response does not prove invalid credentials.
            raise ValueError("Spond login response did not contain a token")
        self.token = token

    async def get_events(
        self,
        *,
        min_end: datetime,
        max_end: datetime,
        max_events: int,
        include_scheduled: bool = False,
    ) -> list[dict[str, object]]:
        """Read events; retry exactly once after an explicit expired-token 401."""
        params = {
            "max": str(max_events),
            "scheduled": str(include_scheduled),
            "minEndTimestamp": min_end.strftime(self._DT_FORMAT),
            "maxEndTimestamp": max_end.strftime(self._DT_FORMAT),
        }
        await self.login()
        try:
            return await self._read_events(params)
        except SpondHTTPError as err:
            if err.status != 401:
                raise
            self.token = None
        await self.login()
        return await self._read_events(params)

    async def _read_events(self, params: dict[str, str]) -> list[dict[str, object]]:
        async with self.clientsession.get(
            f"{self.api_url}sponds/",
            headers=self.auth_headers,
            params=params,
            allow_redirects=False,
        ) as response:
            if response.status != 200:
                if response.status in (401, 403):
                    self.token = None
                raise SpondHTTPError(response.status, response.headers.get("Retry-After"))
            try:
                result: object = await response.json()
            except ValueError, aiohttp.ContentTypeError:
                raise ValueError("Invalid Spond event response") from None
        if not isinstance(result, list) or not all(
            isinstance(event, dict) and isinstance(event.get("id"), str) and event["id"]
            for event in result
        ):
            raise ValueError("Invalid Spond event response structure")
        return cast(list[dict[str, object]], result)
