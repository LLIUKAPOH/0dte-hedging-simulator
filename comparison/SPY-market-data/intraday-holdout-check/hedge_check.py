# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Apply the original twelve hedge tests to the selected persistence specification."""
import csv
import json
from importlib.util import module_from_spec, spec_from_file_location


import numpy as np

from clock_profile import HERE, ORIGINAL, STUDY
from calibrated_results import contrasts
from inference import holm, paired_mean_test, sign_test
from paths import SEEDS, STEPS
from persistence import long_tapes


def run():
    # Use the earlier study's published generation code for all hedging paths.
    spec = spec_from_file_location("quarterly_hedge_panels", STUDY/"run.py")
    generator = module_from_spec(spec)
    spec.loader.exec_module(generator)
    with np.load(STUDY / "primary_intraday.npz") as archive:
        np.testing.assert_array_equal(archive["seeds"], SEEDS)
        np.testing.assert_array_equal(archive["rv_steps"], STEPS)
        old = archive["rv"][list(archive["cases"]).index("base")]
    new = generator.primary(long_tapes(ORIGINAL, SEEDS, minutes=30), ORIGINAL, "base")
    rows = []
    for minutes, values in ((15,old),(30,new)):
        group = []
        for hypothesis, by_step in contrasts(values).items():
            for step, delta in zip(STEPS, by_step, strict=True):
                test = sign_test(delta) if hypothesis == "H3" else paired_mean_test(delta)
                group.append(dict(minutes=minutes, hypothesis=hypothesis, rv_step=step, seeds=len(delta),
                                  mean_pp=float(delta.mean()), lower=int((delta<0).sum()),
                                  higher=int((delta>0).sum()), estimate=test["effect"],
                                  ci_lo=test["ci95"][0], ci_hi=test["ci95"][1], p=test["p"]))
        for row, p in zip(group, holm([r["p"] for r in group]), strict=True):
            row.update(p_holm=p, supported=p<.05)
        rows.extend(group)
    with (STUDY/"hypotheses.csv").open() as f:
        expected = {(r["hypothesis"],int(r["step"])):r for r in csv.DictReader(f)
                    if r["model"]=="intraday" and r["case"]=="base"}
    for row in rows[:12]:
        ref = expected[row["hypothesis"],row["rv_step"]]
        assert row["lower"] == int(ref["lower"])
        np.testing.assert_allclose([row["mean_pp"],row["p_holm"]],
                                   [float(ref["mean_pp"]),float(ref["p_holm"])], atol=1e-13,rtol=0)
    assert len(rows)==24
    dest=HERE/"hedge_check.csv"
    with dest.with_suffix(".csv.tmp").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    dest.with_suffix(".csv.tmp").replace(dest)


if __name__=="__main__":
    decision=json.loads((HERE/"persistence_decision.json").read_text())
    if decision["accept"]:
        run()
