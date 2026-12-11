"""Exercise the actual HA setup, update action and reload paths."""

from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import ConfigEntryAuthFailed, ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity import EntityCategory
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.spond_tracker import (
    async_migrate_entry,
    async_remove_entry,
    async_setup_entry,
)
from custom_components.spond_tracker.const import DOMAIN


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


async def test_setup_manual_refresh_reload_and_unload(hass):
    assert await async_setup_component(hass, "homeassistant", {})
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        data={
            "accounts": [{"username": "user@example.com", "password": "secret"}],
            "members": [{"canonical": "alice", "display_name": "Alice Smith"}],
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
        assert entry.state is ConfigEntryState.LOADED
        registry = er.async_get(hass)
        unique_id = f"{entry.entry_id}_alice_events"
        entity_id = registry.async_get_entity_id("sensor", DOMAIN, unique_id)
        assert entity_id is not None
        state = hass.states.get(entity_id)
        assert state.state == "0"
        assert state.attributes["all_events"] == []
        assert state.attributes["unit_of_measurement"] == "events"
        coordinator = entry.runtime_data
        with patch.object(coordinator, "async_request_refresh", new=AsyncMock()) as refresh:
            await hass.services.async_call(
                "homeassistant", "update_entity", {"entity_id": entity_id}, blocking=True
            )
            refresh.assert_awaited_once()
        with patch.object(coordinator, "async_respond_to_task", new=AsyncMock()) as respond:
            await hass.services.async_call(
                DOMAIN,
                "respond_to_task",
                {"entity_id": entity_id, "task": "test-task", "response": "accept"},
                blocking=True,
            )
            respond.assert_awaited_once_with("alice", "test-task", True)
        with patch.object(coordinator, "async_snooze_task", new=AsyncMock()) as snooze:
            await hass.services.async_call(
                DOMAIN,
                "snooze_task",
                {"entity_id": entity_id, "task": "test-task", "duration": "01:00:00"},
                blocking=True,
            )
            assert snooze.await_args.args[:2] == ("alice", "test-task")
            snooze.reset_mock()
            deadline = (datetime.now(UTC) + timedelta(days=1)).replace(microsecond=0)
            await hass.services.async_call(
                DOMAIN,
                "snooze_task",
                {"entity_id": entity_id, "task": "test-task", "until": deadline.isoformat()},
                blocking=True,
            )
            snooze.assert_awaited_once_with("alice", "test-task", deadline)
        malformed = registry.async_get_or_create("sensor", DOMAIN, "malformed", config_entry=entry)
        with pytest.raises(ServiceValidationError, match="Cannot tell which member") as error:
            await hass.services.async_call(
                DOMAIN,
                "respond_to_task",
                {"entity_id": malformed.entity_id, "task": "test-task", "response": "accept"},
                blocking=True,
            )
        assert error.value.translation_domain == DOMAIN
        assert error.value.translation_key == "unknown_member"
        assert error.value.translation_placeholders == {"entity_id": malformed.entity_id}
        registry.async_remove(malformed.entity_id)
        with pytest.raises(ServiceValidationError):
            await hass.services.async_call(
                DOMAIN,
                "respond_to_task",
                {"entity_id": "sensor.not_spond", "task": "test-task", "response": "accept"},
                blocking=True,
            )
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert registry.async_get_entity_id("sensor", DOMAIN, unique_id) == entity_id
        assert hass.states.get(entity_id).attributes["all_events"] == []
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.NOT_LOADED
        with pytest.raises(ServiceValidationError, match="not loaded"):
            await hass.services.async_call(
                DOMAIN,
                "respond_to_task",
                {"entity_id": entity_id, "task": "test-task", "response": "accept"},
                blocking=True,
            )


async def test_migration_from_v1_is_idempotent(hass):
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=1,
        data={
            "username": "user@example.com",
            "password": "secret",
            "members": [
                {"canonical": "alice", "display_name": "Alice Smith"},
                {"canonical": "alice_group", "display_name": "Alice Other"},
            ],
        },
    )
    entry.add_to_hass(hass)
    assert await async_migrate_entry(hass, entry)
    assert entry.version == 2
    assert entry.data["accounts"] == [{"username": "user@example.com", "password": "secret"}]
    assert entry.data["members"] == [{"canonical": "alice", "display_name": "Alice Smith"}]
    snapshot = dict(entry.data)
    assert await async_migrate_entry(hass, entry)
    assert entry.data == snapshot


async def test_export_attributes_distinguish_empty_snapshot_from_unavailable(hass):
    """The HA state contract must not turn a failed poll into an empty export."""
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=2,
        data={
            "accounts": [{"username": "user@example.com", "password": "secret"}],
            "members": [{"canonical": "alice", "display_name": "Alice Smith"}],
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
        entity_id = er.async_get(hass).async_get_entity_id(
            "sensor", DOMAIN, f"{entry.entry_id}_alice_events"
        )
        initial = hass.states.get(entity_id)
        assert initial.state == "0"
        assert initial.attributes["all_events"] == []
        assert initial.attributes["all_events_count"] == 0
        assert initial.attributes["last_updated"]
        previous = entry.runtime_data.data

        client.get_events.side_effect = OSError("synthetic outage")
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        unavailable = hass.states.get(entity_id)
        assert unavailable.state == "unavailable"
        for attribute in ("all_events", "all_events_count", "last_updated"):
            assert attribute not in unavailable.attributes
        assert entry.runtime_data.data is previous

        client.get_events.side_effect = None
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        recovered = hass.states.get(entity_id)
        assert recovered.state == "0"
        assert recovered.attributes["all_events"] == []
        assert recovered.attributes["all_events_count"] == 0
        assert recovered.attributes["last_updated"]
        assert entry.runtime_data.data.polled_at >= previous.polled_at


async def test_entry_diagnostics_and_refresh_during_outage(hass):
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
    with patch(
        "custom_components.spond_tracker.coordinator.spond_lib.Spond",
        return_value=client,
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
        registry = er.async_get(hass)
        prefix = f"entry:{entry.entry_id}:"
        status_id = registry.async_get_entity_id("sensor", DOMAIN, prefix + "connection_status")
        success_id = registry.async_get_entity_id("sensor", DOMAIN, prefix + "last_success")
        refresh_id = registry.async_get_entity_id("button", DOMAIN, prefix + "refresh")
        assert status_id and success_id and refresh_id
        assert hass.states.get(status_id).state == "connected"
        previous_success = hass.states.get(success_id).state
        assert registry.async_get(status_id).entity_category is EntityCategory.DIAGNOSTIC
        assert registry.async_get(refresh_id).entity_category is EntityCategory.CONFIG
        assert registry.async_get(status_id).device_id == registry.async_get(refresh_id).device_id
        for key in ("event_count", "task_count"):
            entity_id = registry.async_get_entity_id("sensor", DOMAIN, prefix + key)
            assert registry.async_get(entity_id).disabled_by is er.RegistryEntryDisabler.INTEGRATION

        client.get_events.side_effect = OSError("synthetic outage")
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(status_id).state == "error"
        assert hass.states.get(success_id).state == previous_success
        assert hass.states.get(refresh_id).state != "unavailable"
        with patch.object(entry.runtime_data, "async_request_refresh", new=AsyncMock()) as refresh:
            await hass.services.async_call(
                "button", "press", {"entity_id": refresh_id}, blocking=True
            )
            refresh.assert_awaited_once()

        # A transition from a generic failure to reauth must not get lost.
        entry.runtime_data.last_exception = ConfigEntryAuthFailed("synthetic")
        entry.runtime_data._async_refresh_finished()
        await hass.async_block_till_done()
        assert hass.states.get(status_id).state == "reauth_required"

        client.get_events.side_effect = None
        await entry.runtime_data.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get(status_id).state == "connected"
        assert hass.states.get(success_id).state >= previous_success
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert registry.async_get_entity_id("button", DOMAIN, prefix + "refresh") == refresh_id
        assert await hass.config_entries.async_unload(entry.entry_id)


async def test_future_configuration_version_is_not_migrated(hass):
    entry = MockConfigEntry(domain=DOMAIN, version=99, data={"future": "keep"})
    entry.add_to_hass(hass)
    assert not await async_migrate_entry(hass, entry)
    assert entry.version == 99
    assert entry.data == {"future": "keep"}


async def test_remove_entry_cleans_only_its_own_storage_and_repairs(hass):
    """Removing one configuration must not affect another account."""
    entry = MockConfigEntry(domain=DOMAIN, version=2, data={})
    entry.add_to_hass(hass)
    hass.data[f"{DOMAIN}_auth_failures"] = {entry.entry_id: 3, "other": 2}
    with (
        patch("custom_components.spond_tracker.Store") as store,
        patch("custom_components.spond_tracker.async_delete_issue") as delete_issue,
    ):
        store.return_value.async_remove = AsyncMock()
        await async_remove_entry(hass, entry)
        store.return_value.async_remove.assert_awaited_once()
        assert store.call_args.args[-1].endswith(f".{entry.entry_id}")
        assert hass.data[f"{DOMAIN}_auth_failures"] == {"other": 2}
        assert {call.args[-1] for call in delete_issue.call_args_list} == {
            f"cannot_connect_{entry.entry_id}",
            f"member_name_collision_{entry.entry_id}",
            f"fetch_limit_{entry.entry_id}",
        }


async def test_setup_failure_detaches_entry_session(hass):
    """A failed first refresh must release the entry-owned session."""
    entry = MockConfigEntry(domain=DOMAIN, version=2, data={})
    entry.add_to_hass(hass)
    session = MagicMock()
    session.closed = False
    with (
        patch(
            "custom_components.spond_tracker.coordinator.async_create_clientsession",
            return_value=session,
        ),
        patch(
            "custom_components.spond_tracker.coordinator.SpondDataUpdateCoordinator"
            ".async_load_snoozes",
            new=AsyncMock(),
        ),
        patch(
            "custom_components.spond_tracker.coordinator.SpondDataUpdateCoordinator"
            ".async_config_entry_first_refresh",
            autospec=True,
        ) as refresh,
    ):

        async def fail(coordinator):
            coordinator._get_session()
            raise RuntimeError("synthetic setup failure")

        refresh.side_effect = fail
        with pytest.raises(RuntimeError, match="synthetic setup failure"):
            await async_setup_entry(hass, entry)
    session.detach.assert_called_once()
    session.close.assert_not_called()
