# OpenAI Codex (https://openai.com/codex/).
"""Regression and saved-panel checks. Implementation generated with OpenAI Codex."""
import csv
import unittest

import numpy as np
from scipy.stats import binomtest

from summarize import direction, prior
from run import DEPTHS, HERE, SEEDS, SIGNS, STEPS, mean_rv, read_panel


class SignedPanelTests(unittest.TestCase):
    def test_block_sums_and_session_boundaries(self):
        returns = np.zeros((1, 3, 390))
        returns[0, 0, :4] = [.01, -.01, .02, -.02]
        returns[0, 1, -1] = -.03
        returns[0, 2, 0] = .01
        self.assertAlmostEqual(mean_rv(returns, 3)[0], (np.sqrt(8) + 3 + 1) / 3)
        self.assertAlmostEqual(mean_rv(returns, 5)[0], 4 / 3)
        self.assertAlmostEqual(mean_rv(returns, 15)[0], 4 / 3)

    def test_total_ties(self):
        row = prior.describe(np.zeros(3), np.array([[0, 1, 2]]), "two-sided")
        self.assertEqual((row["nonzero"], row["ties"], row["fraction"], row["p"]), (0, 3, None, 1))
        self.assertEqual(direction(row, row["p"]), "inconclusive")

    def test_saved_summary_against_all_pairs(self):
        panel = read_panel()
        with (HERE / "summary.csv").open() as src:
            summary = list(csv.DictReader(src))
        keys = {(int(r["gamma"]), float(r["depth"]), int(r["hedge"]), int(r["rv_minutes"])) for r in summary}
        expected = {(g, d, h, k) for g in SIGNS for d in DEPTHS for h in STEPS for k in STEPS}
        self.assertEqual(keys, expected)
        self.assertEqual(len(summary), len(expected))
        for r in summary:
            g, d, h, k = int(r["gamma"]), float(r["depth"]), int(r["hedge"]), int(r["rv_minutes"])
            delta = np.array([panel[g, d, s, k][1 + STEPS.index(h)] - panel[g, d, s, k][0] for s in SEEDS])
            w, l = int((delta < 0).sum()), int((delta > 0).sum())
            self.assertEqual((int(r["wins"]), int(r["losses"]), int(r["ties"])), (w, l, len(SEEDS)-w-l))
            self.assertEqual(float(r["mean_pp"]), delta.mean())
            self.assertEqual(float(r["p"]), binomtest(w, w+l).pvalue if w+l else 1.)
        # Independently implement step-down adjustment in sorted p order.
        ordered = sorted(summary, key=lambda r: float(r["p"]))
        last = 0.
        for index, r in enumerate(ordered):
            last = min(1., max(last, (len(ordered) - index) * float(r["p"])))
            self.assertAlmostEqual(float(r["p_holm"]), last, places=14)
            wanted = "inconclusive" if last >= .05 else ("lower" if int(r["wins"]) > int(r["losses"]) else "higher")
            self.assertEqual(r["direction"], wanted)


if __name__ == "__main__":
    unittest.main()
