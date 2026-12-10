from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> dict[str, Any]:
    """Return diagnostics without exposing public player nicknames."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data or {}
    statistics = {
        key: data.get(key)
        for key in (
            "online_count",
            "registered_players",
            "games_count",
            "total_games_played",
            "scores_today",
            "today_plays",
        )
    }
    return {
        "config": {
            "poll_interval_seconds": int(DEFAULT_SCAN_INTERVAL.total_seconds())
        },
        "connection": {
            "last_update_success": coordinator.last_update_success,
            "last_updated": data.get("last_updated").isoformat()
            if data.get("last_updated")
            else None,
            "response_time_ms": data.get("response_time_ms"),
            "pages_read": data.get("source_pages", []),
            "pages_in_error": list(data.get("page_errors", {})),
        },
        "statistics": statistics,
        "online_player_count": len(data.get("online_players", [])),
        "player_names_omitted": True,
    }
