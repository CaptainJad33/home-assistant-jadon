from datetime import timedelta

DOMAIN = "jadon"
DEFAULT_BASE_URL = "https://jadon.fr"
DEFAULT_SCAN_INTERVAL = timedelta(seconds=30)
CONF_BASE_URL = "base_url"
PUBLIC_STATISTIC_KEYS = (
    "online_count",
    "registered_players",
    "games_count",
    "total_games_played",
    "scores_today",
    "today_plays",
)
