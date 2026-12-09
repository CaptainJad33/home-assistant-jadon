"""Parse public Jadon statistics from ordinary HTML pages.

This module deliberately uses only Python's standard library. It does not call
Jadon's database, a PHP API, or any authenticated/private endpoint.
"""

from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Any


class _VisibleHTMLParser(HTMLParser):
    """Collect visible page text and text inside selected CSS classes."""

    _SKIP_TAGS = {"script", "style", "noscript", "svg", "template"}
    _VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr",
    }
    _CAPTURE_CLASSES = {"hero-stats", "scores-stat-grid", "games-stat-grid", "played-games"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.text_parts: list[str] = []
        self.class_text: dict[str, list[str]] = {}
        self._tag_stack: list[tuple[str, bool]] = []
        self._captures: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        inherited_skip = any(skipped for _, skipped in self._tag_stack)
        skipped = inherited_skip or tag in self._SKIP_TAGS
        depth = len(self._tag_stack) + 1

        if not skipped:
            classes = set((attributes.get("class") or "").split())
            for class_name in classes.intersection(self._CAPTURE_CLASSES):
                self._captures.append(
                    {"class": class_name, "tag": tag, "depth": depth, "parts": []}
                )

        if tag not in self._VOID_TAGS:
            self._tag_stack.append((tag, skipped))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if any(skipped for _, skipped in self._tag_stack):
            return
        self.text_parts.append(data)
        for capture in self._captures:
            capture["parts"].append(data)

    def handle_endtag(self, tag: str) -> None:
        depth = len(self._tag_stack)
        completed = [
            capture
            for capture in self._captures
            if capture["depth"] == depth and capture["tag"] == tag
        ]
        for capture in completed:
            value = _normalise_text(" ".join(capture["parts"]))
            self.class_text.setdefault(capture["class"], []).append(value)
            self._captures.remove(capture)

        # Tolerate imperfectly nested HTML by closing back to the last matching tag.
        for index in range(len(self._tag_stack) - 1, -1, -1):
            if self._tag_stack[index][0] == tag:
                del self._tag_stack[index:]
                break


def _normalise_text(value: str) -> str:
    value = value.replace("\xa0", " ").replace("\u202f", " ")
    return re.sub(r"\s+", " ", value).strip()


def _page_text(html: str) -> tuple[str, dict[str, list[str]]]:
    parser = _VisibleHTMLParser()
    parser.feed(html or "")
    parser.close()
    return _normalise_text(" ".join(parser.text_parts)), parser.class_text


def _number_before_label(text: str, label_pattern: str) -> int | None:
    """Find a French-formatted integer immediately before a visible label."""
    pattern = re.compile(
        rf"(?<!\d)([0-9](?:[0-9\s\u00a0\u202f]*[0-9])?)\s*{label_pattern}(?!\w)",
        re.IGNORECASE,
    )
    match = pattern.search(text)
    if not match:
        return None
    digits = re.sub(r"\D", "", match.group(1))
    return int(digits) if digits else None


def _first_stat_block(blocks: dict[str, list[str]], class_name: str) -> str:
    values = blocks.get(class_name, [])
    return values[0] if values else ""


def _sum_play_counts(blocks: dict[str, list[str]]) -> int | None:
    """Sum the all-time per-game counters displayed on the public scores page."""
    values = blocks.get("played-games", [])
    if not values:
        return None

    counts: list[int] = []
    for block in values:
        for match in re.finditer(
            r"(?<!\d)([0-9](?:[0-9\s\u00a0\u202f]*[0-9])?)\s+parties\b",
            block,
            re.IGNORECASE,
        ):
            digits = re.sub(r"\D", "", match.group(1))
            if digits:
                counts.append(int(digits))

    return sum(counts) if counts else None


def parse_public_statistics(
    home_html: str,
    games_html: str,
    highscores_html: str = "",
) -> dict[str, int | None]:
    """Extract only statistics that Jadon renders on its public pages.

    The homepage publishes the game, player and today's-score counters.
    The games page publishes the current online count and today's plays.
    The scores page publishes an all-time play count for each visible game;
    their sum is the site's public all-time plays total.

    A missing label stays None rather than being guessed or replaced by 0.
    """
    home_text, home_blocks = _page_text(home_html)
    games_text, games_blocks = _page_text(games_html)
    _, scores_blocks = _page_text(highscores_html)

    hero_text = _first_stat_block(home_blocks, "hero-stats") or home_text
    games_stats_text = (
        _first_stat_block(games_blocks, "scores-stat-grid")
        or _first_stat_block(games_blocks, "games-stat-grid")
        or games_text
    )

    return {
        "registered_players": _number_before_label(hero_text, r"Joueurs"),
        "games_count": _number_before_label(hero_text, r"Jeux"),
        "scores_today": _number_before_label(
            hero_text, r"Scores\s+aujourd['’]hui"
        ),
        "online_count": _number_before_label(
            games_stats_text, r"Joueurs\s+(?:en\s+ligne|actifs)"
        ),
        "today_plays": _number_before_label(
            games_stats_text, r"Parties\s+aujourd['’]hui"
        ),
        "total_games_played": _sum_play_counts(scores_blocks),
    }


def is_jadon_page(html: str) -> bool:
    """Return whether the fetched HTML looks like a Jadon page."""
    text, _ = _page_text(html)
    return "jadon" in text.casefold() or "jadon.fr" in html.casefold()
