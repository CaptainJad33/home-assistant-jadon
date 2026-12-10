from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_BASE_URL, DOMAIN
from .coordinator import JadonCoordinator

DESCRIPTION = BinarySensorEntityDescription(
    key="website_online",
    name="Site accessible",
    icon="mdi:web-check",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: JadonCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([JadonAvailabilitySensor(coordinator, entry)])


class JadonAvailabilitySensor(CoordinatorEntity[JadonCoordinator], BinarySensorEntity):
    entity_description = DESCRIPTION
    _attr_has_entity_name = True

    def __init__(self, coordinator: JadonCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{DESCRIPTION.key}"
        self._attr_name = DESCRIPTION.name
        self._attr_icon = DESCRIPTION.icon
        self._attr_device_class = DESCRIPTION.device_class
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Jadon",
            manufacturer="Jadon",
            configuration_url=entry.data.get(CONF_BASE_URL, "https://jadon.fr"),
        )

    @property
    def available(self) -> bool:
        return True

    @property
    def is_on(self) -> bool:
        return self.coordinator.last_update_success is True

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self.coordinator.data or {}
        return {
            "pages_lues": data.get("source_pages", []),
            "pages_en_erreur": list(data.get("page_errors", {})),
            "temps_reponse_ms": data.get("response_time_ms"),
            "derniere_actualisation": data.get("last_updated"),
        }
