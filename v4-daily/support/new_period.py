# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Load the prespecified calendar holdout. Provenance: data/new_period_manifest.json.

Original project implementation with OpenAI Codex. This module checks source
identity and the complete intraday grid; its CLI reports coverage only.
"""
import csv
import hashlib
import json
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "data"
MANIFEST = json.loads((DATA / "new_period_manifest.json").read_text())
CACHE = DATA / ".cache" / "polygon_spy_intraday.csv"


def _verify_content(path):
    with path.open("rb") as source:
        digest = hashlib.sha256()
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    if path.stat().st_size != MANIFEST["bytes"] or digest.hexdigest() != MANIFEST["sha256"]:
        raise ValueError(f"Unexpected SPY CSV; verify against the pinned Git LFS object: {path}")


def _archive():
    if CACHE.exists():
        _verify_content(CACHE)
        return CACHE
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=CACHE.parent, delete=False) as destination:
        tmp = Path(destination.name)
    try:
        with urlopen(MANIFEST["download_url"], timeout=90) as response, tmp.open("wb") as output:
            shutil.copyfileobj(response, output)
        _verify_content(tmp)
        tmp.replace(CACHE)
    finally:
        tmp.unlink(missing_ok=True)
    return CACHE


def _q1_2023_sessions():
    first, last = map(date.fromisoformat, MANIFEST["period"])
    exchange_holidays = {date(2023, 1, 2), date(2023, 1, 16), date(2023, 2, 20)}
    calendar = (first + timedelta(days=i) for i in range((last - first).days + 1))
    return [day.isoformat() for day in calendar if day.weekday() < 5 and day not in exchange_holidays]


def load_holdout():
    """Return (minute_log_returns, ordered_ISO_dates). Shape = 62 sessions × 390.

    No fill, outlier trimming, seasonal adjustment, parameter estimation, or
    cross-session returns. Throws on missing dates, gaps, duplicate bars,
    changes to pinned source, or malformed OHLC.
    """
    path = _archive()
    dates = _q1_2023_sessions()
    mins = [f"{(570+i)//60:02d}:{(570+i)%60:02d}:00" for i in range(390)]
    day_bars = {d: {} for d in dates}
    fields = ["caldt", "open", "high", "low", "close", "volume"]
    with path.open(newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != fields:
            raise ValueError("Unexpected source schema")
        for row in reader:
            day, clock = row["caldt"].split()
            if not MANIFEST["period"][0] <= day <= MANIFEST["period"][1]:
                continue
            if day not in day_bars or clock in day_bars[day]:
                raise ValueError(f"Unexpected session or duplicate minute: {day} {clock}")
            o, high, low, c = (float(row[key]) for key in ("open", "high", "low", "close"))
            if not (np.isfinite([o, high, low, c]).all()
                    and 0 < low <= min(o, c) <= max(o, c) <= high):
                raise ValueError(f"Invalid OHLC: {day} {clock}")
            day_bars[day][clock] = (o, c)
    panel = np.empty((len(dates), len(mins)))
    for i, day in enumerate(dates):
        if set(day_bars[day]) != set(mins):
            raise ValueError(f"Missing or extraneous regular-session minutes on {day}")
        closes = np.array([day_bars[day][m][1] for m in mins])
        first_open = day_bars[day][mins[0]][0]
        panel[i] = np.log(closes / np.r_[first_open, closes[:-1]])
    if panel.size != MANIFEST["rows_in_period"] or len(dates) != MANIFEST["sessions"]:
        raise ValueError("Coverage differs from pinned manifest")
    return panel, dates


if __name__ == "__main__":
    panel, dates = load_holdout()
    print(f"SPY validation grid: {dates[0]} to {dates[-1]}, {panel.shape[0]} full days x {panel.shape[1]} minutes")
