# OpenAI Codex (https://openai.com/codex/).
"""Regression tests for rare paired changes in stabilization. Prepared with OpenAI Codex."""
import unittest

import numpy as np

from run import adjust_pair_table, paired_stabilization


class PairedStabilizationTests(unittest.TestCase):
    def test_four_losses(self):
        before = np.r_[-np.ones(13), np.ones(51)]
        after = np.r_[-np.ones(9), np.ones(55)]
        result = paired_stabilization(before, after)
        self.assertEqual((result["gained"], result["lost"], result["concordant"]), (0, 4, 60))
        self.assertEqual(result["difference_pp"], -6.25)
        self.assertEqual(result["p_exact"], .125)
        self.assertLess(result["conservative_ci95_low_pp"], 0.)
        self.assertGreater(result["conservative_ci95_high_pp"], 0.)

    def test_identical_classifications(self):
        result = paired_stabilization([-1., 0., 1.], [-2., 1., 0.])
        self.assertEqual(result["concordant"], 3)
        self.assertEqual(result["p_exact"], 1.)
        self.assertEqual(result["difference_pp"], 0.)
        self.assertLess(result["conservative_ci95_low_pp"], 0.)
        self.assertGreater(result["conservative_ci95_high_pp"], 0.)

    def test_incompatible_pairs(self):
        for before, after in [([1.], [1., 2.]), ([np.nan], [1.]), ([], [])]:
            with self.assertRaises(ValueError):
                paired_stabilization(before, after)

    def test_holm_adjustment(self):
        rows = [dict(p_exact=x) for x in [1., .125, .001953125]]
        adjust_pair_table(rows)
        self.assertEqual([row["p_holm"] for row in rows], [1., .25, .005859375])
        self.assertEqual({row["holm_family_size"] for row in rows}, {3})
