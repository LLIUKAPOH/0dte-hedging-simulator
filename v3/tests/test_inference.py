# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Analysis regression checks. Code: OpenAI Codex, 2026-11-22."""
import unittest
import numpy as np
from inference import holm, realized_vols, sign_test

class InferenceTests(unittest.TestCase):
    def test_holm_unsorted_and_monotonicity(self):
        np.testing.assert_allclose(holm([.04,.01,.03]),[.06,.03,.06])
    def test_hour_boundaries_and_day_units(self):
        r=np.zeros((1,3,390))
        r[:,:,329]=.03
        r[:,:,330]=-.04
        v=realized_vols(r)
        np.testing.assert_allclose([v[k][0] for k in ("previous","last","day")],[3,4,5])
    def test_ties_in_sign_test(self):
        result=sign_test([0,-1,-2,-3])
        self.assertEqual(result["ties"],1)
        self.assertEqual(result["p"],.125)
