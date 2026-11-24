"""Checks on the v4 stochastic driver and isolation of the frozen v3 path.
Authored with OpenAI Codex for the FinMath study. Run inside the portable v4 directory.
"""
import unittest

import numpy as np

if __package__:
    from .market import _daily_scales, _news_quantiles, simulate, simulate_batch
else:
    from market import _daily_scales, _news_quantiles, simulate, simulate_batch


class StochasticDrivers(unittest.TestCase):
    def test_gaussian_neutral_path_preserves_v3(self):
        # Values recorded from the frozen v3 code on the same seed/configuration.
        expected = [.00033163853725751553, .0001265508147124482,
                    .0007545048932661, .00014371659714314]
        neutral = simulate(17,1.,-1,True,.0005)
        np.testing.assert_allclose(neutral["returns"][1,:4], expected,
                                   atol=1e-13,rtol=0)
        np.testing.assert_array_equal(neutral["daily_scale"],1.)

    def test_stationary_log_state_and_variance_normalization(self):
        phi,sd = .60,.28
        multipliers = _daily_scales(range(4096),phi,sd)
        z = np.log(multipliers)+sd**2
        self.assertAlmostEqual(np.std(z[:,0]),sd,delta=.012)
        self.assertAlmostEqual(np.std(z[:,-1]),sd,delta=.012)
        self.assertAlmostEqual(np.corrcoef(z[:,:-1].ravel(),z[:,1:].ravel())[0,1],
                               phi,delta=.035)
        self.assertAlmostEqual(np.mean(multipliers**2),1.,delta=.035)

    def test_students_t_extremes_and_moments(self):
        z=np.random.default_rng(937).normal(size=100_000)
        t=_news_quantiles(z,7.)
        np.testing.assert_array_equal(np.signbit(t),np.signbit(z))
        self.assertAlmostEqual(float(t.std()),1.,delta=.025)
        self.assertGreater(np.quantile(t,.999),np.quantile(z,.999))
        with self.assertRaises(ValueError):
            simulate(12,1.,1,True,.0006,volatility_model={"news_df":2.})

    def test_exogenous_volatility_shared_across_treatments(self):
        params={"daily_phi":.60,"daily_log_sd":.28,"news_df":7.,"news_scale":1.1}
        rep=simulate_batch([13,17],.5,-1,True,.0006,volatility_model=params)
        control=simulate(17,2.,1,False,.0006,volatility_model=params)
        np.testing.assert_array_equal(rep["daily_scale"][1],control["daily_scale"])
        self.assertTrue(np.all(np.isfinite(rep["returns"])))
        self.assertLess(max(rep["cash_error"]),1e-5)
        self.assertLess(max(rep["shares_error"]),1e-7)


if __name__ == "__main__":
    unittest.main()
