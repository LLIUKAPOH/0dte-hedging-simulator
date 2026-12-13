# OpenAI Codex (https://openai.com/codex/).
"""Read independent 2023Q2 SPY holdout, excluding incomplete sessions.

Original project implementation with OpenAI Codex. Source and selection: HOLDOUT.md.
No measurements or fitting here. Units are raw one-minute log returns.
"""
import csv
import hashlib
import os
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen

import numpy as np

STUDY = Path(__file__).resolve().parent
SOURCE = (
    "https://media.githubusercontent.com/media/Ascensao/Intraday-momentum-strategy/"
    "5a9e956994d1ca9ef16e5e0ae6af4ce4e04e87eb/spy_intra_data.csv"
)
SHA256 = "d4671c48d18bdaab21f4b44e02992d2fc91070b01a357189f67b2305a75f9ee6"
SIZE = 35376879
CALENDAR = {
    "2023Q1": ("2023-01-01", "2023-03-31", {"2023-01-02", "2023-01-16", "2023-02-20"}),
    "2023Q2": ("2023-04-01", "2023-06-30", {"2023-04-07", "2023-05-29", "2023-06-19"}),
}
CLOCKS = tuple(f"{i//60:02d}:{i%60:02d}:00" for i in range(570, 960))
MISSING = {"2023Q1": {}, "2023Q2": {"2023-06-05": set(CLOCKS[22:26])}}


def _verify(path):
    with path.open("rb") as f:
        digest = hashlib.sha256()
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    if path.stat().st_size != SIZE or digest.hexdigest() != SHA256:
        raise ValueError(f"Unexpected SPY source object: {path}")


def _source_file():
    base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    local = base / "finmath-spy" / f"{SHA256}.csv"
    for candidate in (STUDY / ".cache/polygon_spy_intraday.csv", local):
        if candidate.is_file():
            _verify(candidate)
            return candidate
    local.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=local.parent, delete=False) as f:
        temp = Path(f.name)
    try:
        with urlopen(SOURCE, timeout=90) as response, temp.open("wb") as sink:
            shutil.copyfileobj(response, sink)
        _verify(temp)
        temp.replace(local)
    finally:
        temp.unlink(missing_ok=True)
    return local


def load_period(quarter):
    """Return (returns[session,minute], ISO dates). Q1 is historical context."""
    lo, hi, holidays = CALENDAR[quarter]
    first, last = date.fromisoformat(lo), date.fromisoformat(hi)
    calendar = (first + timedelta(days=i) for i in range((last - first).days + 1))
    sessions = {d.isoformat(): {} for d in calendar if d.weekday() < 5 and d.isoformat() not in holidays}
    with _source_file().open(newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != ["caldt", "open", "high", "low", "close", "volume"]:
            raise ValueError("Unexpected schema")
        for row in rows:
            day, clock = row["caldt"].split()
            if not lo <= day <= hi:
                continue
            if day not in sessions or clock in sessions[day]:
                raise ValueError(f"Unexpected date or duplicate minute: {day} {clock}")
            o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
            if not (np.isfinite([o, h, l, c]).all() and 0 < l <= min(o,c) <= max(o,c) <= h):
                raise ValueError(f"Invalid OHLC at {day} {clock}")
            sessions[day][clock] = o, c
    grid = set(CLOCKS)
    dates, returns = [], []
    for day, bars in sessions.items():
        if set(bars) - grid or grid - set(bars) != MISSING[quarter].get(day, set()):
            raise ValueError(f"Data coverage outside pinned date/minute mask on {day}")
        if len(bars) != len(CLOCKS):
            continue
        closes = np.array([bars[t][1] for t in CLOCKS])
        returns.append(np.log(closes / np.r_[bars[CLOCKS[0]][0], closes[:-1]]))
        dates.append(day)
    return np.stack(returns), dates


def load_fresh_holdout_with_dates():
    return load_period("2023Q2")


def load_fresh_holdout():
    return load_fresh_holdout_with_dates()[0]


if __name__ == "__main__":
    panel, dates = load_fresh_holdout_with_dates()
    print(f"{dates[0]} to {dates[-1]}: {panel.shape} complete SPY minute-return grid")
