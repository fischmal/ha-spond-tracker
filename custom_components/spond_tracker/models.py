"""Shared configuration entry type for Spond Tracker."""

from typing import TYPE_CHECKING

from homeassistant.config_entries import ConfigEntry

if TYPE_CHECKING:
    from .coordinator import SpondDataUpdateCoordinator

type SpondConfigEntry = ConfigEntry[SpondDataUpdateCoordinator]
