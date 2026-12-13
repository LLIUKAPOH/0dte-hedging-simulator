# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Train/holdout boundary and locked candidate-selection checks. OpenAI Codex."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from support.fit_v4 import ROOT, estimate_state, load_training, select_family, tail_profile


class V4Fit(unittest.TestCase):
    def test_blocked_rule_requires_two_wins_and_material_improvement(self):
        self.assertEqual(select_family([[1., .8, .87, .93], [1., .73, .81, .99]])[0], 5.)
        self.assertIsNone(select_family([[1., .1, 1., 1.], [1., 1.1, 1.2, 1.2]])[0])
        self.assertIsNone(select_family([[1., .97, .99, 1.], [1., .95, .99, 1.]])[0])

    def test_tail_residuals_remove_both_scales(self):
        rng = np.random.default_rng(91)
        base = rng.normal(size=(12,390))
        profile = np.linspace(.5, 1.5, 13)
        scaled = base*np.repeat(profile, 30)*np.exp(rng.normal(size=(12,1)))
        self.assertEqual(tail_profile(base, np.ones(13)), tail_profile(scaled, profile))

    def test_no_holdout_values_enter_fit(self):
        # Synthetic 64-session fixture; works even in an offline release archive.
        from datetime import date, timedelta
        start = date(2022, 7, 1)
        weekdays = [start+timedelta(days=i) for i in range(92)]
        days = [d.isoformat() for d in weekdays if d.weekday()<5 and d.isoformat() not in
                ("2022-07-04", "2022-09-05")]
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder)/"returns.csv"
            with dest.open("w") as out:
                out.write("date,minute,log_return,split\n")
                for j,day in enumerate(days):
                    for i in range(390):
                        out.write(f"{day},{i},{(1+j)*(-1)**i/1000000},train\n")
            dates, orig = load_training(dest)
            with dest.open("a") as out:
                out.write("2022-10-03,0,SHOULD_NEVER_BE_PARSED,holdout\n")
            dates2, changed = load_training(dest)
        self.assertEqual(dates, dates2)
        np.testing.assert_array_equal(orig, changed)
        self.assertGreater(estimate_state(orig)["minute_sigma"], 0)


if __name__ == "__main__":
    unittest.main()
