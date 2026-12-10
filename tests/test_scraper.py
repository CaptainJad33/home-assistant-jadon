"""Regression tests for the Jadon public statistics parser."""

import importlib.util
import unittest
from pathlib import Path


SCRAPER_PATH = Path(__file__).parents[1] / "custom_components" / "jadon" / "scraper.py"
SPEC = importlib.util.spec_from_file_location("jadon_scraper", SCRAPER_PATH)
assert SPEC and SPEC.loader
scraper = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scraper)


class JadonScraperTests(unittest.TestCase):
    def test_extracts_play_counters_from_current_catalogue_labels(self):
        home = """
        <html><body>
          <nav>0 en ligne</nav>
          <main><strong>8Jeux</strong><strong>53Joueurs</strong>
          <strong>17Scores aujourd'hui</strong></main>
        </body></html>
        """
        games = """
        <html><body>
          <h1>Jeux</h1>
          <div>8 Jeux</div>
          <div>7 665 Parties jouées</div>
          <div>17 Aujourd’hui</div>
          <div>0 Joueurs en ligne</div>
        </body></html>
        """
        result = scraper.parse_public_statistics(home, games)
        self.assertEqual(result["games_count"], 8)
        self.assertEqual(result["online_count"], 0)
        self.assertEqual(result["registered_players"], 53)
        self.assertEqual(result["today_plays"], 17)
        self.assertEqual(result["total_games_played"], 7665)
        self.assertEqual(result["scores_today"], 17)

    def test_extracts_online_usernames_with_nested_tags(self):
        games = """
        <footer>
          <ul class="online-users">
            <li><a href="/profile.php?id=1">Captain<span>Jad</span></a></li>
            <li><a href="/profile.php?id=2">Joueur &amp; Ami</a></li>
          </ul>
        </footer>
        """
        result = scraper.parse_public_statistics("", games)
        self.assertTrue(result["online_players_list_found"])
        self.assertEqual(result["online_players"], ["CaptainJad", "Joueur & Ami"])

    def test_deduplicates_usernames_without_case_sensitivity(self):
        games = """
        <ul class="online-users">
          <li><a>CaptainJad</a></li>
          <li><a>captainjad</a></li>
        </ul>
        """
        result = scraper.parse_public_statistics("", games)
        self.assertEqual(result["online_players"], ["CaptainJad"])

    def test_distinguishes_empty_list_from_missing_list(self):
        empty = scraper.parse_public_statistics("", '<ul class="online-users"></ul>')
        missing = scraper.parse_public_statistics("", "<footer>Pas de liste</footer>")
        self.assertTrue(empty["online_players_list_found"])
        self.assertEqual(empty["online_players"], [])
        self.assertFalse(missing["online_players_list_found"])

    def test_missing_counter_stays_none(self):
        result = scraper.parse_public_statistics("<main>Bienvenue</main>", "<main>Jeux</main>")
        self.assertIsNone(result["total_games_played"])
        self.assertIsNone(result["today_plays"])

    def test_ignores_script_text(self):
        text = scraper._page_text("<script>999 Parties jouées</script><p>7 665 Parties jouées</p>")
        self.assertNotIn("999", text)
        self.assertIn("7 665", text)


if __name__ == "__main__":
    unittest.main()
