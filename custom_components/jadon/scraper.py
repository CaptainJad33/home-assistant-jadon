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


class _OnlineUsersParser(HTMLParser):
    """Extract usernames from Jadon’s public footer list (ul.online-users)."""

    _VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.list_depth = 0
        self.anchor_tags: list[str] = []
        self.current_username_parts: list[str] = []
        self.usernames: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()

        if self.anchor_tags:
            if tag not in self._VOID_TAGS:
                self.anchor_tags.append(tag)
            return

        if self.list_depth:
            if tag == "ul":
                self.list_depth += 1
            elif tag == "a":
                self.anchor_tags = ["a"]
                self.current_username_parts = []
            return

        if tag == "ul":
            classes = dict(attrs).get("class") or ""
            if "online-users" in classes.split():
                self.list_depth = 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()

        if self.anchor_tags:
            for index in range(len(self.anchor_tags) - 1, -1, -1):
                if self.anchor_tags[index] == tag:
                    del self.anchor_tags[index:]
                    break

            if not self.anchor_tags:
                username = _normalise_text("".join(self.current_username_parts))
                if username:
                    self.usernames.append(username)
                self.current_username_parts = []
            return

        if self.list_depth and tag == "ul":
            self.list_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.anchor_tags:
            self.current_username_parts.append(data)


def _normalise_text(value: str) -> str:
    value = value.replace("\xa0", " ").replace("\u202f", " ")
    value = value.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\s+", " ", value).strip()


def _page_text(html: str) -> str:
    parser = _VisibleTextParser()
    parser.feed(html or "")
    parser.close()
    return _normalise_text(" ".join(parser.parts))


def _online_usernames(html: str) -> list[str]:
    """Return unique public usernames listed in the page footer."""
    parser = _OnlineUsersParser()
    parser.feed(html or "")
    parser.close()

    usernames: list[str] = []
    seen: set[str] = set()
    for username in parser.usernames:
        key = username.casefold()
        if key not in seen:
            seen.add(key)
            usernames.append(username)
    return usernames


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
) -> dict[str, int | list[str] | None]:
    """Extract public counters and usernames displayed in Jadon’s footer.

    The homepage contains the registered-user, games and daily-score cards.
    The games catalogue contains the online count, today's plays and the
    all-time total. Its shared footer also publishes usernames inside
    ul.online-users, so no database or authenticated endpoint is required.

    The optional third argument stays for backwards compatibility. Missing
    counters remain None rather than being fabricated as zero.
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

    online_players = _online_usernames(games_html)
    if not online_players:
        online_players = _online_usernames(home_html)

    return {
        "registered_players": registered_players,
        "games_count": games_count,
        "scores_today": scores_today,
        "online_count": online_count,
        "online_players": online_players,
        "today_plays": today_plays,
        "total_games_played": total_games_played,
    }


def is_jadon_page(html: str) -> bool:
    """Return whether the fetched HTML looks like a Jadon page."""
    text = _page_text(html)
    return "jadon" in text.casefold() or "jadon.fr" in html.casefold()
