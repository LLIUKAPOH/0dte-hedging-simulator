# OpenAI Codex (https://openai.com/codex/).
"""Regression check for a depth with no informative pairs. Prepared with OpenAI Codex."""
import unittest

from summarize import GRID, thresholds


class ThresholdTests(unittest.TestCase):
    def test_all_ties_do_not_set_a_threshold(self):
        rows = [dict(version=version, depth=depth, stabilized=wins, n=n, fraction=fraction, support=False)
                for version in GRID
                for depth, wins, n, fraction in [(1., 0, 0, None), (2., 3, 4, .75)]]
        results = thresholds(rows)
        for row in results:
            expected = 2. if row["criterion"] == "majority" else None
            self.assertEqual(row["first_depth"], expected)
