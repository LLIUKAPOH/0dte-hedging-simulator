# OpenAI Codex (https://openai.com/codex/).
"""Independent count, Holm and decision verification from source pairs. Generated with OpenAI Codex."""
import csv
import gzip
import math
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
FRESH = HERE.parent / "h3-schedule-grid-replication"
RESULTS = HERE / "results"


def cell(row):
    return int(row["gamma"]), float(row["depth"]), int(row["rv_minutes"]), row["clock"]


@lru_cache(maxsize=None)
def two_sided(n, smaller):
    # Under a fair sign distribution, symmetry makes the exact test a doubled tail.
    return min(1., 2 * sum(math.comb(n,k) for k in range(smaller+1)) / 2**n) if n else 1.


def verify(path, direct, winners, first_seed):
    opener = gzip.open if path.suffix == ".gz" else open
    cells = defaultdict(dict)
    with opener(path, "rt", newline="") as stream:
        for row in csv.DictReader(stream):
            seed = int(row["seed"])
            c = cell(row)
            if seed in cells[c]:
                raise ValueError("Duplicate seed rows")
            cells[c][seed] = tuple(float(row[f"rv_{h}"]) for h in (1,3,5,15))
    expected = set(range(first_seed,first_seed+256))
    assert len(cells) == 640 and all(set(rows)==expected for rows in cells.values())
    raw_p, outcomes = {}, {}
    with direct.open(newline="") as f:
        published = {(*cell(r),int(r["reference"])):r for r in csv.DictReader(f)}
    for c, rows in cells.items():
        for i, ref in ((0,1),(2,5),(3,15)):
            key = (*c,ref)
            d = [row[1]-row[i] for row in rows.values()]
            wins, losses = sum(x<0 for x in d),sum(x>0 for x in d)
            outcomes[key] = wins, losses
            raw_p[key] = two_sided(wins+losses, min(wins,losses))
            r = published[key]
            checks={"wins":wins,"losses":losses,"ties":256-wins-losses,
                    "lower_001":sum(x < -.01 for x in d),"higher_001":sum(x > .01 for x in d)}
            assert all(int(r[field])==value for field,value in checks.items())
            assert math.isclose(math.fsum(d)/256,float(r["mean_pp"]),abs_tol=1e-14)
            assert math.isclose(float(r["p"]),raw_p[key],abs_tol=0,rel_tol=1e-12)
    assert len(published)==len(raw_p)==1920
    adjusted=0.
    direction={}
    for i, k in enumerate(sorted(raw_p,key=raw_p.get)):
        adjusted = max(adjusted,min(1.,(len(raw_p)-i)*raw_p[k]))
        assert math.isclose(adjusted,float(published[k]["p_holm"]),abs_tol=0,rel_tol=1e-12)
        wins,losses=outcomes[k]
        direction[k] = ("lower" if wins>losses else "higher") if adjusted<.05 else "inconclusive"
        assert direction[k]==published[k]["direction"]
    decisions={}
    with winners.open(newline="") as f:
        for r in csv.DictReader(f):
            c=cell(r)
            signs=[direction[*c,ref] for ref in (1,5,15)]
            status="other" if "higher" in signs else "3" if signs.count("lower")==3 else "unresolved"
            assert status==r["winner"]
            decisions[c]=status
    assert len(decisions)==640
    return decisions


if __name__=="__main__":
    old=verify(HERE/"data/pairs_45m.csv.gz", RESULTS/"direct_45m.csv", RESULTS/"winners_45m.csv", 45_000_000)
    new=verify(FRESH/"pairs.csv", FRESH/"direct.csv", FRESH/"winners.csv",48_000_000)
    with (RESULTS/"pooled_decisions.csv").open(newline="") as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==320
    for r in rows:
        c=(int(r["gamma"]),float(r["depth"]),int(r["rv_minutes"]),"pooled")
        assert r["winner_pooled_45m"]==old[c] and r["winner_pooled_48m"]==new[c]
    print("All 3840 direct tests and 1280 decisions verified, including all 320 paired cohort classifications.")
