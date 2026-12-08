"""Privacy-preserving diagnostics for Spond Tracker."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import (
    CONF_ACCOUNTS,
    CONF_MEMBERS,
    CONF_POLL_INTERVAL,
    DEFAULT_POLL_INTERVAL,
)
from .coordinator import SpondDataUpdateCoordinator


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Report only allowlisted aggregate information, never account or member data."""
    coordinator: SpondDataUpdateCoordinator = entry.runtime_data
    data = coordinator.data

    return {
        "account_count": len(entry.data.get(CONF_ACCOUNTS, [])),
        "member_count": len(entry.data.get(CONF_MEMBERS, [])),
        "poll_interval_minutes": entry.options.get(CONF_POLL_INTERVAL, DEFAULT_POLL_INTERVAL),
        "language": coordinator.language,
        "last_update_success": coordinator.last_update_success,
        "last_polled": data.polled_at.isoformat() if data else None,
        "event_count": sum(len(evs) for evs in data.events.values()) if data else 0,
        "task_count": sum(len(tks) for tks in data.tasks.values()) if data else 0,
    }
