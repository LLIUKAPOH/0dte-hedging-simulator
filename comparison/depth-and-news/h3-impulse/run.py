# OpenAI Codex (https://openai.com/codex/).
"""Export six matched response paths per seed. Prepared with OpenAI Codex."""
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

import numpy as np

from market_impulse import DAYS, FORK_MINUTE, MINUTES, simulate_batch
from market_frequency import simulate_batch as reference_batch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "v5"))
from settings import fitted

SEEDS = np.arange(45_000_000, 45_000_256)
RULES = ["observed", "filtered"]
SIGNS = [0, 1, -1]


def reference_checks(params):
    # The impulse engine with intervention disabled reproduces the source engine
    # for both signal rules, all recorded quantities and all observed minutes.
    for filtered in (False, True):
        expected = reference_batch([901, 902], filter_impact=filtered, **params)
        actual = simulate_batch([901, 902], filter_impact=filtered, **params)
        assert expected.keys() == actual.keys()
        for key in expected:
            np.testing.assert_array_equal(actual[key], expected[key], err_msg=key)


def simulate_arms(seeds, params):
    paths = np.empty((len(seeds), len(RULES), len(SIGNS), MINUTES-FORK_MINUTE))
    # Independent reference with all ordinary v5 shocks through all four days.
    baseline = reference_batch(seeds, filter_impact=False, **params)
    reactions = np.linspace(.55, .95, 40)
    old_gap_response = np.average(reactions, weights=np.linspace(.7, 1.3, 40))
    news_response = old_gap_response + params["news_pass"]*(1-old_gap_response)
    fork_state = None
    for rule_index, rule in enumerate(RULES):
        for sign_index, sign in enumerate(SIGNS):
            result = simulate_batch(seeds, filter_impact=(rule == "filtered"),
                                    pulse_sign=sign, **params)
            np.testing.assert_array_equal(result["returns"][:, :-1], baseline["returns"][:, :-1])
            np.testing.assert_array_equal(result["returns"][:, -1, :FORK_MINUTE],
                                          baseline["returns"][:, -1, :FORK_MINUTE])
            if fork_state is None:
                fork_state = result["fork_state"]
                amplitude = result["amplitude"]
            else:
                np.testing.assert_array_equal(result["fork_state"], fork_state)
                np.testing.assert_array_equal(result["amplitude"], amplitude)
            if result["cash_error"].max() > 1e-4 or result["shares_error"].max() > 1e-6:
                raise ArithmeticError("cash or share conservation failure")
            paths[:, rule_index, sign_index] = result["returns"][:, -1, FORK_MINUTE:]
            for channel in ("client", "new_info"):
                actual = result[channel][:, -1, FORK_MINUTE:]
                expectation = np.zeros_like(actual)
                if channel == "new_info":
                    expectation[:, 0] = sign*news_response*amplitude
                np.testing.assert_allclose(actual, expectation, atol=1e-16, rtol=1e-13)
        for index in (1, 2):
            first = paths[:, rule_index, index, 0] - paths[:, rule_index, 0, 0]
            np.testing.assert_allclose(first, SIGNS[index]*amplitude*news_response, atol=3e-15, rtol=0)
    if not np.all(np.isfinite(paths)) or not np.all(amplitude > 0):
        raise ValueError("invalid returns or shock scale")
    return paths, amplitude


def main():
    fit, vol_model, news_pass = fitted()
    params = dict(depth=1., gamma_sign=1, rebalance=True, minute_sigma=fit["minute_sigma"],
                  seasonality=fit["seasonality"], volatility_model=vol_model, news_pass=news_pass,
                  audit=True)
    reference_checks(params)
    chunks = [simulate_arms(SEEDS[i:i+32], params) for i in range(0, len(SEEDS), 32)]
    data, amplitudes = zip(*chunks)
    with NamedTemporaryFile(dir=HERE, delete=False) as out:
        np.savez_compressed(out, seeds=SEEDS, rules=RULES, signs=SIGNS, returns=np.concatenate(data),
                            amplitude=np.concatenate(amplitudes), fork_day=DAYS,
                            fork_minute=FORK_MINUTE)
    Path(out.name).replace(HERE / "paths.npz")


if __name__ == "__main__":
    main()
