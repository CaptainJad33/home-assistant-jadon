"""Sensors for statistics published on the Jadon website."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_BASE_URL, DOMAIN
from .coordinator import JadonCoordinator


SENSORS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="online_count",
        name="Joueurs en ligne",
        icon="mdi:account-group",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="registered_players",
        name="Joueurs inscrits",
        icon="mdi:account-multiple",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="games_count",
        name="Jeux disponibles",
        icon="mdi:gamepad-variant",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="total_games_played",
        name="Parties jouées",
        icon="mdi:controller-classic",
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SensorEntityDescription(
        key="scores_today",
        name="Scores aujourd'hui",
        icon="mdi:calendar-today",
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SensorEntityDescription(
        key="today_plays",
        name="Parties aujourd'hui",
        icon="mdi:calendar-check",
        state_class=SensorStateClass.MEASUREMENT,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the Jadon sensors."""
    coordinator: JadonCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        JadonSensor(coordinator, entry, description)
        for description in SENSORS
    )


class JadonSensor(CoordinatorEntity[JadonCoordinator], SensorEntity):
    """Represent one public Jadon statistic."""

    entity_description: SensorEntityDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: JadonCoordinator,
        entry: ConfigEntry,
        description: SensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_name = description.name
        self._attr_icon = description.icon
        self._attr_state_class = description.state_class
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._key = description.key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Jadon",
            manufacturer="Jadon",
            configuration_url=entry.data.get(CONF_BASE_URL, "https://jadon.fr"),
        )

    @property
    def native_value(self) -> int | None:
        """Return the statistic, or None when the page does not publish it."""
        data: dict[str, Any] = self.coordinator.data or {}
        value = data.get(self._key)
        return int(value) if value is not None else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose public source details and online usernames."""
        data: dict[str, Any] = self.coordinator.data or {}
        attributes: dict[str, Any] = {
            "source": data.get("source"),
            "pages_lues": data.get("source_pages", []),
            "actualisation_secondes": data.get("poll_interval_seconds"),
            "type_de_donnees": "statistiques visibles publiquement sur jadon.fr",
        }

        if self._key == "online_count":
            usernames = data.get("online_players", [])
            attributes["joueurs_connectes"] = (
                usernames if isinstance(usernames, list) else []
            )

        return attributes
