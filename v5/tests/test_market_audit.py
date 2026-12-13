# OpenAI Codex (https://openai.com/codex/).
"""ACF study simulation checks. Authored with OpenAI Codex for the FinMath study."""
import unittest
import numpy as np
from market import simulate, simulate_batch


CFG = dict(daily_phi=.4,daily_log_sd=.2,news_df=6.,news_scale=1.1)
CHANNELS = ("new_info","old_gap","trend","client","hedge")


class MarketAudit(unittest.TestCase):
    def test_baseline_matches_frozen_v4(self):
        expected = [-.0007742339851937385,-.000518866980399133,
                    .0007753806704263292,-.00034929678536774244,.001463194685435631]
        args = (375,1.,0,False,.0006,1)
        simple = simulate(*args,volatility_model=CFG)
        audit = simulate(*args,volatility_model=CFG,audit=True)
        np.testing.assert_array_equal(simple["returns"],audit["returns"])
        np.testing.assert_allclose(simple["returns"][2,-5:],expected,atol=1e-13,rtol=0)
        self.assertTrue(set(CHANNELS).isdisjoint(simple))

    def test_channels_reconstruct_each_return_and_its_lagged_covariance(self):
        audit = simulate_batch([375,84],.5,-1,True,.0006,volatility_model=CFG,
                               news_pass=.4,trend_factor=.5,client_factor=.8,audit=True)
        r = audit["returns"]
        np.testing.assert_allclose(sum(audit[k] for k in CHANNELS),r,atol=1e-14,rtol=0)
        xs = r[:,:,:-1].ravel()
        # Only use adjacent pairs within the same simulated day.
        def lag_cov(y):
            ys = y[:,:,1:].ravel()
            return np.mean((xs-xs.mean())*(ys-ys.mean()))
        self.assertAlmostEqual(sum(lag_cov(audit[k]) for k in CHANNELS),lag_cov(r),places=17)

    def test_old_gap_uses_pre_news_pre_trade_state(self):
        w = .67
        result = simulate(90,1.,0,False,.0006,1,volatility_model=CFG,
                          news_pass=w,audit=True)
        a = np.average(np.linspace(.55,.95,40),weights=np.linspace(.7,1.3,40))
        eps = result["new_info"]/(a+w*(1-a))
        predicted = result["old_gap"][:,:-1]+a*(eps[:,:-1]-result["returns"][:,:-1])
        np.testing.assert_allclose(predicted,result["old_gap"][:,1:],atol=1e-14,rtol=0)

    def test_full_public_news_and_flow_ablations(self):
        solo = simulate(90,1.,0,False,.0006,1,volatility_model=CFG,
                        news_pass=1.,trend_factor=0.,client_factor=0.,audit=True)
        np.testing.assert_allclose(solo["returns"],solo["new_info"],atol=1e-14,rtol=0)
        for k in ("client","trend","hedge"):
            np.testing.assert_array_equal(solo[k],0)
        with self.assertRaises(ValueError):
            simulate(90,1.,0,False,.0006,1,news_pass=1.1)


if __name__ == "__main__":
    unittest.main()
