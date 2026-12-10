from __future__ import annotations

from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONF_BASE_URL, DOMAIN, PUBLIC_STATISTIC_KEYS
from .coordinator import JadonCoordinator

SENSORS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(key="online_count", name="Joueurs en ligne", icon="mdi:account-group", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="registered_players", name="Joueurs inscrits", icon="mdi:account-multiple", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="games_count", name="Jeux disponibles", icon="mdi:gamepad-variant", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="total_games_played", name="Parties jouées", icon="mdi:controller-classic", state_class=SensorStateClass.TOTAL_INCREASING),
    SensorEntityDescription(key="scores_today", name="Scores aujourd'hui", icon="mdi:calendar-today", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="today_plays", name="Parties aujourd'hui", icon="mdi:calendar-check", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="online_players_list_count", name="Pseudos visibles en ligne", icon="mdi:account-multiple-check", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="online_percentage", name="Part des inscrits connectés", icon="mdi:percent", native_unit_of_measurement="%", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="plays_per_registered_player", name="Parties par joueur inscrit", icon="mdi:chart-line"),
    SensorEntityDescription(key="available_statistics", name="Statistiques disponibles", icon="mdi:database-check", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="response_time_ms", name="Temps de réponse Jadon", icon="mdi:timer-outline", native_unit_of_measurement="ms", state_class=SensorStateClass.MEASUREMENT),
    SensorEntityDescription(key="last_updated", name="Dernière actualisation", icon="mdi:clock-check-outline", device_class=SensorDeviceClass.TIMESTAMP),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: JadonCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(JadonSensor(coordinator, entry, description) for description in SENSORS)


class JadonSensor(CoordinatorEntity[JadonCoordinator], SensorEntity):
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
        self._attr_device_class = description.device_class
        self._attr_native_unit_of_measurement = description.native_unit_of_measurement
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._key = description.key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Jadon",
            manufacturer="Jadon",
            configuration_url=entry.data.get(CONF_BASE_URL, "https://jadon.fr"),
        )

    @property
    def native_value(self) -> int | float | datetime | None:
        data: dict[str, Any] = self.coordinator.data or {}

        if self._key in PUBLIC_STATISTIC_KEYS:
            value = data.get(self._key)
            return int(value) if value is not None else None

        if self._key == "online_players_list_count":
            if data.get("online_players_list_found") is not True:
                return None
            return len(data.get("online_players", []))

        if self._key == "online_percentage":
            online = data.get("online_count")
            registered = data.get("registered_players")
            if online is None or registered is None or registered <= 0:
                return None
            return round(online / registered * 100, 1)

        if self._key == "plays_per_registered_player":
            total = data.get("total_games_played")
            registered = data.get("registered_players")
            if total is None or registered is None or registered <= 0:
                return None
            return round(total / registered, 2)

        if self._key == "available_statistics":
            return sum(data.get(key) is not None for key in PUBLIC_STATISTIC_KEYS)

        if self._key == "response_time_ms":
            return data.get("response_time_ms")

        if self._key == "last_updated":
            return data.get("last_updated")

        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data: dict[str, Any] = self.coordinator.data or {}
        statistics_available = sum(data.get(key) is not None for key in PUBLIC_STATISTIC_KEYS)
        attributes: dict[str, Any] = {
            "source": data.get("source"),
            "pages_lues": data.get("source_pages", []),
            "pages_en_erreur": list(data.get("page_errors", {})),
            "actualisation_secondes": data.get("poll_interval_seconds"),
            "temps_reponse_ms": data.get("response_time_ms"),
            "derniere_actualisation": data.get("last_updated"),
            "statistiques_disponibles": statistics_available,
            "statistiques_totales": len(PUBLIC_STATISTIC_KEYS),
            "type_de_donnees": "statistiques visibles publiquement sur jadon.fr",
        }

        if self._key == "online_count":
            usernames = data.get("online_players", [])
            attributes["joueurs_connectes"] = usernames if isinstance(usernames, list) else []
            attributes["nombre_pseudos_recuperes"] = len(attributes["joueurs_connectes"])
            attributes["liste_pseudos_lue"] = data.get("online_players_list_found") is True

        return attributes
