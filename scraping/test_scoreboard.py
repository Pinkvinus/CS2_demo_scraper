import unittest

from utils.scrape_utils import get_players_from_match


class ScoreboardBanMarkerTest(unittest.TestCase):
    def test_reads_ban_markers_and_keeps_scoreboard_order(self):
        html = """
        <table id="match-scoreboard" class="scoreboard">
          <tbody>
            <tr class="player has-banned highlight">
              <td><a href="/match/99">Match link</a>
                  <a href="/player/100"><img alt="Avatar"></a>
                  <a href="/player/100"><span>First player</span></a></td>
            </tr>
            <tr class="has-banned-preview">
              <td><a href="/player/101">Second player</a></td>
            </tr>
          </tbody>
          <tbody>
            <tr class="has-banned"><td><a href="/match/99">Summary</a></td></tr>
          </tbody>
          <tbody>
            <tr class="has-banned">
              <td><a href="https://csstats.gg/player/200/csgo">Third player</a></td>
            </tr>
            <tr><td><a href="/player/201">Fourth player</a></td></tr>
          </tbody>
        </table>
        <table>
          <tbody><tr class="has-banned">
            <td><a href="/player/300">Unrelated player</a></td>
          </tr></tbody>
        </table>
        """
        self.assertEqual(get_players_from_match(html), [
            ("100", "First player", True),
            ("101", "Second player", False),
            ("200", "Third player", True),
            ("201", "Fourth player", False),
        ])

    def test_team_sections_need_no_separator_body(self):
        html = """
        <table id="match-scoreboard" class="scoreboard">
          <tbody><tr><td><a href="/player/100">First team</a></td></tr></tbody>
          <tbody><tr class="has-banned"><td><a href="/player/200?ref=match">
            Second team
          </a></td></tr></tbody>
        </table>
        """
        self.assertEqual(get_players_from_match(html), [
            ("100", "First team", False),
            ("200", "Second team", True),
        ])

    def test_missing_scoreboard_is_not_a_clean_result(self):
        with self.assertRaisesRegex(ValueError, "scoreboard"):
            get_players_from_match("<html><body>Page unavailable</body></html>")

    def test_reads_the_current_cs_stats_scoreboard_grid(self):
        html = """
        <div id="match-v2"><div id="match-scoreboard" class="content-tab">
          <div class="msb-scroll"><div class="msb">
            <div class="msb-row">
              <div class="msb-c msb-name"><span class="pl">
                <a class="nm" href="/player/100">First player</a>
                <span class="banflag" title="Ban"></span>
              </span></div>
            </div>
            <div class="msb-row">
              <div class="msb-c msb-name"><span class="pl">
                <a class="nm" href="/player/101">Second player</a>
              </span></div>
              <div class="msb-c"><span class="banflag"></span></div>
            </div>
          </div></div>
        </div></div>
        """
        self.assertEqual(get_players_from_match(html), [
            ("100", "First player", True),
            ("101", "Second player", False),
        ])

    def test_rejects_unrecognized_scoreboard_layout(self):
        with self.assertRaisesRegex(ValueError, "unknown layout"):
            get_players_from_match('<div id="match-scoreboard"></div>')


if __name__ == "__main__":
    unittest.main()
