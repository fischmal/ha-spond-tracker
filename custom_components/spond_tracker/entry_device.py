"""Shared device identity for entry-wide controls and diagnostic entities."""

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo

from .const import DOMAIN


def entry_device_info(entry_id: str) -> DeviceInfo:
    """Use a separate namespace from existing member devices."""
    return DeviceInfo(
        identifiers={(DOMAIN, f"entry:{entry_id}")},
        name="Spond Tracker",
        manufacturer="Spond",
        entry_type=DeviceEntryType.SERVICE,
    )
