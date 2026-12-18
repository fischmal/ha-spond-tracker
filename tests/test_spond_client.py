"""Exercise the actual HTTP client against a local synthetic Spond endpoint."""

from datetime import UTC, datetime

import pytest
from aiohttp import ClientSession, web
from aiohttp.test_utils import TestServer

from custom_components.spond_tracker.api_errors import is_auth_error
from custom_components.spond_tracker.spond_client import Spond, SpondHTTPError

WINDOW = {
    "min_end": datetime(2026, 12, 9, 12, tzinfo=UTC),
    "max_end": datetime(2027, 2, 1, 12, tzinfo=UTC),
    "max_events": 400,
    "include_scheduled": True,
}


@pytest.mark.parametrize(
    ("status", "auth_error"), [(401, True), (403, True), (429, False), (503, False)]
)
async def test_login_http_status_is_classified_without_body(socket_enabled, status, auth_error):
    async def login(request):
        return web.json_response(
            {"private": "do-not-log"}, status=status, headers={"Retry-After": "120"}
        )

    app = web.Application()
    app.router.add_post("/auth2/login", login)
    async with TestServer(app) as server, ClientSession() as session:
        client = Spond("test@example.com", "secret", session_factory=lambda: session)
        client.api_url = str(server.make_url("/"))
        with pytest.raises(SpondHTTPError) as err:
            await client.get_events(**WINDOW)
        assert err.value.status == status
        assert err.value.retry_after == (120 if status in (429, 503) else None)
        assert is_auth_error(err.value) is auth_error
        assert "do-not-log" not in str(err.value)
        assert client.token is None
        assert not session.closed


@pytest.mark.parametrize("body", [{}, {"accessToken": {}}, ["unexpected"]])
async def test_tokenless_login_is_not_classified_as_invalid_credentials(socket_enabled, body):
    async def login(request):
        return web.json_response(body)

    app = web.Application()
    app.router.add_post("/auth2/login", login)
    async with TestServer(app) as server, ClientSession() as session:
        client = Spond("test@example.com", "secret", session_factory=lambda: session)
        client.api_url = str(server.make_url("/"))
        with pytest.raises(ValueError) as err:
            await client.login()
        assert not is_auth_error(err.value)
        assert client.token is None


async def test_login_reuse_request_contract_and_single_expired_token_retry(socket_enabled):
    logins = []
    requests = []

    async def login(request):
        logins.append(await request.json())
        return web.json_response({"accessToken": {"token": f"token-{len(logins)}"}})

    async def events(request):
        requests.append((request.headers["Authorization"], dict(request.query)))
        if len(requests) == 2:
            return web.json_response({"private": "expired"}, status=401)
        return web.json_response([{"id": "event"}])

    app = web.Application()
    app.router.add_post("/auth2/login", login)
    app.router.add_get("/sponds/", events)
    async with TestServer(app) as server, ClientSession() as session:
        client = Spond("test@example.com", "secret", session_factory=lambda: session)
        client.api_url = str(server.make_url("/"))
        assert await client.get_events(**WINDOW) == [{"id": "event"}]
        assert await client.get_events(**WINDOW) == [{"id": "event"}]
        assert await client.get_events(**WINDOW) == [{"id": "event"}]
        assert len(logins) == 2
        assert logins[0] == {"email": "test@example.com", "password": "secret"}
        assert [r[0] for r in requests] == [
            "Bearer token-1",
            "Bearer token-1",
            "Bearer token-2",
            "Bearer token-2",
        ]
        assert requests[0][1] == {
            "max": "400",
            "scheduled": "True",
            "minEndTimestamp": "2026-12-09T00:00:00.000Z",
            "maxEndTimestamp": "2027-02-01T00:00:00.000Z",
        }
        assert not session.closed


async def test_repeated_401_stops_after_one_retry(socket_enabled):
    logins = 0
    reads = 0

    async def login(request):
        nonlocal logins
        logins += 1
        return web.json_response({"accessToken": {"token": "token"}})

    async def events(request):
        nonlocal reads
        reads += 1
        return web.Response(status=401)

    app = web.Application()
    app.router.add_post("/auth2/login", login)
    app.router.add_get("/sponds/", events)
    async with TestServer(app) as server, ClientSession() as session:
        client = Spond("test@example.com", "secret", session_factory=lambda: session)
        client.api_url = str(server.make_url("/"))
        with pytest.raises(SpondHTTPError, match="401"):
            await client.get_events(**WINDOW)
        assert (logins, reads) == (2, 2)
        assert client.token is None


@pytest.mark.parametrize("login_response", [True, False])
async def test_invalid_json_is_sanitized(socket_enabled, login_response):
    async def login(request):
        if login_response:
            return web.Response(text="private-body")
        return web.json_response({"accessToken": {"token": "token"}})

    async def events(request):
        return web.Response(text="private-body")

    app = web.Application()
    app.router.add_post("/auth2/login", login)
    app.router.add_get("/sponds/", events)
    async with TestServer(app) as server, ClientSession() as session:
        client = Spond("test@example.com", "secret", session_factory=lambda: session)
        client.api_url = str(server.make_url("/"))
        with pytest.raises(ValueError, match="Invalid Spond") as err:
            await client.get_events(**WINDOW)
        assert "private-body" not in str(err.value)


async def test_standalone_discovery_owns_its_session():
    client = Spond("test@example.com", "secret")
    assert not client.clientsession.closed
    await client.clientsession.close()
    assert client.clientsession.closed


@pytest.mark.parametrize("body", [None, {}, [None], [{}], [{"id": 123}], [{"id": ""}]])
async def test_invalid_event_response_structure_is_rejected(socket_enabled, body):
    async def events(request):
        return web.json_response(body)

    app = web.Application()
    app.router.add_get("/sponds/", events)
    async with TestServer(app) as server, ClientSession() as session:
        client = Spond("test@example.com", "secret", session_factory=lambda: session, token="token")
        client.api_url = str(server.make_url("/"))
        with pytest.raises(ValueError, match="Invalid Spond event response structure"):
            await client.get_events(**WINDOW)


@pytest.mark.parametrize(
    ("header", "delay"),
    [
        (None, None),
        ("junk", None),
        ("0", None),
        ("60", 60),
        ("999999", 86400),
        ("Sun, 06 Nov 1994 08:49:37 GMT", None),
        ("Tue, 01 Jan 2097 00:00:00 GMT", 86400),
    ],
)
def test_retry_delay(header, delay):
    assert SpondHTTPError(429, header).retry_after == delay
    assert SpondHTTPError(503, header).retry_after == delay
    assert SpondHTTPError(401, header).retry_after is None
