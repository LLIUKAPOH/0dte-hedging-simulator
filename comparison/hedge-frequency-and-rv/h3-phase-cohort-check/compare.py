# OpenAI Codex (https://openai.com/codex/).
"""Validate old and new phase panels and compare their independently corrected decisions. OpenAI Codex."""
import csv
import gzip
from collections import defaultdict
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory

import numpy as np

from run import HERE, OLD, RAW, SOURCE, load

stats = load("previous_paired_statistics", SOURCE / "summarize.py")
RESULTS = HERE / "results"
NEW = stats.SEEDS
assert set(OLD).isdisjoint(NEW)


def key(row):
    return (int(row["gamma"]), float(row["depth"]), int(row["rv_minutes"]), row["clock"])


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def save(name, rows):
    # The existing serializer creates a temporary file beside its target.
    stats.write(name, rows)


def old_checks(panel):
    source = HERE.parent / "h3-signed-rv-depth/raw.csv"
    seen = set()
    max_error = 0.
    with source.open(newline="") as stream:
        for r in csv.DictReader(stream):
            g, d, k, s = int(r["gamma"]), float(r["depth"]), int(r["rv_minutes"]), int(r["seed"])
            identity = (g, d, k, s)
            if identity in seen or s not in OLD:
                raise ValueError("Duplicate or unexpected old open reference")
            seen.add(identity)
            expected = [float(r[m]) for m in stats.MODES]
            error = np.abs(panel[g,d,k,"open"][s-OLD.start] - expected).max()
            max_error = max(max_error, error)
    assert len(seen) == 2*40*4*256 and max_error < 1e-13
    phases = defaultdict(dict)
    for r in read_csv(HERE.parent / "h3-clock-checks/phase_replication_offsets_raw.csv"):
        if r["coverage"] != "full":
            continue
        s, k, off = int(r["seed"]), int(r["step"]), int(r["offset"])
        if off in phases[s,k]:
            raise ValueError("Repeated D=1 phase reference")
        phases[s,k][off] = [float(r[m]) for m in ("fixed", "active_1", "active_3", "active_5", "active_15")]
    assert set(phases) == {(s,k) for s in OLD for k in stats.STEPS}
    phase_err = 0.
    for (s,k), offsets in phases.items():
        assert set(offsets) == set(range(k))
        avg = np.mean([offsets[o] for o in range(k)],axis=0)
        for clock, ref in (("open",offsets[0]), ("pooled",avg)):
            phase_err = max(phase_err, np.abs(panel[1,1.,k,clock][s-OLD.start]-ref).max())
    assert phase_err < 1e-13
    negative_rows = 0
    for r in read_csv(HERE.parent / "h3-clock-checks/negative_phases.csv"):
        if r["coverage"] != "full" or r["offset"] not in ("0","pooled"):
            continue
        clock = "open" if r["offset"] == "0" else "pooled"
        h,k = int(r["hedge"]), int(r["step"])
        mat = panel[-1,1.,k,clock]
        x = mat[:, stats.MODES.index(f"rv_{h}")] - mat[:,0]
        np.testing.assert_allclose(x.mean(), float(r["mean_pp"]), atol=1e-13, rtol=0)
        assert (x<0).sum() == int(r["lower"]) and (x>0).sum() == int(r["higher"])
        negative_rows += 1
    assert negative_rows == 6
    print(f"Historical open RVs checked: {len(seen)*5}, max deviation {max_error:.3g}; "
          f"D=1 phase checks: {len(phases)*5*2}, max deviation {phase_err:.3g}; "
          f"negative-gamma D=1 summaries: {negative_rows}", flush=True)


def verify_new(tables):
    for filename, rows in zip(("direct.csv","summary.csv","winners.csv"), tables, strict=True):
        source = read_csv(SOURCE / filename)
        assert len(source) == len(rows)
        for prev, row in zip(source,rows,strict=True):
            assert set(prev) == set(row)
            for col, val in row.items():
                if isinstance(val, (float,np.floating)):
                    if not np.isclose(float(prev[col]),val, rtol=1e-11, atol=1e-14):
                        raise ValueError(f"{filename}: {col} mismatch {val} vs {prev[col]}")
                elif prev[col] != str(val):
                    raise ValueError(f"{filename}: {col} mismatch {val} vs {prev[col]}")
        print(f"Verified all {len(rows)} rows in {filename} for cohort 48M",flush=True)


def summarize():
    RESULTS.mkdir(exist_ok=True)
    stats.HERE = RESULTS
    stats.SEEDS = OLD
    with TemporaryDirectory() as workdir:
        unpacked = Path(workdir)/"pairs.csv"
        with gzip.open(RAW,"rb") as src, unpacked.open("wb") as dest:
            copyfileobj(src,dest)
        old_panel = stats.read_panel(unpacked)
    old_checks(old_panel)
    old = stats.make_tables(old_panel)
    for name, rows in zip(("direct_45m.csv", "summary_45m.csv", "winners_45m.csv"),old,strict=True):
        save(name,rows)
    stats.SEEDS = NEW
    new = stats.make_tables(stats.read_panel(SOURCE/"pairs.csv"))
    verify_new(new)
    aw,bw=({key(r):r for r in tables[2]} for tables in (old,new))
    ad,bd=({(*key(r),r["reference"]):r for r in tables[0]} for tables in (old,new))
    decisions,matched = [],[]
    for g,d,k,clock in stats.KEYS:
        if clock!="pooled":
            continue
        cell=(g,d,k,clock)
        row=dict(gamma=g,depth=d,rv_minutes=k)
        before, after=aw[cell],bw[cell]
        for label,winners,direct in (("45m",aw,ad),("48m",bw,bd)):
            w=winners[cell]
            row.update({f"winner_open_{label}":winners[g,d,k,"open"]["winner"],
                        f"winner_pooled_{label}":w["winner"],
                        f"better_than_3_{label}":w["better_than_3"],
                        f"all_means_below_minus_001_{label}":int(all(direct[*cell,ref]["mean_pp"]<-.01 for ref in stats.ALTERNATIVES)),
                        f"mean_3_frozen_pp_{label}":w["mean_3_frozen_pp"]})
        row["same_status"] = int(before["winner"]==after["winner"])
        refs = [ref for ref in stats.ALTERNATIVES if ad[*cell,ref]["direction"]!=bd[*cell,ref]["direction"]]
        row["changed_contrasts"] = " ".join(map(str,refs))
        decisions.append(row)
        for ref in stats.ALTERNATIVES:
            comp=dict(gamma=g,depth=d,rv_minutes=k,reference=ref)
            for label,direct in (("45m",ad),("48m",bd)):
                for field in ("direction","wins","losses","ties","p_holm","mean_pp","ci_low","ci_high","lower_001","higher_001"):
                    comp[field+"_"+label]=direct[*cell,ref][field]
            matched.append(comp)
    assert len(decisions)==320 and len(matched)==960
    save("pooled_decisions.csv",decisions)
    save("pooled_direct.csv",matched)


if __name__=="__main__":
    summarize()
