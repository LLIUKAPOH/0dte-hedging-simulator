# OpenAI Codex (https://openai.com/codex/).
"""Tests of the time aggregation used in the RV sampling study. Prepared with OpenAI Codex."""
import unittest

import numpy as np

from run import daily_rv
from inference import realized_vols


class SamplingTests(unittest.TestCase):
    def test_minute_matches_release(self):
        r = np.random.default_rng(52).normal(0, .0005, size=(4, 3, 390))
        np.testing.assert_array_equal(daily_rv(r, 1).mean(axis=1), realized_vols(r)["day"])

    def test_reversal_cancels_only_inside_a_block(self):
        r = np.zeros((1, 2, 390))
        r[0, 0, :2] = [.01, -.01]
        r[0, 1, 4:6] = [.01, -.01]
        np.testing.assert_allclose(daily_rv(r, 1), [[np.sqrt(2)] * 2])
        np.testing.assert_allclose(daily_rv(r, 5), [[0, np.sqrt(2)]])
        np.testing.assert_array_equal(daily_rv(r, 15), [[0, 0]])

    def test_two_sessions_keep_their_opening_boundary(self):
        r = np.zeros((1, 2, 390))
        r[0, 0, -1] = -.01
        r[0, 1, 0] = .01
        np.testing.assert_allclose(daily_rv(r, 15), [[1, 1]])
