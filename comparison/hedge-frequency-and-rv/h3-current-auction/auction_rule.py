# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Contemporaneous clearing for a single call series with long-gamma dealers."""

import numpy as np
from scipy.special import ndtr


def solve_current_delta(other_flow, total_slope, units, inventory, log_moneyness, w):
    """Return the log-price move and the call delta at that auction's price.

    Each array holds one value per simulated market. ``other_flow`` is the sum
    of the providers' intercepts and all non-dealer market orders, in shares.
    ``total_slope`` is the sum of the providers' slopes in shares per log move.
    ``units`` and ``inventory`` are the dealers' aggregate signed call exposure
    and pre-auction stock position. ``log_moneyness`` uses the previous spot.
    ``w`` is the pre-auction volatility times the square root of time remaining,
    in consistent units. Price alone changes inside the root solve.
    """
    other_flow, inventory, log_moneyness, w = np.broadcast_arrays(
        other_flow, inventory, log_moneyness, w
    )
    if not np.isfinite(total_slope) or total_slope <= 0:
        raise ValueError("Expected positive finite total_slope")
    if not np.isfinite(units) or units < 0:
        raise ValueError("The monotone solver requires nonnegative call exposure")
    if np.any(w <= 0) or not np.isfinite([other_flow, inventory, log_moneyness, w]).all():
        raise ValueError("Expected finite auction inputs and positive volatility horizon")

    # Dealer demand at move x is -units * delta(x) - inventory. Equating
    # total demand to zero gives x + impact * delta(x) = upper_move.
    # Its left side increases strictly, and 0 <= delta(x) <= 1 brackets x.
    upper_move = (other_flow - inventory) / total_slope
    impact = units / total_slope
    lower = upper_move - impact
    upper = upper_move
    for _ in range(50):
        move = lower + (upper - lower) / 2
        delta = ndtr((log_moneyness + move) / w + 0.5 * w)
        below_root = move - upper_move + impact * delta < 0
        lower = np.where(below_root, move, lower)
        upper = np.where(below_root, upper, move)
    move = lower + (upper - lower) / 2
    delta = ndtr((log_moneyness + move) / w + 0.5 * w)
    return move, delta
