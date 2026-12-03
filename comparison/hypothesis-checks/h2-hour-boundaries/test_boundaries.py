# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Hand-built unit minute impulses and opposing moves test every clock boundary."""
import unittest
import numpy as np

from run import STEPS, independent_rv, rules, session_rv


class BoundaryTests(unittest.TestCase):
    def test_every_minute(self):
        # One path per location of a 1% log-price shock, otherwise flat.
        unit = .01*np.eye(60)[:,None,:]
        for k in STEPS:
            for q in range(k):
                for c in rules(k):
                    expected = np.ones(60)
                    if c == "literal_equal_59":
                        expected[-1] = 0
                    if c == "equal" and k>1:
                        expected[:q] = 0
                        expected[60-k+q:] = 0
                    np.testing.assert_array_equal(session_rv(unit,k,q,c),expected)
                    np.testing.assert_allclose(independent_rv(unit,k,q,c),expected)

    def test_cancelling_adjacent_returns(self):
        v=np.zeros((1,1,60))
        v[0,0,14:16]=[.01,-.01]
        # Phase 0 splits the pair at minute 15; phase 1 puts both in [1,16).
        np.testing.assert_allclose(session_rv(v,15,0,"full"),[np.sqrt(2)])
        np.testing.assert_allclose(session_rv(v,15,1,"equal"),[0])
        v[:]=0
        v[0,0,59]=.01
        for q in range(15):
            np.testing.assert_allclose(session_rv(v,15,q,"full"),[1])
            np.testing.assert_allclose(session_rv(v,15,q,"equal"),[0])


if __name__ == "__main__":
    unittest.main()
