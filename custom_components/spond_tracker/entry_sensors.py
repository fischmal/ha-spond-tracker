"""Small entry-wide diagnostics, separate from member export attributes."""

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import SpondDataUpdateCoordinator
from .entry_device import entry_device_info


class SpondEntrySensor(CoordinatorEntity[SpondDataUpdateCoordinator], SensorEntity):
    """Diagnostic entity remains readable when the last poll fails."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: SpondDataUpdateCoordinator, key: str) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"entry:{coordinator.entry.entry_id}:{key}"
        self._attr_translation_key = key
        self._attr_device_info = entry_device_info(coordinator.entry.entry_id)

    @property
    def available(self) -> bool:
        return True


class SpondConnectionSensor(SpondEntrySensor):
    """Expose the last poll result, not a continuous connectivity probe."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_icon = "mdi:cloud-outline"

    def __init__(self, coordinator: SpondDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "connection_status")
        self._attr_options = ["connected", "error", "reauth_required"]

    @property
    def native_value(self) -> str:
        if self.coordinator.last_update_success:
            return "connected"
        if isinstance(self.coordinator.last_exception, ConfigEntryAuthFailed):
            return "reauth_required"
        return "error"


class SpondLastSuccessSensor(SpondEntrySensor):
    """Last complete poll timestamp, retained even on a failed poll."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:clock-check-outline"

    def __init__(self, coordinator: SpondDataUpdateCoordinator) -> None:
        super().__init__(coordinator, "last_success")

    @property
    def native_value(self):
        data = self.coordinator.data
        return data.polled_at if data else None


class SpondCountSensor(SpondEntrySensor):
    """Optional aggregate count, unavailable when the snapshot is stale."""

    _attr_entity_registry_enabled_default = False
    _attr_icon = "mdi:counter"

    def __init__(self, coordinator: SpondDataUpdateCoordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._key = key

    @property
    def available(self) -> bool:
        return self.coordinator.last_update_success and self.coordinator.data is not None

    @property
    def native_value(self) -> int | None:
        data = self.coordinator.data
        if data is None:
            return None
        values = data.events if self._key == "event_count" else data.tasks
        return sum(len(items) for items in values.values())
