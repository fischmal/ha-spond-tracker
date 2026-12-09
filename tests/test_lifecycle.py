"""Exercise the actual HA setup, update action and reload paths."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er
from homeassistant.setup import async_setup_component
from pytest_homeassistant_custom_component.common import MockConfigEntry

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
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert registry.async_get_entity_id("sensor", DOMAIN, unique_id) == entity_id
        assert hass.states.get(entity_id).attributes["all_events"] == []
        assert await hass.config_entries.async_unload(entry.entry_id)
        await hass.async_block_till_done()
        assert entry.state is ConfigEntryState.NOT_LOADED
