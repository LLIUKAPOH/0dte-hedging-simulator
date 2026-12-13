# OpenAI Codex (https://openai.com/codex/).
"""Check explicitly stored scenario IDs against older project outputs. Prepared with OpenAI Codex."""
import csv
import gzip
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASES = [ROOT/name for name in ("v2","v3","v4-daily","v4","v5","comparison")]
TRAIN = set(range(97_360_000, 97_360_128))
TEST = set(range(97_361_000, 97_361_256))


def main():
    assert TRAIN.isdisjoint(TEST)
    audit_file = HERE/"seed_audit.json"
    recorded = json.loads(audit_file.read_text()) if audit_file.exists() else None
    sources = {}
    prior = set()
    for folder in BASES:
        for p in sorted(folder.rglob("*")):
            if HERE in p.parents or any(part.startswith(".") for part in p.relative_to(ROOT).parts):
                continue
            if recorded is not None and str(p.relative_to(ROOT)) not in recorded["sources"]:
                continue
            ids = set()
            if p.suffix == ".csv" or p.name.endswith(".csv.gz"):
                opener = gzip.open if p.suffix == ".gz" else open
                with opener(p, "rt", newline="", encoding="utf-8-sig") as f:
                    rows = csv.reader(f)
                    header = next(rows, [])
                    if "seed" not in header:
                        continue
                    col = header.index("seed")
                    ids = {int(r[col]) for r in rows if r and r[col]}
            elif p.suffix == ".npz":
                with np.load(p, allow_pickle=False) as data:
                    for name in ("seed", "seeds"):
                        if name in data:
                            ids.update(map(int, np.ravel(data[name])))
            if ids:
                if not ids.isdisjoint(TRAIN | TEST):
                    raise ValueError(f"Seed reuse: {p}")
                prior.update(ids)
                sources[str(p.relative_to(ROOT))] = len(ids)
    if not set(range(48_000_000,48_000_256)).issubset(prior) or not sources:
        raise ValueError("Prior archives missing")
    audit = dict(train_n=len(TRAIN),test_n=len(TEST),
        distinct_prior_ids=len(prior),archives_checked=len(sources),intersection=0,
        sources=sources)
    if recorded is None:
        audit_file.write_text(json.dumps(audit,indent=2,ensure_ascii=False)+"\n")
    elif audit != recorded:
        raise ValueError("The pre-run seed audit does not reproduce from the recorded archives")


if __name__ == "__main__":
    main()
