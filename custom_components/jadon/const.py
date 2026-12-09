"""Constants for the Jadon public website integration."""

from datetime import timedelta

DOMAIN = "jadon"
DEFAULT_BASE_URL = "https://jadon.fr"
DEFAULT_SCAN_INTERVAL = timedelta(seconds=30)
CONF_BASE_URL = "base_url"

# These are names of public HTML blocks, not private or authenticated endpoints.
HERO_STATS_CLASS = "hero-stats"
