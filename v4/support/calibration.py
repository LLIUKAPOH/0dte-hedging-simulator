# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Calibrate and independently benchmark a minute-scale S&P 500 proxy market.

Original project implementation prepared with OpenAI Codex, 2026-11-22.
Data, time conventions and reuse conditions: https://historicaldata.net/stocks.html
"""
import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from statistics import correlation, fmean, median, stdev
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from html.parser import HTMLParser
from zipfile import ZipFile

DATA = Path(__file__).resolve().parents[1] / "data"
SAMPLE_PAGE = "https://historicaldata.net/stocks.html"
MEMBER = "minute_by_symbol/SPY_minute.csv"
MEMBER_SHA256 = "e1b52a0ccc99b3e5b3a526db68c75615984fefc86cae328c9b1a19cbf67857ef"
SPLIT = "2022-10-01"
SESSION_LENGTH = 390


class SampleLink(HTMLParser):
    """Resolve the free 2022H2 sample on the provider's public download page."""
    link = None

    def handle_starttag(self, tag, attrs):
        href = dict(attrs).get("href", "")
        if tag == "a" and urlsplit(href).path.endswith("/stocks_sample_2022H2.zip"):
            self.link = urljoin(SAMPLE_PAGE, href)


def download_archive(path):
    parser = SampleLink()
    with urlopen(SAMPLE_PAGE, timeout=40) as response:
        parser.feed(response.read().decode())
    if not parser.link or urlsplit(parser.link).hostname != "historicaldata.net":
        raise ValueError(f"Sample link missing; obtain the free 2022H2 archive from {SAMPLE_PAGE}")
    with urlopen(parser.link, timeout=90) as response:
        content = response.read()
    with ZipFile(io.BytesIO(content)) as archive:
        if hashlib.sha256(archive.read(MEMBER)).hexdigest() != MEMBER_SHA256:
            raise ValueError("The provider's sample no longer matches the pinned SPY data")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def sessions_from_archive(path):
    with ZipFile(path) as z:
        content = z.read(MEMBER)
    if hashlib.sha256(content).hexdigest() != MEMBER_SHA256:
        raise ValueError("Unexpected SPY minute CSV hash. Use the documented vintage.")
    by_date = {}
    for row in csv.DictReader(io.StringIO(content.decode())):
        if row["session"] != "reg":
            continue
        day, clock = row["timestamp"].split()
        hour, minute, second = map(int, clock.split(":"))
        t = 60 * hour + minute - 570
        if not 0 <= t < SESSION_LENGTH:
            continue
        o, c = float(row["open"]), float(row["close"])
        bars = by_date.setdefault(day, {})
        if t in bars or second != 0 or not all(math.isfinite(x) and x > 0 for x in (o, c)):
            raise ValueError(f"Invalid minute or price at {day} {clock}")
        bars[t] = (o, c)

    sessions, excluded = {}, {}
    for date, bars in sorted(by_date.items()):
        if len(bars) != SESSION_LENGTH:
            excluded[date] = len(bars)
            continue
        previous_close = bars[0][0]
        returns = []
        for t in range(SESSION_LENGTH):
            close = bars[t][1]
            returns.append(math.log(close / previous_close))
            previous_close = close
        sessions[date] = returns
    return sessions, excluded


def quantile(values, p):
    ordered = sorted(values)
    index = p * (len(ordered) - 1)
    left = math.floor(index)
    return ordered[left] + (index - left) * (ordered[math.ceil(index)] - ordered[left])


def describe_sessions(sessions):
    """Return comparable empirical diagnostics. Correlations exclude overnight lags."""
    days = [list(map(float, row)) for row in sessions]
    if not days or any(len(d) != SESSION_LENGTH for d in days):
        raise ValueError("Expected full sessions with 390 one-minute log returns")
    r = [v for d in days for v in d]
    left = [v for d in days for v in d[:-1]]
    right = [v for d in days for v in d[1:]]
    avg = fmean(r)
    var = fmean((v-avg)**2 for v in r)
    daily_rv = [math.sqrt(sum(t*t for t in d)) for d in days]
    return {
        "n_sessions": len(days), "n_minutes": len(r),
        "minute_sigma": stdev(r), "daily_rv_mean": fmean(daily_rv),
        "daily_rv_median": median(daily_rv),
        "q01": quantile(r, .01), "q99": quantile(r, .99),
        "excess_kurtosis": fmean((v-avg)**4 for v in r) / var**2 - 3 if var else None,
        "return_acf1": correlation(left, right) if min(stdev(left), stdev(right)) > 0 else None,
        "abs_return_acf1": correlation(list(map(abs, left)), list(map(abs, right))) if min(stdev(map(abs, left)), stdev(map(abs, right))) > 0 else None,
        "rv_prev_hour": fmean(math.sqrt(sum(x*x for x in d[-120:-60])) for d in days),
        "rv_last_hour": fmean(math.sqrt(sum(x*x for x in d[-60:])) for d in days),
        "half_hour_rms": [math.sqrt(fmean(v*v for d in days for v in d[k:k+30]))
                          for k in range(0, SESSION_LENGTH, 30)],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", type=Path, default=DATA/".cache/stocks_sample_2022H2.zip")
    ap.add_argument("--holdout-facts", action="store_true",
                    help="write additional comparison metrics (requires project dependencies)")
    args = ap.parse_args()
    if not args.archive.exists():
        download_archive(args.archive)
    sessions, excluded = sessions_from_archive(args.archive)
    train = {k:v for k,v in sessions.items() if k < SPLIT}
    holdout = {k:v for k,v in sessions.items() if k >= SPLIT}
    if not train or not holdout:
        raise ValueError("Empty chronological split")
    fit, reference = describe_sessions(train.values()), describe_sessions(holdout.values())
    output = {"instrument": "SPY", "source": SAMPLE_PAGE, "member_sha256": MEMBER_SHA256,
              "minute_sigma": fit["minute_sigma"], "tail_threshold": fit["q01"],
              "train_dates": [min(train), max(train)], "holdout_dates": [min(holdout), max(holdout)],
              "excluded_partial_sessions": excluded, "train": fit, "holdout": reference}
    DATA.mkdir(exist_ok=True)
    (DATA/"calibration.json").write_text(json.dumps(output, indent=2, allow_nan=False)+"\n")
    path = DATA/".cache/returns.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as file:
        w = csv.writer(file)
        w.writerow(["date", "minute", "log_return", "split"])
        for day, values in sessions.items():
            w.writerows((day, i, repr(v), "train" if day < SPLIT else "holdout")
                        for i,v in enumerate(values))
    if args.holdout_facts:
        from support.validation import facts
        observed = facts(list(holdout.values()), fit["minute_sigma"])
        (DATA / "holdout_facts.json").write_text(json.dumps(observed, indent=2, allow_nan=False) + "\n")
    print(f"{len(train)} train and {len(holdout)} holdout SPY days. Minute sigma {fit['minute_sigma']:.8f}.")


if __name__ == "__main__":
    main()
