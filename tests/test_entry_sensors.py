"""Tests for entry-wide diagnostics and refresh control."""

from unittest.mock import AsyncMock, MagicMock

import pytest
from homeassistant.exceptions import ConfigEntryAuthFailed

from custom_components.spond_tracker.button import SpondRefreshButton
from custom_components.spond_tracker.coordinator import CoordinatorData
from custom_components.spond_tracker.entry_sensors import (
    SpondConnectionSensor,
    SpondCountSensor,
    SpondLastSuccessSensor,
)


@pytest.fixture
def coordinator():
    coord = MagicMock()
    coord.entry.entry_id = "entry-1"
    coord.last_update_success = True
    coord.last_exception = None
    coord.data = CoordinatorData(
        events={"alice": [{"uid": "a"}], "bob": [{"uid": "b"}]},
        tasks={"alice": [{"task_uid_key": "a"}]},
    )
    coord.async_request_refresh = AsyncMock()
    return coord


@pytest.mark.parametrize("key, expected", [("event_count", 2), ("task_count", 1)])
def test_count_sensors(coordinator, key, expected):
    sensor = SpondCountSensor(coordinator, key)
    assert sensor.available
    assert sensor.native_value == expected
    assert not sensor.entity_registry_enabled_default
    coordinator.last_update_success = False
    assert not sensor.available
    coordinator.data = None
    assert sensor.native_value is None


def test_status_and_timestamp(coordinator):
    status = SpondConnectionSensor(coordinator)
    timestamp = SpondLastSuccessSensor(coordinator)
    previous = coordinator.data.polled_at
    assert status.native_value == "connected"
    assert timestamp.native_value == previous
    coordinator.last_update_success = False
    assert status.native_value == "error"
    assert status.available and timestamp.available
    assert timestamp.native_value == previous
    coordinator.last_exception = ConfigEntryAuthFailed("synthetic")
    assert status.native_value == "reauth_required"
    coordinator.data = None
    assert timestamp.native_value is None


async def test_button_delegates_to_coordinator(coordinator):
    button = SpondRefreshButton(coordinator)
    coordinator.last_update_success = False
    assert button.available
    await button.async_press()
    coordinator.async_request_refresh.assert_awaited_once()
