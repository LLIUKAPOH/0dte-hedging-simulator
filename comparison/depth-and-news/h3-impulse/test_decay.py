# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Check the threshold and censoring conventions used in the impulse study."""
import unittest

import numpy as np

from summarize import HORIZON, trajectory_metrics


class DecayTests(unittest.TestCase):
    def test_exact_threshold_counts_as_quiet(self):
        path = np.zeros(HORIZON)
        path[:4] = [1, .1, -.08, .05]
        measured = trajectory_metrics(path)
        self.assertEqual(measured["settling"], 3)
        self.assertEqual(measured["first_quiet"], 3)
        self.assertEqual(measured["reversals"], 1)

    def test_rebound_and_censoring(self):
        path = np.zeros(HORIZON)
        path[0] = 1
        path[-1] = -.06
        measured = trajectory_metrics(path)
        self.assertEqual(measured["first_quiet"], 1)
        self.assertEqual(measured["rebound"], 1)
        self.assertEqual(measured["settling"], 120)
        self.assertEqual(measured["censored"], 1)

    def test_short_final_quiet_window(self):
        path = np.ones(HORIZON)
        path[-1] = 0
        measured = trajectory_metrics(path)
        self.assertEqual(measured["first_quiet"], 120)
        self.assertEqual(measured["settling"], 119)
        self.assertEqual(measured["censored"], 0)
