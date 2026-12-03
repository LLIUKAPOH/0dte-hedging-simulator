# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Checks for signs, selection and vectorized paired resampling."""
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np

spec = spec_from_file_location("grid_summary", Path(__file__).with_name("summarize.py"))
summary = module_from_spec(spec)
spec.loader.exec_module(summary)


class ScheduleInference(unittest.TestCase):
    def test_signs_ties_threshold_and_adjustment(self):
        tied = summary.describe(np.zeros(256))
        self.assertEqual((tied["ties"], tied["p"], tied["fraction"]), (256, 1., None))
        zero_excluded = summary.describe(np.array([0.] * 253 + [-.01, -.02, .01]))
        self.assertEqual((zero_excluded["wins"], zero_excluded["losses"], zero_excluded["p"]),
                         (2, 1, 1.))
        self.assertEqual((zero_excluded["lower_001"], zero_excluded["higher_001"]), (1, 0))
        strong = summary.describe(np.ones(256) * -.04)
        summary.adjust([tied, strong])
        self.assertEqual((tied["direction"], strong["direction"]), ("inconclusive", "lower"))
        self.assertAlmostEqual(strong["p_holm"] / strong["p"], 2.)

    def test_selection(self):
        def status(directions):
            rows = [dict(reference=h, direction=d) for h, d in zip(summary.ALTERNATIVES, directions)]
            return summary.classify(rows, -.002)
        self.assertEqual(status(["lower"]*3)["winner"], "3")
        self.assertEqual(status(["lower", "inconclusive", "lower"])["winner"], "unresolved")
        result = status(["higher", "inconclusive", "higher"])
        self.assertEqual((result["winner"], result["better_than_3"], result["below_fixed_mean"]),
                         ("other", "1 15", 1))

    def test_weighted_bootstrap_matches_seed_resamples(self):
        delta = np.array([-.04, .03, -.02, .08, .02])
        weights = summary.bootstrap_weights(len(delta), 150)
        rows = [{}, {}]
        summary.intervals(rows, [delta, -delta], weights)
        draws = np.random.default_rng(20261122).integers(len(delta), size=(150, len(delta)))
        for sign, result in zip([1, -1], rows):
            expected = np.quantile((sign*delta[draws]).mean(axis=1), [.025, .975])
            np.testing.assert_allclose([result["ci_low"], result["ci_high"]], expected, atol=1e-14)


if __name__ == "__main__":
    unittest.main()
