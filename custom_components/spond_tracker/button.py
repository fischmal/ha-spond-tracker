"""Manual refresh control for each Spond configuration entry."""

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import SpondDataUpdateCoordinator
from .entry_device import entry_device_info

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([SpondRefreshButton(entry.runtime_data)])


class SpondRefreshButton(CoordinatorEntity[SpondDataUpdateCoordinator], ButtonEntity):
    """Refresh through the existing coordinator debouncer, even during outages."""

    _attr_has_entity_name = True
    _attr_translation_key = "refresh"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator: SpondDataUpdateCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"entry:{coordinator.entry.entry_id}:refresh"
        self._attr_device_info = entry_device_info(coordinator.entry.entry_id)

    @property
    def available(self) -> bool:
        return True

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()
