# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""Descriptive clock and daily composition check at calibrated depth and news."""
import csv
import gzip
from run import HERE, SEEDS, STEPS, audit, matrix, np, params, rv, simulate_batch


def dealer_days(seeds):
    days = [matrix(seeds,.5)]
    for day in range(1,4):
        u = [np.random.default_rng(np.random.SeedSequence(int(s),spawn_key=(79,day))).random(20)
             for s in seeds]
        days.append(np.where(np.array(u)<.5,1,-1))
    return np.stack(days)


def phases(seeds, h):
    return np.stack([np.random.default_rng(np.random.SeedSequence(int(s),spawn_key=(80,h)))
                     .permutation(np.arange(20)%h) for s in seeds])


if __name__ == "__main__":
    with gzip.open(HERE/"timing.csv.gz","wt") as f:
        w = csv.writer(f)
        w.writerow(["seed","composition","clock","hedge","rv_step","rv","gap_pp","price_abs_pct",
                    "gross_per_day","abs_net_per_day"])
        for start in range(0,256,64):
            seeds = SEEDS[start:start+64]
            for label, signs in [("persistent",matrix(seeds,.5)),("daily",dealer_days(seeds)),
                                 ("neutral",matrix(seeds,"neutral"))]:
                fixed = simulate_batch(seeds,**params(1,1),dealer_signs=signs,rebalance=False)
                for h in (3,5,15):
                    for clock, phase in [("sync",None),("stagger",phases(seeds,h))]:
                        a = simulate_batch(seeds,**params(1,1),dealer_signs=signs,
                                           dealer_phases=phase,hedge_every=h,rebalance=True)
                        audit(a)
                        cols = [(100*abs(a["prices"]/fixed["prices"]-1)).mean(axis=(1,2)),
                                a["gross_flow"].sum(axis=2).mean(axis=1),
                                abs(a["hedge_flow"]).sum(axis=2).mean(axis=1)]
                        for k in STEPS:
                            val = rv(a["returns"],k)[1]
                            delta = val-rv(fixed["returns"],k)[1]
                            w.writerows((s,label,clock,h,k,*v) for s,*v in zip(seeds,val,delta,*cols))
