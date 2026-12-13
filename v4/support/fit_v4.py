# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Train-only calibration of the v4 public-news process.

Written with OpenAI Codex, 2026-11-22. Model selection, diagnostics and seed
policy: FIT_PROTOCOL.md. Input data provenance: data/README.md.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import numpy as np

from market import MINUTES, simulate_batch


ROOT = Path(__file__).resolve().parents[1]
CUTOFF = "2022-10-01"
FAMILIES = (None, 5.0, 8.0, 12.0)
Z_LEVELS = (2, 3, 4)


def load_training(path):
    """Read chronological rows up to Sep 30; consume no post-cutoff returns."""
    by_day = {}
    with path.open(newline="") as source:
        rows = csv.DictReader(source)
        for row in rows:
            day = row["date"]
            if day >= CUTOFF:
                break
            if row["split"] != "train" or day < "2022-07-01":
                raise ValueError(f"Unexpected training label or date: {day}")
            stream = by_day.setdefault(day, [])
            if int(row["minute"]) != len(stream):
                raise ValueError(f"Missing or unordered return in session {day}")
            stream.append(float(row["log_return"]))
    dates = list(by_day)
    if (len(dates) != 64 or dates != sorted(dates) or dates[0] != "2022-07-01"
            or dates[-1] != "2022-09-30" or any(len(r) != MINUTES for r in by_day.values())):
        raise ValueError("Expected exactly 64 chronological, complete SPY training sessions")
    returns = np.array(list(by_day.values()))
    if not np.isfinite(returns).all():
        raise ValueError("Nonfinite training return")
    return dates, returns


def rms(x, axis=None):
    return np.sqrt(np.mean(np.square(x), axis=axis))


def estimate_state(training):
    intraday = rms(training.reshape(-1, 13, 30), axis=(0, 2))
    if np.any(intraday <= 0):
        raise ValueError("Degenerate intraday profile")
    daily = np.log(rms(training, axis=1))
    if not np.isfinite(daily).all():
        raise ValueError("Nonpositive daily RMS")
    x = daily[:-1] - daily[:-1].mean()
    y = daily[1:] - daily[1:].mean()
    ss = np.dot(x, x)
    raw_phi = float(np.dot(x, y) / ss) if ss > 0 else 0.
    return {
        "minute_sigma": float(training.std(ddof=1)),
        "seasonality": (intraday/rms(intraday)).tolist(),
        "daily_phi": float(np.clip(raw_phi, 0., .97)),
        "daily_log_sd": float(daily.std(ddof=1)),
        "raw_phi": raw_phi,
        "training_rms": float(rms(training)),
    }


def option_free(seeds, state, scale, df):
    model = dict(daily_phi=state["daily_phi"], daily_log_sd=state["daily_log_sd"],
                 news_scale=scale, news_df=df)
    samples = simulate_batch(seeds, 1., 0, False, state["minute_sigma"], version=1,
                             seasonality=state["seasonality"], volatility_model=model)
    return samples["returns"].reshape(-1, MINUTES)


def calibrate_news_amplitude(state, seed_base):
    seeds = range(seed_base, seed_base+24)
    trace = []
    def current(amplitude):
        value = float(rms(option_free(seeds, state, amplitude, None)))
        trace.append({"news_scale": amplitude, "simulated_minute_rms": value})
        return value

    low, high = .2, 2.5
    target = state["training_rms"]
    if not current(low) < target < current(high):
        raise ValueError("Predeclared amplitude bracket does not contain the empirical RMS")
    for _ in range(8):
        mid = (low+high)/2
        if current(mid) < target:
            low = mid
        else:
            high = mid
    return (low+high)/2, trace


def tail_profile(days, seasonality):
    descaled = days/np.repeat(seasonality, 30)
    daily = rms(descaled, axis=1)
    if np.any(daily == 0):
        raise ValueError("Tail comparison requires nonconstant sessions")
    z = np.abs(descaled / daily[:, None])
    counts = [int(np.sum(z > c)) for c in Z_LEVELS]
    return dict(minutes=z.size, thresholds=list(Z_LEVELS), counts=counts,
                rates=[(n+.5)/(z.size+1) for n in counts])


def tail_score(candidate, observed):
    return float(np.mean(np.abs(np.log(candidate["rates"]) - np.log(observed["rates"]))))


def select_family(fold_scores):
    totals = np.array(fold_scores).mean(axis=0)
    best = min(range(1, len(FAMILIES)), key=lambda j: (totals[j], -FAMILIES[j]))
    wins_both = all(row[best] < row[0] for row in fold_scores)
    accepted = wins_both and totals[best] <= 0.9*totals[0]
    return (FAMILIES[best] if accepted else None), {
        "families": list(FAMILIES), "mean_fold_scores": totals.tolist(),
        "best_student_df": FAMILIES[best], "best_student_wins_both": bool(wins_both),
        "best_student_relative_improvement": float(1-totals[best]/totals[0]) if totals[0] else None,
        "accepted_student": bool(accepted),
    }


def profile_diagnostics(days):
    daily_rms = rms(days, axis=1)
    return dict(sessions=len(days), minute_rms=float(rms(days)),
                daily_log_rms_sd=float(np.log(daily_rms).std(ddof=1)))


def fit(dates, days):
    folds, scores = [], []
    for fold, end in enumerate((32, 48), start=1):
        check = days[end:end+16]
        state = estimate_state(days[:end])
        base = 8_600_000 + 10_000*fold
        amplitude, trace = calibrate_news_amplitude(state, base)
        empirical = tail_profile(check, state["seasonality"])
        simulated = []
        for j, df in enumerate(FAMILIES, 1):
            start = base+100*j
            paths = option_free(range(start, start+48), state, amplitude, df)
            tails = tail_profile(paths, state["seasonality"])
            simulated.append(dict(news_df=df, seed_range=[start, start+47], tails=tails,
                                  score=tail_score(tails, empirical)))
        scores.append([x["score"] for x in simulated])
        folds.append(dict(fit_dates=[dates[0], dates[end-1]], fit_days=end,
                          validation_dates=[dates[end], dates[end+15]], validation_days=16,
                          state=state, scale_seed_range=[base, base+23],
                          news_scale=amplitude, amplitude_trace=trace,
                          market_tails=empirical, candidates=simulated))
    chosen, decision = select_family(scores)
    full = estimate_state(days)
    base = 8_630_000
    amplitude, trace = calibrate_news_amplitude(full, base)
    gauss = dict(daily_phi=full["daily_phi"], daily_log_sd=full["daily_log_sd"],
                 news_df=None, news_scale=amplitude)
    model = dict(gauss, news_df=chosen)
    obs = tail_profile(days, full["seasonality"])
    check = option_free(range(base+900, base+948), full, amplitude, chosen)
    sim = tail_profile(check, full["seasonality"])
    freeze = dict(train_dates=[dates[0], dates[-1]], n_train_days=len(days),
                  train_returns_sha256=hashlib.sha256(days.astype("<f8").tobytes()).hexdigest(),
                  minute_sigma=full["minute_sigma"], seasonality=full["seasonality"],
                  gaussian_volatility_model=gauss, volatility_model=model)
    diagnostics = dict(fit_protocol_sha256=hashlib.sha256((ROOT/"docs/FIT_PROTOCOL.md").read_bytes()).hexdigest(),
                       chronological_folds=folds, decision=decision, full_training=full,
                       full_scale_seed_range=[base,base+23], full_amplitude_trace=trace,
                       full_confirmation=dict(seed_range=[base+900,base+947],
                                              observed=profile_diagnostics(days),
                                              simulated=profile_diagnostics(check),
                                              observed_tails=obs, simulated_tails=sim,
                                              tail_score=tail_score(sim, obs)))
    return freeze, diagnostics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--returns", type=Path, default=ROOT/"data/.cache/returns.csv")
    parser.add_argument("--output-dir", type=Path, default=ROOT/"data")
    args = parser.parse_args()
    dates, days = load_training(args.returns)
    frozen, diagnostics = fit(dates, days)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, data in (("v4_fit.json", frozen), ("v4_fit_diagnostics.json", diagnostics)):
        dest = args.output_dir/name
        dest.write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")
    print(json.dumps({"frozen": frozen["volatility_model"], "decision": diagnostics["decision"]}, indent=2))


if __name__ == "__main__":
    main()
