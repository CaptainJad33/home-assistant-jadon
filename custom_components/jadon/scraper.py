"""Parse public Jadon statistics from ordinary HTML pages."""

from __future__ import annotations

import re
from html.parser import HTMLParser


_NUMBER = r"(?P<count>\d[\d\s\u00a0\u202f]*)"


class _VisibleTextParser(HTMLParser):
    """Collect visible text while ignoring scripts, styles and SVG content."""

    _HIDDEN_TAGS = {"script", "style", "noscript", "svg", "template"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in self._HIDDEN_TAGS:
            self.hidden_depth += 1
        elif not self.hidden_depth and tag.lower() in {
            "br", "p", "div", "section", "article", "li", "h1", "h2", "h3"
        }:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self._HIDDEN_TAGS and self.hidden_depth:
            self.hidden_depth -= 1
        elif not self.hidden_depth and tag.lower() in {
            "p", "div", "section", "article", "li", "h1", "h2", "h3"
        }:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth and data.strip():
            self.parts.append(data)


def _normalise_text(value: str) -> str:
    value = value.replace("\xa0", " ").replace("\u202f", " ")
    value = value.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\s+", " ", value).strip()


def _page_text(html: str) -> str:
    parser = _VisibleTextParser()
    parser.feed(html or "")
    parser.close()
    return _normalise_text(" ".join(parser.parts))


def _number_before_label(text: str, label_pattern: str) -> int | None:
    """Find a French-formatted integer immediately before a visible label."""
    match = re.search(
        rf"(?<!\d){_NUMBER}\s*(?:{label_pattern})(?!\w)",
        text,
        flags=re.IGNORECASE,
    )
    if not match:
        return None
    digits = re.sub(r"\D", "", match.group("count"))
    return int(digits) if digits else None


def parse_public_statistics(
    home_html: str,
    games_html: str,
    highscores_html: str = "",
) -> dict[str, int | None]:
    """Extract the counters rendered on Jadon public pages.

    The homepage contains the registered-user, games and daily-score cards.
    The games catalogue contains the online count, today's plays and the
    all-time total. On the current catalogue the daily counter is labelled
    simply "Aujourd'hui", while the total is labelled "Parties jouées".
    Looking for "Parties aujourd'hui" or summing leaderboard entries therefore
    returns None even when the public page displays the counters.

    The optional third argument stays for backwards compatibility. Missing
    labels remain None rather than being fabricated as zero.
    """
    home_text = _page_text(home_html)
    games_text = _page_text(games_html)

    registered_players = _number_before_label(
        home_text, r"Joueurs\b(?!\s*(?:class[eé]s|en\s+ligne))"
    )
    games_count = _number_before_label(home_text, r"Jeux\b")
    scores_today = _number_before_label(home_text, r"Scores\s+aujourd'hui\b")

    online_count = _number_before_label(
        games_text, r"Joueurs\s+(?:en\s+ligne|actifs)\b"
    )
    if online_count is None:
        online_count = _number_before_label(home_text, r"en\s+ligne\b")

    today_plays = _number_before_label(games_text, r"Aujourd'hui\b")
    total_games_played = _number_before_label(
        games_text, r"Parties\s+jou[eé]es\b"
    )

    return {
        "registered_players": registered_players,
        "games_count": games_count,
        "scores_today": scores_today,
        "online_count": online_count,
        "today_plays": today_plays,
        "total_games_played": total_games_played,
    }


def is_jadon_page(html: str) -> bool:
    """Return whether the fetched HTML looks like a Jadon page."""
    text = _page_text(html)
    return "jadon" in text.casefold() or "jadon.fr" in html.casefold()
