"""Course diagnostics for one year per replication, with no cross-path lags.

Definitions: D. A. Bashminova, Financial Mathematics, Lecture 11 Notes,
Table 7 and §11.8, Seminar 11 §4 and Seminar 12 §§1, 3, 6 (facts).
Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "news-response-calibration"))
from data_audit import CLOCKS, SHA256, SOURCE, _source_file

STOCKDATA_SHA = "60bf505fec160ce05ba959382adee32ea6e53ce14fe22886db27c58fe1b0d26b"
DAYS = 252
GAUSSIAN_SEED = 113700


def save_csv(name, rows):
    with (HERE / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def save_json(name, values):
    (HERE / name).write_text(json.dumps(values, indent=2, allow_nan=False) + "\n")


def spy_year():
    """Retain the first 252 complete sessions after the 2024 Q1 model choice."""
    bars = {}
    clocks = set(CLOCKS)
    with _source_file().open(newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != ["caldt", "open", "high", "low", "close", "volume"]:
            raise ValueError("Unexpected SPY schema")
        for row in reader:
            day, clock = row["caldt"].split()
            if not "2024-04-01" <= day <= "2025-04-04":
                continue
            session = bars.setdefault(day, {})
            if clock not in clocks or clock in session:
                raise ValueError(f"Unexpected or duplicate bar: {day} {clock}")
            o, h, low, c, volume = (float(row[k]) for k in ("open", "high", "low", "close", "volume"))
            if not (np.isfinite([o, h, low, c, volume]).all()
                    and 0 < low <= min(o, c) <= max(o, c) <= h and volume >= 0):
                raise ValueError(f"Invalid price or volume: {day} {clock}")
            session[clock] = (o, c, volume)

    days = sorted(day for day, records in bars.items() if records.keys() == clocks)
    omitted = {d: len(bars[d]) for d in sorted(bars) if d not in days}
    if len(days) != DAYS or omitted != {"2024-07-03": 348, "2024-11-29": 344, "2024-12-24": 332}:
        raise ValueError("Unexpected coverage of the frozen source")
    panel = np.array([[bars[day][clock] for clock in CLOCKS] for day in days])
    opening = panel[:, 0, 0]
    closes = panel[:, :, 1]
    returns = np.log(closes / np.column_stack([opening, closes[:, :-1]]))
    daily = np.log(closes[:, -1] / opening)
    np.testing.assert_allclose(daily, returns.sum(axis=1), atol=1e-13, rtol=0)
    rv = np.sqrt(np.square(returns).sum(axis=1))
    volume = panel[:, :, 2].sum(axis=1)
    meta = dict(instrument="SPY", source=SOURCE, sha256=SHA256,
                first=days[0], last=days[-1], complete_sessions=len(days),
                excluded_dates_and_row_counts=omitted, minutes_per_session=len(CLOCKS),
                timing="09:30–15:59 ET, close/open, no overnight return",
                gaussian_seed=GAUSSIAN_SEED)
    return daily, rv, volume, meta, returns


def corr(x, y):
    return float(np.corrcoef(x, y)[0, 1])


def acf(series, lag):
    return corr(series[:-lag], series[lag:])


def kurtosis(r):
    centered = r - r.mean()
    return float(np.mean(centered**4) / np.mean(centered**2)**2)


def facts(r):
    """Seminar 12, without rounding intermediate results. Day t precedes t+1."""
    absolute = np.abs(r)
    centered = np.abs(r - r.mean())
    return dict(
        annual_vol_pct=float(100 * r.std(ddof=0) * np.sqrt(252)),
        kurtosis=kurtosis(r),
        acf_r_1=acf(r, 1),
        acf_abs_1=acf(absolute, 1),
        acf_abs_5=acf(absolute, 5),
        acf_abs_20=acf(absolute, 20),
        leverage=corr(r[:-1], absolute[1:]),
        seminar11_centered_abs_5=acf(centered, 5),
        seminar11_centered_abs_20=acf(centered, 20),
    )


def course_reference(path):
    """Use the saved aggregate if the course file is not on this machine."""
    if path is None:
        result = json.loads((HERE / "course_reference.json").read_text())
        if result["sha256"] != STOCKDATA_SHA:
            raise ValueError("Wrong course reference")
        return result
    if hashlib.sha256(path.read_bytes()).hexdigest() != STOCKDATA_SHA:
        raise ValueError("Expected the stockdata.csv used in Seminar 11")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    dates = [row["Date"] for row in rows]
    prices = np.array([float(row["GSPC"]) for row in rows])
    if dates != sorted(set(dates)) or len(prices) != 2306 or not (prices > 0).all():
        raise ValueError("Invalid course series")
    result = dict(source="FinMath Seminar 11, section 8: stockdata.csv / GSPC",
                  sha256=STOCKDATA_SHA, from_close=dates[0], to_close=dates[-1],
                  returns=len(prices) - 1, facts=facts(np.diff(np.log(prices))))
    save_json("course_reference.json", result)
    return result


def summarize():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stockdata", type=Path, help="Optional original Seminar 11 stockdata.csv")
    reference = course_reference(parser.parse_args().stockdata)
    observed, rv, volume, coverage, _ = spy_year()
    with np.load(HERE / "controls.npz") as controls:
        seeds = controls["seeds"]
        panels = dict(zip(controls["variants"].tolist(), controls["paths"]))
        minute_k = dict(zip(controls["variants"].tolist(), controls["minute_k"]))
    with np.load(HERE.parent / "daily-stylized-facts/daily.npz") as archived:
        np.testing.assert_array_equal(seeds, archived["seeds"])
        np.testing.assert_array_equal(archived["gamma"], [0, -1, 1])
        np.testing.assert_allclose(archived["paths"][0], panels["v5"], atol=1e-10, rtol=0)
        panels["short"], panels["long"] = archived["paths"][1:]
    if len(seeds) != 64 or len(set(seeds)) != len(seeds):
        raise ValueError("Expected 64 distinct paths per model")
    gaussian = np.random.default_rng(GAUSSIAN_SEED).standard_normal((len(seeds), DAYS)) * observed.std()
    records, summary, acfs, comparisons = [], [], [], []
    pooled = {}
    for name, data in panels.items():
        if data.shape != (64, DAYS, 3) or not np.isfinite(data).all():
            raise ValueError(f"Invalid paths for {name}")
        daily = data[:, :, 0]
        monthly = daily.reshape(len(seeds), -1, 21).sum(axis=-1)
        pooled[name] = dict(daily_k=kurtosis(daily), k_21d=kurtosis(monthly),
                            n_days=daily.size, n_blocks=monthly.size)

    def collect(name, returns, activities=None):
        estimates = []
        for i, r in enumerate(returns):
            row = facts(r)
            if activities is not None:
                path_rv, vol = activities[i].T
                row.update(acf_volume_1=acf(vol, 1), volume_rv=corr(vol, path_rv),
                           mean_rv_pct=float(100 * path_rv.mean()))
            if name in minute_k:
                row["minute_k"] = float(minute_k[name][i])
            estimates.append(row)
            if name in panels:
                records.append(dict(variant=name, seed=int(seeds[i]), **row))
        for metric in estimates[0]:
            values = np.array([row[metric] for row in estimates])
            summary.append(dict(variant=name, metric=metric, n=len(values),
                                mean=values.mean(), sd=values.std(ddof=1) if len(values) > 1 else ""))
        for measure, series in (("r", returns), ("abs_r", np.abs(returns))):
            for lag in range(1, 21):
                values = np.array([acf(r, lag) for r in series])
                acfs.append(dict(variant=name, metric=measure, lag=lag,
                                 mean=values.mean(), sd=values.std(ddof=1) if len(values) > 1 else "",
                                 p10=np.quantile(values, 0.1) if len(values) > 1 else "",
                                 p90=np.quantile(values, 0.9) if len(values) > 1 else ""))
        return estimates

    by_variant = {name: collect(name, data[:, :, 0], data[:, :, 1:]) for name, data in panels.items()}
    collect("SPY", observed[None, :], np.column_stack([rv, volume])[None, :, :])
    collect("gaussian", gaussian)
    for metric, value in reference["facts"].items():
        summary.append(dict(variant="GSPC", metric=metric, n=1, mean=value, sd=""))
    for name, rows in by_variant.items():
        if name == "v5":
            continue
        for metric in rows[0]:
            differences = np.array([v[metric] - b[metric] for v, b in zip(rows, by_variant["v5"])])
            comparisons.append(dict(variant=name, metric=metric, n=len(differences),
                                    mean_difference=differences.mean(), sd_difference=differences.std(ddof=1),
                                    below_v5=int((differences < 0).sum())))
    save_csv("by_seed.csv", records)
    save_csv("summary.csv", summary)
    save_csv("autocorrelation.csv", acfs)
    save_csv("paired_changes.csv", comparisons)
    save_json("coverage.json", coverage)
    save_json("pooled.json", pooled)


if __name__ == "__main__":
    summarize()
