"""Tests for diagnostics that must not expose family or account information."""

import json
from unittest.mock import MagicMock

import pytest

from custom_components.spond_tracker.coordinator import CoordinatorData
from custom_components.spond_tracker.diagnostics import async_get_config_entry_diagnostics


@pytest.mark.parametrize("has_data", [True, False])
async def test_diagnostics_contains_only_aggregate_data(has_data):
    entry = MagicMock()
    entry.data = {
        "accounts": [{"username": "private@example.com", "password": "private-password"}],
        "members": [{"canonical": "private-child", "display_name": "Private Name"}],
    }
    entry.options = {"poll_interval": 15}
    coordinator = entry.runtime_data
    coordinator.language = "de"
    coordinator.last_update_success = has_data
    coordinator.data = (
        CoordinatorData(
            events={"private-child": [{"title": "Private training", "address": "Private address"}]},
            tasks={"private-child": [{"name": "Private task"}]},
        )
        if has_data
        else None
    )

    result = await async_get_config_entry_diagnostics(MagicMock(), entry)
    assert result["account_count"] == 1
    assert result["member_count"] == 1
    assert result["poll_interval_minutes"] == 15
    assert result["last_update_success"] is has_data
    assert result["event_count"] == int(has_data)
    assert result["task_count"] == int(has_data)
    assert bool(result["last_polled"]) is has_data
    assert "private" not in json.dumps(result).lower()
