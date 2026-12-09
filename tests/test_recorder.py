"""Verify the Recorder stores counts, not the live Spond export payloads."""

import json
from datetime import UTC, datetime, timedelta
from functools import partial
from unittest.mock import AsyncMock, MagicMock, patch

from homeassistant.components.recorder.history import get_significant_states
from homeassistant.helpers.entity_registry import async_get
from pytest_homeassistant_custom_component.common import MockConfigEntry
from pytest_homeassistant_custom_component.components.recorder.common import (
    async_wait_recording_done,
)

from custom_components.spond_tracker.const import DOMAIN
from custom_components.spond_tracker.coordinator import CoordinatorData


async def test_recorder_keeps_counts_and_units_without_large_payloads(
    recorder_mock, hass, enable_custom_integrations
):
    """Use actual HA entities and an in-memory Recorder database."""
    start = datetime.now(UTC)
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        data={
            "accounts": [{"username": "user@example.com", "password": "secret"}],
            "members": [{"canonical": "alice", "display_name": "Alice"}],
        },
    )
    entry.add_to_hass(hass)
    client = MagicMock()
    client.get_events = AsyncMock(return_value=[])
    client.clientsession.close = AsyncMock()
    with patch(
        "custom_components.spond_tracker.coordinator.spond_lib.Spond",
        return_value=client,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        registry = async_get(hass)
        event_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_alice_events")
        task_id = registry.async_get_entity_id("sensor", DOMAIN, f"{entry.entry_id}_alice_tasks")
        assert event_id and task_id
        begins = start + timedelta(days=1)
        ends = begins + timedelta(hours=1)
        events = [
            {
                "uid": f"event-{i}",
                "title": f"Training {i}",
                "start": begins.isoformat(),
                "end": ends.isoformat(),
                "status": "accepted",
                "address": "Example address " * 60,
                "location": "Field",
                "location_raw": {"latitude": 51.0, "longitude": 12.0},
            }
            for i in range(40)
        ]
        tasks = [
            {
                "task_uid_key": f"task-{i}",
                "task_name": f"Task {i}",
                "event_title": "Training",
                "start": begins.isoformat(),
                "end": ends.isoformat(),
                "location": "Field",
                "status": "unanswered",
                "co_assignees": ["Example member " * 40],
            }
            for i in range(40)
        ]
        entry.runtime_data.async_set_updated_data(
            CoordinatorData(events={"alice": events}, tasks={"alice": tasks})
        )
        await hass.async_block_till_done()
        event_state = hass.states.get(event_id)
        task_state = hass.states.get(task_id)
        assert len(json.dumps(event_state.attributes["all_events"])) > 16384
        assert len(json.dumps(task_state.attributes["tasks"])) > 16384
        assert event_state.attributes["all_events_count"] == 40
        assert task_state.state == "40"
        await async_wait_recording_done(hass)
        history = await hass.async_add_executor_job(
            partial(
                get_significant_states,
                hass,
                start - timedelta(seconds=1),
                entity_ids=[event_id, task_id],
                significant_changes_only=False,
                include_start_time_state=False,
            )
        )
        saved_event = history[event_id][-1]
        saved_task = history[task_id][-1]
        assert saved_event.attributes["all_events_count"] == 40
        assert saved_event.attributes["unit_of_measurement"] == "events"
        assert saved_task.state == "40"
        assert saved_task.attributes["unit_of_measurement"] == "tasks"
        assert saved_task.attributes["snoozed_count"] == 0
        assert {
            "all_events",
            "today_events",
            "upcoming_events",
            "next_event",
            "last_updated",
        }.isdisjoint(saved_event.attributes)
        assert "tasks" not in saved_task.attributes
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
