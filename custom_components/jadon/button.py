from __future__ import annotations

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_BASE_URL, DOMAIN
from .coordinator import JadonCoordinator

DESCRIPTION = ButtonEntityDescription(
    key="refresh",
    name="Actualiser maintenant",
    icon="mdi:refresh",
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: JadonCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([JadonRefreshButton(coordinator, entry)])


class JadonRefreshButton(CoordinatorEntity[JadonCoordinator], ButtonEntity):
    entity_description = DESCRIPTION
    _attr_has_entity_name = True

    def __init__(self, coordinator: JadonCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{DESCRIPTION.key}"
        self._attr_name = DESCRIPTION.name
        self._attr_icon = DESCRIPTION.icon
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Jadon",
            manufacturer="Jadon",
            configuration_url=entry.data.get(CONF_BASE_URL, "https://jadon.fr"),
        )

    async def async_press(self) -> None:
        await self.coordinator.async_request_refresh()
