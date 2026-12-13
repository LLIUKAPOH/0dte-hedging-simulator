# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Short regression checks for auction clearing, hedging direction, and alignment.
Authored with OpenAI Codex for the FinMath study.
"""
import unittest
import numpy as np
from market import bs, _clearing_orders, simulate, simulate_batch


class Pricing(unittest.TestCase):
    def test_delta_gamma_and_parity(self):
        for kind in ("call","put"):
            p,d,g = bs(100.,103.,.25,.2,kind,.04)
            up, down = [bs(s,103.,.25,.2,kind,.04)[0] for s in (100.01,99.99)]
            self.assertAlmostEqual(float((up-down)/.02),float(d),places=6)
            self.assertAlmostEqual(float((up+down-2*p)/.01**2),float(g),places=6)
        c = bs(100.,103.,.25,.2,"call",.04)[0]
        p = bs(100.,103.,.25,.2,"put",.04)[0]
        self.assertAlmostEqual(float(c-p),100.-103.*np.exp(-.01))

    def test_expiry(self):
        np.testing.assert_equal(bs([99,100,101],100,0,.2)[0],[0,0,1])


class Market(unittest.TestCase):
    def test_clearing(self):
        net_buy = np.array([[25.],[-8.]])
        impact,filled = _clearing_orders(np.zeros((2,2)),np.array([50.,50.]),net_buy)
        np.testing.assert_allclose(impact,[.25,-.08])
        np.testing.assert_allclose(filled.sum(axis=1),0)
        self.assertTrue(np.all(filled[:,-1] == net_buy[:,0]))

    def test_seasonality_scales_news(self):
        args=(321,1.,-1,False,.0005,1)
        base=simulate(*args)["returns"]
        np.testing.assert_array_equal(base,simulate(*args,seasonality=np.ones(13))["returns"])
        profile=np.ones(13)
        profile[-1]=3.
        seasonal=simulate(*args,seasonality=profile)["returns"]
        self.assertGreater(np.std(seasonal[:,-30:]),np.std(base[:,-30:]))
        with self.assertRaises(ValueError):
            simulate(*args,seasonality=[-1]*13)

    def test_version_progression(self):
        baseline=simulate(123,1.,1,True,.0005,version=1)
        static=simulate(123,1.,1,True,.0005,version=2)
        np.testing.assert_array_equal(baseline["returns"],static["returns"])
        np.testing.assert_array_equal(baseline["dealer_pnl"],0.)
        self.assertTrue(np.all(static["option_pnl"]!=0.))
        self.assertTrue(np.all(static["dealer_pnl"]!=0.))

    def test_batch_conservation_and_control(self):
        batch=simulate_batch([1,9],1.,-1,True,.00045)
        lone=simulate(9,1.,-1,True,.00045)
        np.testing.assert_allclose(batch["returns"][1],lone["returns"],atol=1e-12)
        self.assertEqual(lone["returns"].shape,(3,390))
        self.assertLess(max(batch["cash_error"]),1e-5)
        self.assertLess(max(batch["shares_error"]),1e-7)
        self.assertTrue(np.any(lone["hedge_flow"][:,1:]!=0))
        static=simulate(1,1.,-1,False,.00045)
        np.testing.assert_allclose(static["hedge_flow"],0)
        self.assertGreater(np.max(abs(batch["returns"][0]-static["returns"])),1e-6)


if __name__ == "__main__":
    unittest.main()
