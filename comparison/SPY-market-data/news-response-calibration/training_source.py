# OpenAI Codex (https://openai.com/codex/).
"""Calibrate and independently benchmark a minute-scale S&P 500 proxy market.

Original project implementation prepared with OpenAI Codex, 2026-11-22.
Data, time conventions and reuse conditions: https://historicaldata.net/stocks.html
"""
import csv
import hashlib
import io
import math
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import urlopen
from html.parser import HTMLParser
from zipfile import ZipFile

DATA = Path(__file__).resolve().parent / "data"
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
