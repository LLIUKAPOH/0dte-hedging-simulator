# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Load complete regular NYSE Arca sessions from the project's SHA-256-pinned SPY file."""
import csv
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "news-response-calibration"))
from data_audit import CALENDAR, CLOCKS, SHA256, SOURCE, _source_file, load_period

CALENDAR_SOURCE = (
    "https://ir.theice.com/press/news-details/2022/"
    "NYSE-Group-Announces-2023-2024-and-2025-Holiday-and-Early-Closings-Calendar/default.aspx"
)
QUARTERS = {
    "2023Q2": CALENDAR["2023Q2"],
    "2023Q3": ("2023-07-01", "2023-09-30", {"2023-07-04", "2023-09-04"}),
    "2023Q4": ("2023-10-01", "2023-12-31", {"2023-11-23", "2023-12-25"}),
}
EARLY_CLOSE = {"2023-07-03", "2023-11-24"}


def load_quarters(include_2024=False):
    """Return quarter -> chronological array (complete sessions, 390 minute log returns)."""
    quarters = dict(QUARTERS)
    if include_2024:
        quarters["2024Q1"] = (
            "2024-01-01", "2024-03-31", {"2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29"}
        )
    start = min(q[0] for q in quarters.values())
    end = max(q[1] for q in quarters.values())
    dates_by_quarter = {}
    for quarter, (lo, hi, holidays) in quarters.items():
        first, last = date.fromisoformat(lo), date.fromisoformat(hi)
        days = (first + timedelta(days=i) for i in range((last-first).days+1))
        dates_by_quarter[quarter] = [d.isoformat() for d in days
                                     if d.weekday() < 5 and d.isoformat() not in holidays]

    bars = {d: {} for dates in dates_by_quarter.values() for d in dates}
    clocks = set(CLOCKS)
    with _source_file().open(newline="") as src:
        reader = csv.DictReader(src)
        if reader.fieldnames != ["caldt", "open", "high", "low", "close", "volume"]:
            raise ValueError("Unexpected SPY tape schema")
        for row in reader:
            d, t = row["caldt"].split()
            if not start <= d <= end:
                continue
            if d not in bars or t not in clocks or t in bars[d]:
                raise ValueError(f"Unexpected/duplicate date or clock: {d} {t}")
            o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
            if not all(map(math.isfinite, (o,h,l,c))) or not 0 < l <= min(o,c) <= max(o,c) <= h:
                raise ValueError(f"Invalid OHLC: {d} {t}")
            bars[d][t] = (o,c)

    results = {}
    coverage = {}
    for q, dates in dates_by_quarter.items():
        included, returns, excluded = [], [], []
        for d in dates:
            session = bars[d]
            if d in EARLY_CLOSE:
                excluded.append(dict(date=d, reason="scheduled_13_ET_close", source_rows=len(session)))
                continue
            if set(session) != clocks:
                excluded.append(dict(date=d, reason="incomplete_session", source_rows=len(session),
                                     missing_clocks=sorted(clocks-set(session))))
                continue
            closes = np.array([session[t][1] for t in CLOCKS])
            returns.append(np.log(closes / np.r_[session[CLOCKS[0]][0], closes[:-1]]))
            included.append(d)
        results[q] = np.stack(returns)
        coverage[q] = dict(expected_sessions=len(dates), included_sessions=len(included),
                           first=included[0], last=included[-1], excluded=excluded)
        if q == "2023Q2":
            reference, old_dates = load_period(q)
            np.testing.assert_array_equal(results[q], reference)
            if included != old_dates:
                raise AssertionError("Q2 dates disagree with the project's calibrated period")
    record = dict(source=SOURCE, sha256=SHA256, calendar=CALENDAR_SOURCE, q2_exact_match=True,
                  first_return="log(close/open)", next_returns="log(close/previous close), within session",
                  quarters=coverage)
    output = "coverage_extended.json" if include_2024 else "coverage.json"
    (HERE/output).write_text(json.dumps(record, indent=2) + "\n")
    return results


if __name__ == "__main__":
    for quarter, panel in load_quarters().items():
        print(quarter, panel.shape)
