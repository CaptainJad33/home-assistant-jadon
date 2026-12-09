"""Config flow for the public Jadon website integration."""

from __future__ import annotations

import asyncio
from urllib.parse import urlparse

import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import CONF_BASE_URL, DEFAULT_BASE_URL, DOMAIN
from .scraper import is_jadon_page


class JadonConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a public Jadon website URL. No DB credentials are requested."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        """Validate the public website URL and create the config entry."""
        errors: dict[str, str] = {}

        if user_input is not None:
            base_url = str(user_input[CONF_BASE_URL]).strip().rstrip("/")
            parsed = urlparse(base_url)
            if parsed.scheme not in ("http", "https") or not parsed.netloc:
                errors["base"] = "invalid_url"
            elif parsed.username or parsed.password:
                errors["base"] = "invalid_url"
            else:
                try:
                    session = async_get_clientsession(self.hass)
                    timeout = aiohttp.ClientTimeout(total=15)
                    async with session.get(
                        f"{base_url}/games.php",
                        timeout=timeout,
                        headers={"User-Agent": "Home Assistant Jadon integration/1.3.0"},
                    ) as response:
                        response.raise_for_status()
                        body = await response.text()
                    if not is_jadon_page(body):
                        errors["base"] = "not_jadon"
                except (aiohttp.ClientError, asyncio.TimeoutError, OSError):
                    errors["base"] = "cannot_connect"
                else:
                    if not errors:
                        await self.async_set_unique_id(base_url.casefold())
                        self._abort_if_unique_id_configured()
                        return self.async_create_entry(
                            title="Jadon",
                            data={CONF_BASE_URL: base_url},
                        )

        schema = vol.Schema(
            {
                vol.Required(CONF_BASE_URL, default=DEFAULT_BASE_URL): str,
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
