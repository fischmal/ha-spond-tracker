"""Smoke tests for SpondDataUpdateCoordinator."""

import asyncio
import logging
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.exceptions import ConfigEntryAuthFailed, HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.update_coordinator import UpdateFailed
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.spond_tracker.const import (
    CONF_ACCOUNTS,
    CONF_EVENT_WINDOW_DAYS,
    CONF_INCLUDE_UNINVITED,
    CONF_MEMBERS,
    CONF_NIGHT_END,
    CONF_NIGHT_POLL_INTERVAL,
    CONF_NIGHT_START,
    CONF_PASSWORD,
    CONF_UNINVITED_HORIZON_DAYS,
    CONF_USERNAME,
    DOMAIN,
)
from custom_components.spond_tracker.coordinator import (
    MAX_EVENTS,
    CoordinatorData,
    SpondDataUpdateCoordinator,
)
from custom_components.spond_tracker.spond_client import SpondHTTPError

MOCK_MEMBERS = [{"canonical": "alice", "display_name": "Alice Smith"}]
MOCK_ACCOUNTS = [{CONF_USERNAME: "user@example.com", CONF_PASSWORD: "secret"}]

NOW = datetime.now(UTC)
TOMORROW = NOW + timedelta(days=1)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


def _make_entry(hass, options=None):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_ACCOUNTS: MOCK_ACCOUNTS, CONF_MEMBERS: MOCK_MEMBERS},
        options=options or {},
    )
    entry.add_to_hass(hass)
    return entry


def _mock_spond_instance(events=None, error=None):
    instance = MagicMock()
    if error:
        instance.get_events = AsyncMock(side_effect=error)
    else:
        instance.get_events = AsyncMock(return_value=events or [])
    instance.clientsession = AsyncMock()
    return instance


async def _do_refresh(coord):
    with patch.object(coord, "_load_strings", new=AsyncMock()):
        await coord.async_refresh()


# ── happy path ────────────────────────────────────────────────────────────────


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_poll_returns_coordinator_data(mock_spond_cls, hass):
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert isinstance(coord.data, CoordinatorData)
    assert coord.last_update_success is True


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_poll_populates_members_dict(mock_spond_cls, hass):
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert "alice" in coord.data.events
    assert "alice" in coord.data.tasks


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_poll_records_timestamp(mock_spond_cls, hass):
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    before = datetime.now(UTC)
    await _do_refresh(coord)
    assert coord.data.polled_at >= before


# ── authentication failure ────────────────────────────────────────────────────


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_auth_failure_raises_config_entry_auth_failed(mock_spond_cls, hass):
    mock_spond_cls.return_value = _mock_spond_instance(error=SpondHTTPError(401))
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    coord.strings = {}
    with patch.object(coord, "_load_strings", new=AsyncMock()):
        for _ in range(2):
            with pytest.raises(UpdateFailed) as error:
                await coord._async_update_data()
            assert error.value.translation_domain == DOMAIN
            assert error.value.translation_key == "snapshot_unavailable"
        with pytest.raises(ConfigEntryAuthFailed) as error:
            await coord._async_update_data()
        assert error.value.translation_domain == DOMAIN
        assert error.value.translation_key == "auth_failed"


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_forbidden_also_raises_config_entry_auth_failed(mock_spond_cls, hass):
    mock_spond_cls.return_value = _mock_spond_instance(error=SpondHTTPError(403))
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    coord.strings = {}
    with patch.object(coord, "_load_strings", new=AsyncMock()):
        for _ in range(2):
            with pytest.raises(UpdateFailed):
                await coord._async_update_data()
        with pytest.raises(ConfigEntryAuthFailed):
            await coord._async_update_data()


# ── connection failure ────────────────────────────────────────────────────────


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_connection_error_sets_unavailable(mock_spond_cls, hass):
    mock_spond_cls.return_value = _mock_spond_instance(error=Exception("connection timeout"))
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert coord.last_update_success is False


# ── log-when-unavailable ─────────────────────────────────────────────────────


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_reports_once_on_first_unavailable(mock_spond_cls, hass, caplog):
    mock_spond_cls.return_value = _mock_spond_instance(error=Exception("connection timeout"))
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    with caplog.at_level(logging.WARNING, logger="custom_components.spond_tracker.coordinator"):
        await _do_refresh(coord)
        await _do_refresh(coord)
    reports = [
        r
        for r in caplog.records
        if r.name.endswith("spond_tracker.coordinator") and r.levelno >= logging.WARNING
    ]
    assert len(reports) == 1
    assert reports[0].levelno == logging.ERROR


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_logs_recovery_after_unavailable(mock_spond_cls, hass, caplog):
    # First poll fails
    mock_spond_cls.return_value = _mock_spond_instance(error=Exception("connection timeout"))
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert coord.last_update_success is False

    # Second poll succeeds → should log recovery at INFO
    mock_spond_cls.return_value = _mock_spond_instance()
    with caplog.at_level(logging.INFO, logger="custom_components.spond_tracker.coordinator"):
        await _do_refresh(coord)
        await _do_refresh(coord)
    reports = [
        r
        for r in caplog.records
        if r.name.endswith("spond_tracker.coordinator") and r.levelno == logging.INFO
    ]
    assert len(reports) == 1
    assert "recovered" in reports[0].message
    assert coord.last_update_success is True


# ── uninvited events ─────────────────────────────────────────────────────────


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_uninvited_events_are_not_requested_by_default(mock_spond_cls, hass):
    """The Spond library filters them out unless asked, and that stays the default."""
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert instance.get_events.await_args.kwargs["include_scheduled"] is False


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_option_switches_uninvited_events_on(mock_spond_cls, hass):
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    entry = _make_entry(hass, options={CONF_INCLUDE_UNINVITED: True})
    coord = SpondDataUpdateCoordinator(hass, entry)
    await _do_refresh(coord)
    assert instance.get_events.await_args.kwargs["include_scheduled"] is True


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_event_ceiling_leaves_room_for_uninvited_events(mock_spond_cls, hass):
    """One account already returns ~170 events over 60 days with them included."""
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert instance.get_events.await_args.kwargs["max_events"] >= 400


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_hitting_the_ceiling_is_logged(mock_spond_cls, hass, caplog):
    """Silent truncation is exactly how the missing events went unnoticed."""
    instance = _mock_spond_instance(events=[{"id": f"e{i}"} for i in range(MAX_EVENTS)])
    mock_spond_cls.return_value = instance
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    with caplog.at_level(logging.WARNING):
        await _do_refresh(coord)
    assert "ceiling" in caplog.text


# ── split fetch: confirmed window vs uninvited horizon ───────────────────────


def _window_days(call) -> int:
    """Days between min_end and max_end of one get_events call."""
    kw = call.kwargs
    return round((kw["max_end"] - kw["min_end"]).total_seconds() / 86400)


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_option_off_makes_a_single_request(mock_spond_cls, hass):
    """With uninvited events off nothing about the request should change."""
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert instance.get_events.await_count == 1
    call = instance.get_events.await_args_list[0]
    assert call.kwargs["include_scheduled"] is False
    assert _window_days(call) == 60


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_option_on_splits_into_two_requests(mock_spond_cls, hass):
    """Confirmed events keep the full window; only uninvited ones are cut short."""
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    entry = _make_entry(hass, options={CONF_INCLUDE_UNINVITED: True})
    coord = SpondDataUpdateCoordinator(hass, entry)
    await _do_refresh(coord)
    assert instance.get_events.await_count == 2
    confirmed, uninvited = instance.get_events.await_args_list
    assert confirmed.kwargs["include_scheduled"] is False
    assert _window_days(confirmed) == 60
    assert uninvited.kwargs["include_scheduled"] is True
    assert _window_days(uninvited) == 14


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_both_windows_are_configurable(mock_spond_cls, hass):
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    entry = _make_entry(
        hass,
        options={
            CONF_INCLUDE_UNINVITED: True,
            CONF_EVENT_WINDOW_DAYS: 90,
            CONF_UNINVITED_HORIZON_DAYS: 21,
        },
    )
    coord = SpondDataUpdateCoordinator(hass, entry)
    await _do_refresh(coord)
    confirmed, uninvited = instance.get_events.await_args_list
    assert _window_days(confirmed) == 90
    assert _window_days(uninvited) == 21


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_uninvited_horizon_is_clamped_to_the_window(mock_spond_cls, hass):
    """Provisional events on dates with no confirmed events would make no sense."""
    instance = _mock_spond_instance()
    mock_spond_cls.return_value = instance
    entry = _make_entry(
        hass,
        options={
            CONF_INCLUDE_UNINVITED: True,
            CONF_EVENT_WINDOW_DAYS: 7,
            CONF_UNINVITED_HORIZON_DAYS: 30,
        },
    )
    coord = SpondDataUpdateCoordinator(hass, entry)
    await _do_refresh(coord)
    confirmed, uninvited = instance.get_events.await_args_list
    assert _window_days(confirmed) == 7
    assert _window_days(uninvited) == 7


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_event_present_in_both_fetches_is_not_duplicated(mock_spond_cls, hass):
    """The two windows overlap by design, so the same event arrives twice."""
    event = {
        "id": "e1",
        "heading": "Practice",
        "startTimestamp": NOW.isoformat().replace("+00:00", "Z"),
        "endTimestamp": TOMORROW.isoformat().replace("+00:00", "Z"),
        "cancelled": False,
        "behalfOfIds": ["m1"],
        "recipients": {"group": {"members": [{"id": "m1", "firstName": "Alice"}]}},
        "responses": {"acceptedIds": ["m1"]},
        "tasks": {},
    }
    instance = _mock_spond_instance(events=[event])
    mock_spond_cls.return_value = instance
    entry = _make_entry(hass, options={CONF_INCLUDE_UNINVITED: True})
    coord = SpondDataUpdateCoordinator(hass, entry)
    await _do_refresh(coord)
    assert instance.get_events.await_count == 2
    assert len(coord.data.events["alice"]) == 1


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_ceiling_warning_names_the_fetch_that_hit_it(mock_spond_cls, hass, caplog):
    """Both requests have their own ceiling, so the log has to say which one."""
    instance = _mock_spond_instance(events=[{"id": f"e{i}"} for i in range(MAX_EVENTS)])
    mock_spond_cls.return_value = instance
    entry = _make_entry(hass, options={CONF_INCLUDE_UNINVITED: True})
    coord = SpondDataUpdateCoordinator(hass, entry)
    with caplog.at_level(logging.WARNING):
        await _do_refresh(coord)
    assert "confirmed fetch" in caplog.text
    assert "uninvited fetch" in caplog.text


# ── day/night polling ────────────────────────────────────────────────────────


# Quiet hours are evaluated in the instance's local time, and the test harness
# defaults to US/Pacific — so every test here pins the zone explicitly.
NIGHT_OPTIONS = {
    CONF_NIGHT_POLL_INTERVAL: 180,
    CONF_NIGHT_START: "23:00:00",
    CONF_NIGHT_END: "06:00:00",
}


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
@pytest.mark.freeze_time("2026-06-15 12:00:00+02:00")
async def test_daytime_keeps_the_normal_interval(mock_spond_cls, hass):
    await hass.config.async_set_time_zone("Europe/Oslo")
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass, options=NIGHT_OPTIONS))
    await _do_refresh(coord)
    assert coord.update_interval == timedelta(minutes=30)


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
@pytest.mark.freeze_time("2026-06-15 01:00:00+02:00")
async def test_night_stretches_the_interval(mock_spond_cls, hass):
    await hass.config.async_set_time_zone("Europe/Oslo")
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass, options=NIGHT_OPTIONS))
    await _do_refresh(coord)
    assert coord.update_interval == timedelta(minutes=180)


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
@pytest.mark.freeze_time("2026-06-15 04:30:00+02:00")
async def test_last_night_poll_lands_when_the_window_closes(mock_spond_cls, hass):
    """90 minutes to 06:00, not a full 180 that would overshoot to 07:30."""
    await hass.config.async_set_time_zone("Europe/Oslo")
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass, options=NIGHT_OPTIONS))
    await _do_refresh(coord)
    assert coord.update_interval == timedelta(minutes=90)


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
@pytest.mark.freeze_time("2026-06-15 03:00:00+02:00")
async def test_night_polling_is_off_by_default(mock_spond_cls, hass):
    """Existing installs must keep polling exactly as they did."""
    await hass.config.async_set_time_zone("Europe/Oslo")
    mock_spond_cls.return_value = _mock_spond_instance()
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    await _do_refresh(coord)
    assert coord.update_interval == timedelta(minutes=30)


def _practice_event():
    return {
        "id": "practice-1",
        "heading": "Practice",
        "startTimestamp": NOW.isoformat(),
        "endTimestamp": TOMORROW.isoformat(),
        "cancelled": False,
        "behalfOfIds": ["m1"],
        "recipients": {"group": {"members": [{"id": "m1", "firstName": "Alice"}]}},
        "responses": {"acceptedIds": ["m1"]},
        "tasks": {},
    }


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_partial_account_failure_preserves_last_complete_snapshot(mock_spond_cls, hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_ACCOUNTS: [
                *MOCK_ACCOUNTS,
                {CONF_USERNAME: "other@example.com", CONF_PASSWORD: "other-secret"},
            ],
            CONF_MEMBERS: MOCK_MEMBERS,
        },
        options={},
    )
    entry.add_to_hass(hass)
    coord = SpondDataUpdateCoordinator(hass, entry)
    mock_spond_cls.side_effect = [
        _mock_spond_instance(events=[_practice_event()]),
        _mock_spond_instance(),
    ]
    await _do_refresh(coord)
    previous = coord.data
    assert len(previous.events["alice"]) == 1
    fingerprints = dict(coord._previous_fingerprints)
    removed = []
    hass.bus.async_listen("spond_event_removed", removed.append)
    mock_spond_cls.side_effect = [
        _mock_spond_instance(),
        _mock_spond_instance(error=TimeoutError("timeout")),
    ]
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert not coord.last_update_success
    assert coord.data is previous
    assert coord._previous_fingerprints == fingerprints
    assert not removed
    mock_spond_cls.side_effect = [
        _mock_spond_instance(),
        _mock_spond_instance(),
    ]
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert coord.last_update_success
    assert coord.data.events["alice"] == []
    assert len(removed) == 1


@pytest.mark.parametrize("response", [None, {"error": "invalid"}, ["bad"], [{}]])
@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_malformed_snapshot_is_rejected(mock_spond_cls, hass, response):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    previous = coord.data
    mock_spond_cls.return_value.get_events.return_value = response
    await _do_refresh(coord)
    assert not coord.last_update_success
    assert coord.data is previous


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_second_fetch_failure_preserves_complete_snapshot(mock_spond_cls, hass):
    entry = _make_entry(hass, options={CONF_INCLUDE_UNINVITED: True})
    coord = SpondDataUpdateCoordinator(hass, entry)
    instance = _mock_spond_instance(events=[_practice_event()])
    mock_spond_cls.return_value = instance
    await _do_refresh(coord)
    previous = coord.data
    instance.get_events.side_effect = [[], TimeoutError("timeout")]
    await _do_refresh(coord)
    assert not coord.last_update_success
    assert coord.data is previous


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_empty_snapshot_followed_by_event_fires_added(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance()
    await _do_refresh(coord)
    added = []
    hass.bus.async_listen("spond_event_added", added.append)
    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert len(added) == 1
    assert added[0].data["uid"] == "practice-1"


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_truncated_snapshot_does_not_replace_data(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    previous = coord.data
    mock_spond_cls.return_value = _mock_spond_instance(
        events=[{"id": f"e{i}"} for i in range(MAX_EVENTS)]
    )
    await _do_refresh(coord)
    assert not coord.last_update_success
    assert coord.data is previous


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_poll_logs_do_not_include_credentials_or_response_body(mock_spond_cls, hass, caplog):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance(
        error=ValueError("Request failed with status 500: sensitive-response-body")
    )
    await _do_refresh(coord)
    assert not coord.last_update_success
    assert "sensitive-response-body" not in caplog.text
    assert "user@example.com" not in caplog.text


@pytest.mark.parametrize("reverse", [False, True])
@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_conflicting_account_responses_preserve_last_good_snapshot(
    mock_spond_cls, hass, reverse
):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_ACCOUNTS: [
                *MOCK_ACCOUNTS,
                {CONF_USERNAME: "other@example.com", CONF_PASSWORD: "other-secret"},
            ],
            CONF_MEMBERS: MOCK_MEMBERS,
        },
        options={},
    )
    entry.add_to_hass(hass)
    coord = SpondDataUpdateCoordinator(hass, entry)
    accepted = _practice_event()
    declined = {**accepted, "responses": {"declinedIds": ["m1"]}}
    mock_spond_cls.side_effect = [
        _mock_spond_instance(events=[accepted]),
        _mock_spond_instance(events=[accepted]),
    ]
    await _do_refresh(coord)
    previous = coord.data
    fingerprints = dict(coord._previous_fingerprints)
    changes = []
    hass.bus.async_listen("spond_event_changed", changes.append)
    pair = [accepted, declined]
    if reverse:
        pair.reverse()
    mock_spond_cls.side_effect = [_mock_spond_instance(events=[event]) for event in pair]
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert not coord.last_update_success
    assert coord.data is previous
    assert coord._previous_fingerprints == fingerprints
    assert previous.events["alice"][0]["status"] == "accepted"
    assert not changes

    mock_spond_cls.side_effect = [
        _mock_spond_instance(events=[declined]),
        _mock_spond_instance(events=[declined]),
    ]
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert coord.last_update_success
    assert coord.data.events["alice"][0]["status"] == "declined"
    assert len(changes) == 1
    assert changes[0].data["status"] == "declined"


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_cancelled_event_emits_change_and_cancelled_notifications(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    original = _practice_event()
    mock_spond_cls.return_value = _mock_spond_instance(events=[original])
    await _do_refresh(coord)
    changes = []
    cancellations = []
    hass.bus.async_listen("spond_event_changed", changes.append)
    hass.bus.async_listen("spond_event_cancelled", cancellations.append)
    mock_spond_cls.return_value = _mock_spond_instance(events=[{**original, "cancelled": True}])
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert coord.last_update_success
    assert coord.data.events["alice"][0]["status"] == "cancelled"
    assert len(changes) == 1
    assert "status" in changes[0].data["changed_fields"]
    assert len(cancellations) == 1
    assert cancellations[0].data["uid"] == original["id"]


@pytest.mark.parametrize("reverse", [False, True])
@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_member_collision_does_not_make_entry_unavailable(mock_spond_cls, hass, reverse):
    entry = _make_entry(hass)
    coord = SpondDataUpdateCoordinator(hass, entry)
    event = _practice_event()
    event["behalfOfIds"] = ["m1", "m2"] if not reverse else ["m2", "m1"]
    event["recipients"]["group"]["members"].append({"id": "m2", "firstName": "Alice Lena"})
    event["responses"] = {"acceptedIds": ["m1"], "declinedIds": ["m2"]}
    mock_spond_cls.return_value = _mock_spond_instance(events=[event])
    await _do_refresh(coord)
    assert coord.last_update_success
    assert len(coord.data.events["alice"]) == 1
    assert coord.data.events["alice"][0]["status"] == "unknown"
    issue_id = f"member_name_collision_{entry.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None

    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    assert coord.last_update_success
    assert coord.data.events["alice"][0]["status"] == "accepted"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_auth_failure_reset_after_success(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    error = SpondHTTPError(401)
    with patch.object(coord, "_load_strings", new=AsyncMock()):
        for _ in range(2):
            mock_spond_cls.return_value = _mock_spond_instance(error=error)
            with pytest.raises(UpdateFailed):
                await coord._async_update_data()
        mock_spond_cls.return_value = _mock_spond_instance()
        await coord._async_update_data()
        mock_spond_cls.return_value = _mock_spond_instance(error=error)
        with pytest.raises(UpdateFailed):
            await coord._async_update_data()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_partial_auth_failure_reauth_after_retries(mock_spond_cls, hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={
            CONF_ACCOUNTS: [
                *MOCK_ACCOUNTS,
                {CONF_USERNAME: "other@example.com", CONF_PASSWORD: "other-secret"},
            ],
            CONF_MEMBERS: MOCK_MEMBERS,
        },
        options={},
    )
    entry.add_to_hass(hass)
    coord = SpondDataUpdateCoordinator(hass, entry)

    def factory(username, password, **kwargs):
        if username == "other@example.com":
            return _mock_spond_instance(error=SpondHTTPError(401))
        return _mock_spond_instance()

    mock_spond_cls.side_effect = factory
    with patch.object(coord, "_load_strings", new=AsyncMock()):
        for _ in range(2):
            with pytest.raises(UpdateFailed):
                await coord._async_update_data()
        with pytest.raises(ConfigEntryAuthFailed):
            await coord._async_update_data()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_account_timeout_retains_snapshot_and_borrowed_session(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    previous = coord.data

    async def hang(**kwargs):
        await asyncio.Event().wait()

    instance = _mock_spond_instance()
    instance.get_events.side_effect = hang
    mock_spond_cls.return_value = instance
    with patch("custom_components.spond_tracker.coordinator.API_TIMEOUT_SECONDS", 0.01):
        await _do_refresh(coord)
    assert not coord.last_update_success
    assert coord.data is previous
    instance.clientsession.close.assert_not_awaited()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_connection_repairs_are_independent_per_entry(mock_spond_cls, hass):
    first = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    second = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance(error=OSError("down"))
    for _ in range(3):
        await _do_refresh(first)
    issue_id = f"cannot_connect_{first.entry.entry_id}"
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None

    mock_spond_cls.return_value = _mock_spond_instance()
    await _do_refresh(second)
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None
    await _do_refresh(first)
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_token_reused_between_polls_and_cleared_on_shutdown(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    client = _mock_spond_instance()
    client.token = "synthetic-token"
    mock_spond_cls.return_value = client
    await _do_refresh(coord)
    assert mock_spond_cls.call_args.kwargs["token"] is None
    await _do_refresh(coord)
    assert mock_spond_cls.call_args.kwargs["token"] == "synthetic-token"
    assert coord.last_update_success
    client.clientsession.close.assert_not_awaited()
    await coord.async_shutdown()
    assert coord._tokens == {}


async def test_session_reused_and_detached_on_shutdown(hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    session = MagicMock()
    session.closed = False
    with patch(
        "custom_components.spond_tracker.coordinator.async_create_clientsession",
        return_value=session,
    ) as factory:
        assert coord._get_session() is session
        assert coord._get_session() is session
    factory.assert_called_once()
    assert factory.call_args.kwargs["connector_owner"] is False
    await coord.async_shutdown()
    session.detach.assert_called_once()
    session.close.assert_not_called()
    assert coord._session is None
    await coord.async_shutdown()
    session.detach.assert_called_once()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_fetch_limit_repair_clears_after_complete_poll(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    previous = coord.data
    mock_spond_cls.return_value = _mock_spond_instance(
        events=[{"id": f"e{i}"} for i in range(MAX_EVENTS)]
    )
    await _do_refresh(coord)
    registry = ir.async_get(hass)
    issue_id = f"fetch_limit_{coord.entry.entry_id}"
    assert registry.async_get_issue(DOMAIN, issue_id) is not None
    assert not coord.last_update_success
    assert coord.data is previous
    mock_spond_cls.return_value = _mock_spond_instance(events=[_practice_event()])
    await _do_refresh(coord)
    assert registry.async_get_issue(DOMAIN, issue_id) is None
    assert coord.last_update_success


async def test_api_lock_wait_has_separate_timeout(hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    async with coord._api_lock:
        with (
            patch("custom_components.spond_tracker.coordinator.API_LOCK_TIMEOUT_SECONDS", 0.01),
            pytest.raises(HomeAssistantError, match="busy"),
        ):
            async with coord._api_operation():
                pytest.fail("API operation must not start while the lock is held")
        assert coord._api_lock.locked()
    async with coord._api_operation():
        assert coord._api_lock.locked()
    assert not coord._api_lock.locked()


async def test_network_timeout_releases_api_lock(hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    with (
        patch("custom_components.spond_tracker.coordinator.API_TIMEOUT_SECONDS", 0.01),
        pytest.raises(TimeoutError),
    ):
        async with coord._api_operation():
            await asyncio.Event().wait()
    assert not coord._api_lock.locked()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_new_task_assignment_fires_once(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    client = _mock_spond_instance(events=[_practice_event()])
    mock_spond_cls.return_value = client
    fired = []
    hass.bus.async_listen("spond_task_assigned", fired.append)
    await _do_refresh(coord)
    event = _practice_event()
    event["tasks"] = {
        "assignedTasks": [{"id": "T1", "name": "Kiosk", "type": "ASSIGNED", "unanswered": ["m1"]}]
    }
    client.get_events.return_value = [event]
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert len(fired) == 1
    assert fired[0].data["member"] == "alice"
    assert fired[0].data["task"] == "Kiosk"
    assert fired[0].data["status"] == "unanswered"
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert len(fired) == 1


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_missing_event_is_not_a_cancellation(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    original = _practice_event()
    client = _mock_spond_instance(events=[original])
    mock_spond_cls.return_value = client
    removed = []
    cancelled = []
    hass.bus.async_listen("spond_event_removed", removed.append)
    hass.bus.async_listen("spond_event_cancelled", cancelled.append)
    await _do_refresh(coord)
    client.get_events.return_value = []
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert coord.last_update_success
    assert len(removed) == 1
    assert removed[0].data["uid"] == original["id"]
    assert removed[0].data["reason"] == "snapshot_missing"
    assert not cancelled
    await _do_refresh(coord)
    await hass.async_block_till_done()
    assert len(removed) == 1


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_task_response_rejected_when_snapshot_unavailable(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    client = _mock_spond_instance()
    mock_spond_cls.return_value = client
    await _do_refresh(coord)
    client.get_events.side_effect = OSError("synthetic outage")
    await _do_refresh(coord)
    mock_spond_cls.reset_mock()
    with pytest.raises(HomeAssistantError, match="data is unavailable"):
        await coord.async_respond_to_task("alice", "old-task", True)
    mock_spond_cls.assert_not_called()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_task_response_rechecks_identity_after_lock_wait(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    original = _practice_event()
    original["tasks"] = {
        "assignedTasks": [{"id": "T1", "name": "Kiosk", "type": "ASSIGNED", "unanswered": ["m1"]}]
    }
    client = _mock_spond_instance(events=[original])
    mock_spond_cls.return_value = client
    await _do_refresh(coord)
    task = coord.data.tasks["alice"][0]
    mock_spond_cls.reset_mock()
    async with coord._api_lock:
        pending = asyncio.create_task(
            coord.async_respond_to_task("alice", task["task_uid_key"], True)
        )
        await asyncio.sleep(0)
        coord.data.tasks["alice"] = [{**task, "task_id": "T2"}]
    with pytest.raises(HomeAssistantError, match="task changed"):
        await pending
    mock_spond_cls.assert_not_called()


@patch("custom_components.spond_tracker.coordinator.spond_lib.Spond")
async def test_rate_limit_retains_snapshot_and_defers_next_poll(mock_spond_cls, hass):
    coord = SpondDataUpdateCoordinator(hass, _make_entry(hass))
    mock_spond_cls.return_value = _mock_spond_instance()
    await _do_refresh(coord)
    previous = coord.data
    limited = _mock_spond_instance(error=SpondHTTPError(429, "43200"))
    mock_spond_cls.return_value = limited
    with patch.object(coord, "_load_strings", new=AsyncMock()), pytest.raises(UpdateFailed) as err:
        await coord._async_update_data()
    assert err.value.retry_after == 43200
    assert coord.data is previous
    limited.get_events.assert_awaited_once()
