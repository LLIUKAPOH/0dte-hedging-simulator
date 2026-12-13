# OpenAI Codex (https://openai.com/codex/).
"""Compare second and minute RV on public SPY samples. Prepared with OpenAI Codex."""
import csv
import hashlib
import io
import os
import sys
import zipfile
from pathlib import Path
from urllib.request import urlopen

import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "finmath-spy" / "quantconnect"
sys.path.insert(0, str(HERE.parent / "news-response-calibration"))
from data_audit import load_period

PIN = "2b0fd2e6078575fcfd70d4d5b2ff91342f37953c"
SOURCE = f"https://raw.githubusercontent.com/QuantConnect/Lean/{PIN}/Data/equity/usa/second/spy"
STEPS = (1, 2, 5, 10, 15, 30, 60, 180, 300, 900)
LENGTH = 23_400
OPEN_MS = 34_200_000


def load_bars(name, checksum):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / name
    payload = path.read_bytes() if path.is_file() else urlopen(f"{SOURCE}/{name}", timeout=60).read()
    if hashlib.sha256(payload).hexdigest() != checksum:
        raise ValueError(f"Invalid source file: {name}")
    if not path.is_file():
        path.write_bytes(payload)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        member, = archive.namelist()
        with archive.open(member) as stream:
            data = np.loadtxt(stream, delimiter=",", dtype=np.int64)
    data = data[(data[:, 0] >= OPEN_MS) & (data[:, 0] < OPEN_MS + 1_000 * LENGTH)]
    seconds, remainder = np.divmod(data[:, 0] - OPEN_MS, 1_000)
    if seconds[0] != 0 or seconds[-1] != LENGTH-1 or np.any(remainder) or np.any(np.diff(seconds) <= 0):
        raise ValueError(f"Unexpected timestamps: {name}")
    return data, seconds


def price_path(data, seconds, kind):
    # A bar labelled t describes [t,t+1s). Its close only becomes known at t+1s.
    if kind == "quote":
        bid, ask = data[:, 4], data[:, 9]
        if np.any(ask < bid) or np.any(bid <= 0) or not 0 < data[0, 1] <= data[0, 6]:
            raise ValueError("Invalid opening or closing quotes")
        opened, closes = (data[0, 1] + data[0, 6])/2, (bid + ask)/2
    else:
        opened, closes = data[0, 1], data[:, 4]
    if min(opened, closes.min()) <= 0:
        raise ValueError("Nonpositive price")
    # Last completed bar through each elapsed second, carried only inside this day.
    indices = np.searchsorted(seconds, np.arange(LENGTH), side="right") - 1
    return np.log(np.r_[opened, closes[indices]] / 10000)


def phased_rv(logs, interval):
    end = len(logs) - 1
    if end % interval:
        raise ValueError("Incomplete regular session")
    vals = []
    for offset in range(interval):
        index = np.r_[0, np.arange(offset or interval, end, interval), end]
        changes = np.diff(logs[index])
        vals.append(100 * np.linalg.norm(changes))
    return np.array(vals)


def measure(day, series, logs, unit, intervals):
    rows = []
    for k in intervals:
        v = phased_rv(logs, k)
        on_minute = v[::max(1, 60 // unit)]
        rows.append(dict(day=day, series=series, step_seconds=k * unit, rv_open=v[0],
                         rv_all_phases=v.mean(), rv_minute_phases=on_minute.mean(),
                         phase_min=v.min(), phase_max=v.max()))
    return rows


def write(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    metrics, quality = [], []
    with (HERE / "sources.csv").open(newline="") as f:
        for source in csv.DictReader(f):
            date, kind = Path(source["file"]).stem.split("_")
            bars, seconds = load_bars(source["file"], source["sha256"])
            logs = price_path(bars, seconds, kind)
            gaps = np.diff(seconds) - 1
            r = np.diff(logs)
            quality.append(dict(day=date, series=kind, seconds_present=len(bars),
                                seconds_carried=LENGTH-len(bars), longest_carry=int(max(gaps)),
                                lag1_corr=np.corrcoef(r[1:],r[:-1])[0,1],
                                median_spread_usd=np.median((bars[:,9]-bars[:,4])/10000) if kind=="quote" else ""))
            metrics.extend(measure(date, kind, logs, 1, STEPS))
    write("daily.csv", metrics)
    write("coverage.csv", quality)
    returns, dates = load_period("2023Q2")
    audit = []
    for day, r in zip(dates, returns, strict=True):
        audit.extend(measure(day, "trade_minute", np.r_[0., r.cumsum()], 60, (1, 3, 5, 15)))
    write("minute_2023.csv", audit)


if __name__ == "__main__":
    main()
