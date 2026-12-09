"""Coordinator that polls Jadon public HTML pages."""

from __future__ import annotations

import asyncio
import logging
from typing import Any
from urllib.parse import urljoin

import aiohttp
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_BASE_URL, DEFAULT_SCAN_INTERVAL, DOMAIN
from .scraper import parse_public_statistics

_LOGGER = logging.getLogger(__name__)


class JadonCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Fetch counters that Jadon itself displays publicly."""

    config_entry: ConfigEntry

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
        url = urljoin(self.base_url, path.lstrip("/"))
        timeout = aiohttp.ClientTimeout(total=15)
        async with self.session.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "Home Assistant Jadon integration/1.2"},
        ) as response:
            response.raise_for_status()
            return await response.text()

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch public pages concurrently; never access the database."""
        try:
            home_result, games_result, scores_result = await asyncio.gather(
                self._fetch_page("/"),
                self._fetch_page("/games.php"),
                self._fetch_page("/highscores.php"),
                return_exceptions=True,
            )

            if isinstance(games_result, BaseException):
                raise games_result

            home_html = ""
            if isinstance(home_result, BaseException):
                _LOGGER.debug("La page d'accueil Jadon est indisponible: %s", home_result)
            else:
                home_html = home_result

            scores_html = ""
            if isinstance(scores_result, BaseException):
                _LOGGER.debug("La page des scores Jadon est indisponible: %s", scores_result)
            else:
                scores_html = scores_result

            statistics = parse_public_statistics(home_html, games_result, scores_html)
            if all(value is None for value in statistics.values()):
                raise UpdateFailed(
                    "Aucune statistique publique reconnue sur jadon.fr. "
                    "La structure de la page a peut-être changé."
                )

            return {
                **statistics,
                "source": self.base_url.rstrip("/"),
                "source_pages": ["/", "/games.php", "/highscores.php"],
                "poll_interval_seconds": int(DEFAULT_SCAN_INTERVAL.total_seconds()),
            }
        except UpdateFailed:
            raise
        except (aiohttp.ClientError, asyncio.TimeoutError, OSError) as err:
            _LOGGER.warning("Impossible de récupérer les statistiques publiques Jadon: %s", err)
            raise UpdateFailed(f"Site Jadon inaccessible : {err}") from err
