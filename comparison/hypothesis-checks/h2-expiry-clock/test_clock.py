# OpenAI Codex (https://openai.com/codex/).
"""Regression checks for the research-only hedge clock. Prepared with OpenAI Codex."""
from pathlib import Path
import sys
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2] / "v5"), str(HERE.parents[1] / "hedge-frequency-and-rv/h3-frequency")]
from market import simulate as original
from market_frequency import simulate


class ClockTests(unittest.TestCase):
    def test_normal_clock_matches_release(self):
        args = (42, .5, -1, True, .0005)
        a, b = original(*args), simulate(*args, hedge_clock_floor=1)
        self.assertEqual(a.keys(), b.keys())
        for key in a:
            np.testing.assert_array_equal(a[key], b[key])

    def test_clock_only_changes_dynamic_market(self):
        for dynamic in (False, True):
            args = (42, .5, -1, dynamic, .0005)
            a, b = simulate(*args), simulate(*args, hedge_clock_floor=120)
            self.assertEqual(np.any(a["returns"] != b["returns"]), dynamic)

    def test_bad_clock_bounds(self):
        for invalid in (0, 391, 1.5, True):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                simulate(42, .5, -1, True, .0005, hedge_clock_floor=invalid)
