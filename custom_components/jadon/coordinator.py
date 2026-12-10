from __future__ import annotations

import asyncio
import logging
import time
from typing import Any
from urllib.parse import urljoin

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import CONF_BASE_URL, DEFAULT_SCAN_INTERVAL
from .scraper import parse_public_statistics

_LOGGER = logging.getLogger(__name__)


class JadonCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch counters that Jadon itself displays publicly."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.base_url = entry.data[CONF_BASE_URL].rstrip("/") + "/"
        self.session = async_get_clientsession(hass)
        super().__init__(
            hass,
            _LOGGER,
            name="Jadon",
            update_interval=DEFAULT_SCAN_INTERVAL,
        )

    async def _fetch_page(self, path: str) -> str:
        """Fetch one public page without blocking Home Assistant."""
        url = urljoin(self.base_url, path.lstrip("/"))
        timeout = aiohttp.ClientTimeout(total=15)
        async with self.session.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "Home Assistant Jadon integration/1.4"},
        ) as response:
            response.raise_for_status()
            return await response.text()

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch available public pages and keep working if one page fails."""
        started = time.perf_counter()
        paths = ("/", "/games.php")

        try:
            results = await asyncio.gather(
                *(self._fetch_page(path) for path in paths),
                return_exceptions=True,
            )

            pages: dict[str, str] = {}
            page_errors: dict[str, str] = {}
            for path, result in zip(paths, results, strict=True):
                if isinstance(result, BaseException):
                    if isinstance(result, asyncio.CancelledError):
                        raise result
                    page_errors[path] = type(result).__name__
                    _LOGGER.warning("Page Jadon indisponible (%s): %s", path, result)
                else:
                    pages[path] = result

            if not pages:
                details = ", ".join(
                    f"{path}: {error}" for path, error in page_errors.items()
                )
                raise UpdateFailed(f"Le site Jadon est inaccessible ({details}).")

            statistics = parse_public_statistics(
                pages.get("/", ""),
                pages.get("/games.php", ""),
            )
            if not any(
                statistics.get(key) is not None
                for key in (
                    "registered_players",
                    "games_count",
                    "scores_today",
                    "online_count",
                    "today_plays",
                    "total_games_played",
                )
            ):
                raise UpdateFailed(
                    "Aucune statistique publique reconnue. "
                    "La structure des pages Jadon a peut-être changé."
                )

            return {
                **statistics,
                "source": self.base_url.rstrip("/"),
                "source_pages": list(pages),
                "page_errors": page_errors,
                "poll_interval_seconds": int(DEFAULT_SCAN_INTERVAL.total_seconds()),
                "response_time_ms": round((time.perf_counter() - started) * 1000),
                "last_updated": dt_util.now(),
            }
        except UpdateFailed:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as err:
            _LOGGER.warning(
                "Impossible de récupérer les statistiques publiques Jadon: %s", err
            )
            raise UpdateFailed(f"Site Jadon inaccessible : {err}") from err
