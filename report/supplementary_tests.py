"""Standalone bilingual statistical supplement. Prepared with OpenAI Codex (https://openai.com/codex/).

Run with v5/.venv/bin/python report/supplementary_tests.py.
Verify the saved tables and the full historical Holm families. Regenerating
the omitted adjustment inputs in memory requires a C++17 compiler.
"""
import csv
import sys
from dataclasses import dataclass
from functools import lru_cache
from html import escape
from itertools import groupby
from math import isclose
from pathlib import Path

from scipy.stats import binomtest, t

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[0] / "Report.ru.json").read_text(encoding="utf-8"))

REPORT = Path(__file__).resolve().parent
ROOT = REPORT.parent
HC = "comparison/hypothesis-checks/"
FM = HC + "four-market-checks/"
HF = "comparison/hedge-frequency-and-rv/"
TR = float(t.ppf(.975, 255))
sys.path.insert(0, str(ROOT / HC / "agent-population-behavior"))
from holm_history import DIAGNOSTIC, supplement_inputs


def read(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def check(a, b, context, tol=1e-7):
    if not isclose(a, b, rel_tol=tol, abs_tol=1e-300):
        raise ValueError((a, b, context))


@dataclass
class Row:
    label: str
    test: str
    unit: str
    estimate: float
    lo: float
    hi: float
    stat: float
    p: float
    holm: float
    n: str = "256"


@lru_cache(maxsize=None)
def exact(k, side):
    return binomtest(k, 256, .5, alternative=side).pvalue


@lru_cache(maxsize=None)
def exact_interval(k):
    return binomtest(k, 256).proportion_ci(confidence_level=.95, method="exact")


def mean(r, name, fields, two=False, adj="p_holm", raw="p", unit="pp"):
    x, lo, hi = (float(r[f]) for f in fields.split())
    stat = float(r.get("t") or (2 * x * TR / (hi - lo)))
    check(stat, 2 * x * TR / (hi - lo), name)
    p = float(r[raw])
    check(p, 2 * t.sf(abs(stat), 255) if two else t.sf(stat, 255), name)
    return Row(name, "t≠" if two else "t+", unit, x, lo, hi, stat, p, float(r[adj]))


def sign(r, name, wins, ci, two=False, adj="p_holm"):
    k = int(r[wins])
    lo, hi = (float(r[f]) for f in ci.split())
    if r.get("ties") or r.get("nonzero"):
        assert int(r.get("ties", 0)) == 0 and int(r.get("nonzero", 256)) == 256
    if "higher" in r:
        assert int(r["higher"]) + k == 256
    p = float(r["p"])
    check(p, exact(k, "two-sided" if two else "greater"), name)
    exact_ci = exact_interval(k)
    check(lo, exact_ci.low, name)
    check(hi, exact_ci.high, name)
    return Row(name, "K≠" if two else "K+", "%", 100*k/256, lo*100, hi*100, k, p, float(r[adj]))


def hypothesis(r, label, fields, wins="lower", adj="p_holm"):
    h = r.get("hypothesis", r.get("h"))
    interval = r.get("rv_minutes", r.get("rv_step", r.get("step")))
    title = " · ".join(x for x in (label, h, "k=" + interval) if x)
    if h.startswith("H3"):
        return sign(r, title, wins, fields.split(" ", 1)[1], adj=adj)
    return mean(r, title, fields, adj=adj)


def grouped(rows, key):
    for value, group in groupby(sorted(rows, key=key), key):
        yield value, list(group)


def build(en):
    def L(ru, eng):
        return eng if en else ru

    sections = []

    def add(pages, title, note, path, rows, size, *, selected_only=False, history=None):
        rows = list(rows)
        assert not any(row.label.startswith(DIAGNOSTIC + " ·") for row in rows)
        # Preserve the original step-down order even when some configurations
        # cannot be reported. Recompute those probabilities only in memory.
        family = [(row.p, row) for row in rows]
        if history:
            family.extend((p, None) for p in supplement_inputs(history))
        assert len(family) == size, (path, len(family), size)
        peak = 0.
        for i, (p, row) in enumerate(sorted(family, key=lambda item: item[0])):
            peak = min(1., max(peak, p*(size-i)))
            if row is not None:
                check(row.holm, peak, (title, row.label))
        shown = [row for row in rows if not selected_only or row.label]
        assert shown and all(row.label for row in shown)
        sections.append((pages, title, note, path, size, shown))

    f = HC+"six-defense-checks/primary_family.csv"
    labels = L([
        RU["h1_own_market_replay"], RU["pricing_error_dynamic_fixed"],
        RU["h2_control_variance_own_variance"], RU["mean_rv_control_variance_own_variance"],
        RU["rv5_threshold_timer_2"], RU["rv5_threshold_timer"]], [
        "H1 · own market − replay", "Pricing error · dynamic − fixed",
        "H2 · control variance − own variance", "Mean ΔRV (+γ) · control variance − own variance",
        "RV5 · threshold − timer (−γ)", "RV5 · threshold − timer (+γ)"])
    add("14, 19, 24, 42, 44", L(RU["order_replay_pricing_error_variance_and_trade_thresholds"], "Order replay, pricing error, variance and trade thresholds"),
        L(RU["scenarios_97_361_000_97_361_255_we"],
          "Scenarios 97,361,000–97,361,255. We compare means. The threshold tests use five-minute RV. Other RV tests use one-minute returns."),
        f, (mean(r, name, "mean t_low t_high", True, raw="p_raw", unit=r["unit"])
            for r, name in zip(read(f), labels, strict=True)), 6)

    f = HC+"h3-rv-report-check/hypotheses.csv"
    add("16, 19, 25, 38", L(RU["baseline_v5_at_four_rv_sampling_intervals"], "Baseline v5 at four RV sampling intervals"),
        L(RU["scenarios_48_000_000_48_000_255_dealers"],
          "Scenarios 48,000,000–48,000,255. Dealers hedge every minute. We average all sampling offsets within each day. This is the benchmark for the 30-minute calibration."),
        f, (hypothesis(r, "", "estimate estimate_ci95_low estimate_ci95_high", adj="p_holm_12") for r in read(f)), 12)

    f = FM+"03-execution/hypotheses.csv"
    regimes = dict(baseline=L(RU["full_execution"],"Full execution"), spread=L(RU["spread"],"Spread"),
                   limit=L(RU["price_limit"],"Price limit"), both=L(RU["limit_and_spread"],"Limit and spread"))
    rows = []
    for r in read(f):
        title = f"{regimes[r['regime']]} · {r['hypothesis']} · k={r['step']}"
        rows.append(sign(r, title, "lower", "prob_lo prob_hi") if r["hypothesis"].startswith("H3")
                    else mean(r, title, "mean_pp lo95_pp hi95_pp"))
    add("16, 20, 23", L(RU["price_limits_and_spreads"], "Price limits and spreads"),
        L(RU["scenarios_96_310_000_96_310_255_h3"],
          "Scenarios 96,310,000–96,310,255. H3_lag uses the preceding price and H3_current uses the current clearing price. H1 and H2 use the preceding price."), f, rows, 64)

    f = FM+"primary_family.csv"
    labels = L([RU["price_gap_event_constant_depth"],RU["price_gap_event_random_episodes"],
                RU["rv_event_constant_depth"],RU["rv_event_random_episodes"],
                RU["h2_five_strikes_one"], RU["rv_gap_limit_and_spread_full_execution"]],
               ["Price gap · event − constant depth", "Price gap · event − random episodes",
                "ΔRV · event − constant depth", "ΔRV · event − random episodes",
                "H2 · five strikes − one", "ΔRV gap · limit and spread − full execution"])
    add("17, 18, 23", L(RU["direct_comparisons_of_market_mechanisms"],"Direct comparisons of market mechanisms"),
        L(RU["an_event_is_a_drop_in_depth_after"],
          "An event is a drop in depth after a reference price move. The price gap is a percentage of the control price. The final row compares the gap between current and lagged delta."),
        f, (mean(r, name, "estimate individual_lo95 individual_hi95", True, "p_holm6") for r, name in zip(read(f), labels, strict=True)), 6)

    f = HC+"h2-news-seasonality/primary.csv"
    add("18", L(RU["h2_and_intraday_news_intensity"],"H2 and intraday news intensity"),
        L(RU["the_flat_profile_preserves_expected_daily_news_variance"],
          "The flat profile preserves expected daily news variance. We test the sign of H2 and then compare H2 across news profiles."),
        f, (mean(r, L(RU["flat_news_profile"],"Flat profile") if r["test"]=="flat_positive" else L(RU["flat_baseline"],"Flat − baseline"),
                 "mean_pp ci_low ci_high", r["test"]!="flat_positive") for r in read(f)), 2)

    f = HC+"h2-hour-boundaries/results/h2.csv"
    names = {"H2_full_equal":L(RU["both_rules"],"Both rules"),"H2_full":L(RU["full_hour"],"Full hour"),
             "H2_equal":L(RU["full_blocks"],"Complete intervals"),"equal_minus_full":L(RU["complete_intervals_full_hour"],"Complete intervals − full hour")}
    for family, size in (("H2_7",7), ("shift_3",3)):
        add("19", L(RU["h2_by_time_window"],"H2 by time window") if size==7 else L(RU["change_in_h2_under_shorter_windows"],"Change in H2 under shorter windows"),
            L(RU["the_two_rules_coincide_at_k_1_at"],
              "The two rules coincide at k=1. At k=3, 5 and 15, complete intervals cover 57, 55 and 45 minutes of each hour."),
            f, (mean(r, f"{names[r['contrast']]} · k={r['step']}", "mean_pp ci_low ci_high", size==3)
                for r in read(f) if r["family"] == family), size)

    f = HF+"h3-current-auction/summary.csv"
    names = {"lag-fixed":L(RU["lagged_fixed"],"Lagged − fixed"),
             "current-fixed":L(RU["current_fixed"],"Current − fixed"),
             "current-lag":L(RU["current_lagged"],"Current − lagged")}
    add("21", L(RU["price_used_to_calculate_delta"],"Price used to calculate delta"),
        L(RU["long_gamma_at_1_k_counts_the_pairs"],
          "Long gamma at 1×. K counts the pairs in which the first rule yields lower daily RV. The direct comparison of the two pricing rules is two-sided."),
        f, (sign(r, f"{names[r['contrast']]} · k={r['rv_minutes']}", "lower", "fraction_low fraction_high",r["alternative"]=="two-sided")
            for r in read(f) if r["clock"]=="phase_mean"), 6)

    f = "comparison/depth-and-news/h3-depth-replication/summary.csv"
    add("26", L(RU["refined_depth_grid_for_v4_and_v5"],"Refined depth grid for v4 and v5"),
        L(RU["the_44_million_series_uses_long_gamma_one"],
          "The 44 million series uses long gamma, one-minute hedging and one-minute RV. K counts reductions relative to the fixed hedge."),
        f, (sign(r, f"{r['version']} · D={r['depth']}×", "stabilized","ci_low ci_high") for r in read(f)), 68)

    f = HF+"h3-frequency-depth/summary.csv"
    end = HF+"h3-frequency-depth/endpoints.csv"
    rows = []
    for r in read(f)+read(end):
        h, ref = r["contrast"].split("-")
        depth = r.get("depth","12−0.5")
        ref_label = L(RU["fixed"],"fixed") if ref=="frozen" else ref
        rows.append(sign(r, f"D={depth}× · {h} − {ref_label}", "wins","prob_low prob_high",ref!="frozen"))
    add("26", L(RU["hedge_intervals_at_40_depths"],"Hedge intervals at 40 depths"),
        L(RU["the_45_million_series_uses_one_minute_rv"],
          "The 45 million series uses one-minute RV and long gamma. Each contrast subtracts the second hedge rule from the first. Intervals are in minutes. K counts negative differences. The last two rows compare the contrast at 12× with the contrast at 0.5×."),
        [f,end], rows, 202)

    f = HC+"agent-population-behavior/summary.csv"
    codes = L(RU["labels_follow_the_source_table_size_denotes_market"],
              "Labels follow the source table. size denotes market size, mix gives fundamentalist and chartist counts, memory is the lookback window, trend measures trend demand and rev denotes mean reversion.")
    stress = L(RU["the_table_covers_markets_with_at_least_100"],
               "The table covers markets with at least 100 participants. The adjustment includes all original configurations.")
    for base in [True,False]:
        add("17, 20, 28", L(RU["market_composition_and_behavior"],"Market composition and behavior")+(" · k=1" if base else " · k=3, 5, 15"),
            stress+" "+codes, f, (hypothesis(r,r["scenario"], "estimate ci_low ci_high","count_direction") for r in read(f)
                                   if (r["step"]=="1")==base),57 if base else 171,
            history="minute" if base else "longer")

    f = "comparison/SPY-market-data/intraday-holdout-check/hedge_check.csv"
    for k, rr in grouped(read(f),lambda r:r["minutes"]):
        add("38", L(RU["activity_calibration"],"Activity calibration")+f" · {k} "+L(RU["min"],"min"),
            L(RU["the_interval_measures_the_decay_of_intraday_activity"],
              "The interval measures the decay of intraday activity. Each calibration has its own family of 12 tests. Comparing decisions across models does not test equality of effect sizes."),
            f, (hypothesis(r,"","estimate ci_lo ci_hi") for r in rr),12)

    f = HC+"spy-recalibrated/hypotheses.csv"
    for (model, family), rr in grouped(read(f), lambda r:(r["model"],r["family"])):
        if model not in ("v5","q2") or (model=="v5" and family=="primary"):
            continue
        main = family=="primary"
        title = ("v5" if model=="v5" else L(RU["quarterly_calibration"],"Quarterly calibration"))+" · "
        add("38", title + (L(RU["baseline"],"baseline") if main else L(RU["stress_tests"],"stress tests")),
            L(RU["the_model_has_no_intraday_activity_multiplier"],"The model has no intraday activity multiplier.") +
            ("" if main else " "+stress+" "+codes+" "+L(RU["we_report_276_decisions_across_23_configurations"], "We report 276 decisions across 23 configurations.")),
            f, (hypothesis(r,r["case"],"estimate estimate_lo estimate_hi") for r in rr),12 if main else 288,
            history=None if main else model)

    f = FM+"04-empirical/calendar_summary.csv"
    names = [L(RU["daily_rv"],"Daily RV"), L(RU["final_hour_rv_preceding_hour_rv"],"Final hour RV − preceding hour RV")]
    add("39", L(RU["spy_expiration_calendar"],"SPY expiration calendar"),
        L(RU["tuesday_and_thursday_versus_the_other_weekdays_b"],
          "Tuesday and Thursday versus the other weekdays. B is the change in the mean weekly gap after the new expirations. We use 22 complete weeks before the change and 20 after it. The two-sided test uses a centered block bootstrap with four-week blocks and 10,000 draws. The interval is a percentile interval."),
        f,(Row(name,"B≠","pp",float(r["post_minus_pre"]),float(r["ci_low"]),float(r["ci_high"]),float(r["post_minus_pre"]),float(r["p"]),float(r["p_holm"]),"22+20")
           for r,name in zip(read(f),names,strict=True)),2)

    for folder, code, levels in [
        ("01-depth/hypotheses.csv","mode",dict(constant=L(RU["constant"],"Constant"),random=L(RU["random_episodes"],"Random episodes"),
                                               event=L(RU["reference_price"],"Reference price"), endogenous=L(RU["own_price"],"Own price"))),
        ("02-strikes/summary.csv","portfolio",dict(atm=L(RU["one"],"One"),narrow=L(RU["three"],"Three"),wide=L(RU["five"],"Five"),
                                                     wide_gamma=L(RU["five_with_matched_gamma"],"Five with matched gamma")))]:
        f = FM+folder
        depth = code=="mode"
        for level, rr in grouped(read(f),lambda r:r[code]):
            add("17, 20, 28" if depth else "18, 28", (L(RU["depth"],"Depth") if depth else L(RU["strikes"],"Strikes"))+" · "+levels[level],
                L(RU["scenario_series_96_310_000_each_specification_has"],
                  "Scenario series 96,310,000. Each specification has a separate Holm adjustment for 12 secondary tests."),
                f, (hypothesis(r,"","estimate ci_low ci_high" if depth else "estimate lo hi",adj="p_holm12" if depth else "p_holm_12") for r in rr),12)

    f = "comparison/dealer-hedging/mixed-dealer-gamma/primary.csv"
    add("43", L(RU["dealers_with_opposite_gamma_exposures"],"Dealers with opposite gamma exposures"),
        L(RU["the_percentage_gives_each_dealer_s_probability_of"],
          "The percentage gives each dealer’s probability of holding a long position. Dynamic minus fixed hedging at 1×. Dealers hedge every three minutes and RV uses five-minute returns. At 50%, the mean includes two ties."),
        f, (mean(r,f"{float(r['p'])*100:.0f}% · h=3 · k=5","mean ci_low ci_high",True,raw="p_t") for r in read(f)),3)

    f = HF+"h3-schedule-grid-replication/summary.csv"
    def grid(r):
        mode = L(RU["open"],"open") if r["clock"]=="open" else L(RU["all_offsets"],"all offsets")
        return f"{'+' if r['gamma']=='1' else '−'}γ · D={r['depth']}× · h={r['hedge']} · k={r['rv_minutes']} · {mode}"
    add("40", L(RU["full_grid_for_the_interactive_table"],"Full grid for the interactive table"),
        L(RU["the_48_million_series_h_is_the_hedge"],
          "The 48 million series. h is the hedge interval in minutes. K counts reductions in RV relative to the fixed hedge. The two-sided test also detects a majority of increases when K < 128."),
        f, (sign(r,grid(r),"wins","prob_low prob_high",True) for r in read(f)),2560)
    # Report the two direct schedule contrasts cited in the depth section.
    # Recompute both complete adjustments before selecting the focal comparisons.
    for series, f in (("45", HF+"h3-phase-cohort-check/results/direct_45m.csv"),
                      ("48", HF+"h3-schedule-grid-replication/direct.csv")):
        rows = []
        for r in read(f):
            focus = (r["clock"] == "pooled" and r["gamma"] == "1" and float(r["depth"]) == 1
                     and r["rv_minutes"] == "5" and r["reference"] == "1")
            name = "+γ · D=1× · h=3 − h=1 · k=5" if focus else ""
            rows.append(sign(r, name, "wins", "prob_low prob_high", two=True))
        assert sum(bool(r.label) for r in rows) == 1
        add("26", L(RU["three_minute_versus_one_minute_hedging"] + series + RU["million_series"],
                    "Three-minute versus one-minute hedging · " + series + " million series"),
            L(RU["we_show_the_direct_comparison_cited_in_the"],
              "We show the direct comparison cited in the report. Both rules update the hedge using the previous price. K counts pairs with lower five-minute RV under three-minute hedging. We average all sampling offsets within each day."),
            f, rows, 1920, selected_only=True)

    f = HF+"h3-current-schedule-phases/direct.csv"
    add("27", L(RU["current_price_delta_and_the_hedging_interval"], "Current-price delta and the hedging interval"),
        L(RU["series_97_361_000_at_1_we_subtract"],
          "Series 97,361,000 at 1×. We subtract daily RV with one-minute hedging from daily RV at interval h. Dealers trade simultaneously under both rules. We average over all common trading offsets within each replication. Figure 3 compares simultaneous and staggered trading descriptively."),
        f, (mean(r, ("+γ" if r["gamma"]=="1" else "−γ") + f" · h={r['h']} − h=1 · k={r['k']}",
                 "mean lo hi", two=True) for r in read(f)), 12)

    f = HF+"h3-current-auction-stress/summary.csv"
    rows = []
    population = {r["scenario"] for r in read(HC+"agent-population-behavior/summary.csv")}
    for r in read(f):
        if r["family"] != "H3":
            continue
        assert r["contrast"] == "current-fixed" and r["clock"] == "phase_mean" and r["window"] == "day"
        h, u = int(r["hedge"]), int(r["units"])
        keep = (float(r["depth"]) == 1 and r["rv_minutes"] == "1" and
                ((h == 1 and u == 650 and r["scenario"] in population) or
                 (h == 15 and u in (650,1300) and r["scenario"]=="base")))
        name = f"{r['scenario']} · +{u} · h={h} · k=1" if keep else ""
        rows.append(sign(r, name, "wins", "prob_low prob_high"))
    assert sum(bool(r.label) for r in rows) == 20
    add("21, 27, 28", L(RU["current_price_delta_by_position_and_market_composition"], "Current-price delta by position and market composition"),
        L(RU["series_48_000_000_at_1_with_long"],
          "Series 48,000,000 at 1× with long gamma. The report covers 18 market compositions at h=1 and two position sizes at h=15. Dealers follow a schedule anchored at the open. K counts reductions in one-minute RV relative to a fixed hedge.")
        + " " + stress + " " + codes, f, rows, 1024, selected_only=True, history="current")

    f = FM+"04-empirical/quote_summary.csv"
    days = FM+"04-empirical/quote_days.csv"
    quote_rows = []
    for r in read(f):
        gap = [float(day[r["contrast"]]) for day in read(days)]
        n, k = len(gap), sum(v < 0 for v in gap)
        assert n == int(r["days"]) == 5 and k == int(r["negative"]) and n-k == int(r["positive"])
        check(sum(gap) / n, float(r["mean_bp"]), r["contrast"])
        test = binomtest(k, n, .5, alternative="two-sided")
        check(test.pvalue, float(r["p_sign"]), r["contrast"])
        ci = test.proportion_ci(confidence_level=.95, method="exact")
        name = (L(RU["shallow_deep"], "Shallow − deep") if r["contrast"]=="shallow_minus_deep_bp"
                else L(RU["final_hour_gap_preceding_hour_gap"], "Final-hour gap − preceding-hour gap"))
        quote_rows.append(Row(name, "K≠", "%", 100*k/n, 100*ci.low, 100*ci.high, k,
                              test.pvalue, float(r["p_holm"]), str(n)))
    add("39", L(RU["depth_and_absolute_price_changes_in_spy"], "Depth and absolute price changes in SPY"),
        L(RU["quote_pilot_october_7_11_2013_k_counts"],
          "Quote pilot, October 7–11, 2013. K counts days with a negative contrast. The first row compares absolute one-minute returns at low and high depth. The second measures how this gap changed near the close. A trading day is one observation. Power is low with five days and we assume independent daily signs."),
        [f,days], quote_rows, 2)

    return sorted(sections,key=lambda s:int(s[0].split(",")[0]))


STYLE = """
*{box-sizing:border-box}
:root{--ink:#11264b;--blue:#214aa8;--rule:#d1dcf0;--pale:#edf3ff}
body{margin:0;background:#f6f8fc;color:var(--ink);font:16px/1.5 Arial,sans-serif}
main{max-width:1280px;margin:0 auto;padding:36px 28px}
h1{margin:6px 0 8px;line-height:1.1;font-size:clamp(1.95rem,4.5vw,3rem)}
p{margin:8px 0}
.kicker{color:var(--blue);font-weight:bold;letter-spacing:.05em;text-transform:uppercase;font-size:.8rem}
header{border-bottom:3px solid var(--blue);padding:0 0 14px}
.guide{display:grid;grid-template-columns:1fr 1fr;gap:12px 32px;margin:14px 0 22px;font-size:.94rem}
.guide p{margin:4px 0}b,summary{color:var(--blue)}
nav{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:20px 0}
select,input,button{font:inherit;font-size:.94rem;color:var(--ink);padding:10px 12px;border:1px solid #91a7d0;border-radius:6px;background:#fff;min-height:42px}
button,select,summary{cursor:pointer}
button:hover,summary:hover{background:var(--pale)}
input{flex:1;min-width:160px}button:focus-visible,select:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #c87322}
details{border:1px solid var(--rule);border-radius:8px;background:white;margin:10px 0}
summary{display:flex;align-items:center;gap:12px;padding:14px 18px;font-weight:bold;list-style:none}
summary::-webkit-details-marker{display:none}
summary:before{content:"+";width:1em;font-size:1.35rem;line-height:1;font-weight:400}
details[open]>summary:before{content:"−"}
summary span{flex:1}
summary small{font-weight:400;color:#475e85}
.note,.source{margin:4px 18px 14px;font-size:.91rem}
.source{margin-top:12px;overflow-wrap:anywhere;color:#455c82}
code{font-size:.85rem}
.scroll{overflow:auto;max-height:72vh}
table{border-collapse:separate;border-spacing:0;width:100%;font-size:.9rem;font-variant-numeric:tabular-nums}
td,th{padding:9px 10px;text-align:right;border-bottom:1px solid #dbe4f4;white-space:nowrap}
td:first-child,th:first-child{text-align:left;padding-left:18px;white-space:normal;min-width:195px}
td:last-child,th:last-child{text-align:left;padding-right:18px;min-width:155px}
.direction{display:block;font-size:.92em;white-space:normal;line-height:1.25;font-weight:normal}
th{position:sticky;top:0;z-index:1;background:var(--pale)}
tbody tr:nth-child(even){background:#f7f9fc}
tbody tr:hover{background:#eef4ff}
.yes{color:#105f4d;font-weight:bold}
.no{color:#515d71}
footer{margin:24px 0;color:#526785;font-size:.84rem}
[hidden]{display:none!important}
@media(max-width:780px){
 main{padding:20px 12px}.guide{grid-template-columns:1fr;gap:0}
 nav input{flex-basis:100%}summary{font-size:.93rem;flex-wrap:wrap;gap:8px;padding:12px}
 summary small{width:100%;padding-left:29px}.note,.source{margin:6px 12px 12px}
}
@media print{
 @page{size:A4 landscape;margin:12mm}
 body{background:white;font-size:10pt}
 nav,output{display:none}
 main{max-width:none;padding:0}
 .scroll{overflow:visible;max-height:none}
 table{font-size:8pt}tr{break-inside:avoid}td,th{padding:4px}
 thead{display:table-header-group}
 summary{break-after:avoid}th{position:static}
}
"""

JS = """
// Interactive filters prepared with OpenAI Codex (https://openai.com/codex/).
const page=document.querySelector('#page'), search=document.querySelector('#search');
const panels=[...document.querySelectorAll('details')].map(el=>({
  el,title:el.querySelector('summary span').textContent.toLowerCase(),
  pages:el.dataset.pages.split(', '),badge:el.querySelector('summary small'),
  rows:[...el.querySelectorAll('tbody tr')].map(tr=>[tr,tr.textContent.toLowerCase()])
}));
const format=n=>n.toLocaleString(document.documentElement.lang);
function filter(){
  const q=search.value.trim().toLowerCase();
  let total=0;
  for(const {el,title,pages,badge,rows} of panels){
    let count=0;
    const eligible=!page.value||pages.includes(page.value);
    for(const [tr,text] of rows){
      const hit=eligible&&(!q||title.includes(q)||text.includes(q));
      tr.hidden=!hit;
      if(hit) count++;
    }
    el.hidden=!count;
    if(q||page.value)el.open=!!count;
    badge.textContent=badge.dataset.prefix+format(count);
    total+=count;
  }
  document.querySelector('output').textContent=format(total);
}
page.onchange=filter;search.oninput=filter;
for(const button of document.querySelectorAll('button')){
  button.onclick=()=>{for(const {el} of panels)if(!el.hidden)el.open=button.id==='expand'};
}
"""

def render(en):
    def L(ru, eng):
        return eng if en else ru

    def num(x):
        return x if en else x.replace(".", ",")

    def value(x, digits=5):
        return num(f"{x:.{digits}f}").replace("-", "−")

    def prob(x):
        if x==1:
            return "1"
        if x>.99995:
            return "&gt;" + num("0.99995")
        return num(f"{x:.5g}").replace("e-", "e−")

    lang = L("ru", "en")
    sections = build(en)
    total = sum(len(s[-1]) for s in sections)
    pages = sorted({int(p) for s in sections for p in s[0].split(", ")})
    title = L(RU["tests_description"],"Supplementary statistical tests")
    labels = L([RU["comparison"],RU["test"],"n",RU["effect"],RU["label_95_ci"],RU["statistic"],"p",RU["holm_p"],RU["decision"]],
               ["Comparison","Test","n","Estimate","95% CI","Statistic","Raw p","Holm p","Decision"])
    head = "".join(f'<th scope="col">{s}</th>' for s in labels)
    options = "".join(f'<option>{p}</option>' for p in pages)
    placeholder = L(RU["search_by_title_or_table_entry"],"Search by title or table entry")
    html = [f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="generator" content="OpenAI Codex">
<title>{title} · 0DTE</title><style>{STYLE}</style></head><body><main>
<header><div class="kicker">0DTE · {L(RU["financial_mathematics"],'Financial Mathematics')} · v5</div>
<h1>{title}</h1>
<p>{L(RU["each_section_gives_the_size_of_the_original"], 'Each section gives the size of the original Holm family and the number of tests shown. Page numbers refer to the main report. Some tests reuse the same scenarios.')}</p></header>
<div class="guide"><div>
<p><b>H1</b> {L(RU["for_short_gamma_h1_compares_the_effect_of"], 'For short gamma, H1 compares the effect of hedging on daily realized volatility (RV) at 0.5× and 2× depth. We subtract RV with a fixed opening hedge from RV with dynamic hedging.')}</p>
<p><b>H2</b> {L(RU["at_each_depth_we_subtract_the_effect_in"], 'At each depth we subtract the effect in the preceding hour from the final-hour effect. We then take the difference between 0.5× and 2×, as in H1.')}</p>
<p><b>H3</b> {L(RU["for_long_gamma_at_1_h3_concerns_the"], 'For long gamma at 1×, H3 concerns the share of pairs with strictly lower daily RV under dynamic hedging. The RV sampling interval k and hedge interval h are in minutes.')}</p>
</div><div>
<p><b>t+</b> H₀ μ ≤ 0, Hₐ μ &gt; 0. <b>t≠</b> H₀ μ = 0, Hₐ μ ≠ 0. {L(RU["paired_t_tests_use_the_mean_contrast_across"],'Paired t-tests use the mean contrast μ across 256 scenarios with 255 degrees of freedom. Effects are in percentage points (pp) or basis points (bp).')}</p>
<p><b>K+</b> H₀ π ≤ 50%, Hₐ π &gt; 50%. <b>K≠</b> H₀ π = 50%, Hₐ π ≠ 50%. {L(RU["exact_sign_tests_use_the_count_k_of"],'Exact sign tests use the count K of reductions among nonzero pairs. π is the probability of a reduction. For K≠, rejecting H₀ indicates that declines predominate if K &gt; n/2 and increases predominate if K &lt; n/2. The SPY calendar test (B≠) tests H₀ δ = 0 against Hₐ δ ≠ 0, where δ denotes the change in the gap.')}</p>
<p><b>α = 5%</b> {L(RU["we_reject_h_when_the_holm_adjusted_p"], 'We reject H₀ when the Holm-adjusted p-value is below 0.05. Pointwise 95% intervals use Student’s t for means and Clopper–Pearson limits for proportions.')}</p>
</div></div>
<nav><select id="page" aria-label="{L(RU["report_page"],'Report page')}"><option value="">{L(RU["all_pages"],'All pages')}</option>{options}</select>
<input id="search" type="search" aria-label="{placeholder}" placeholder="{placeholder}">
<button id="expand">{L(RU["expand_all"],'Expand all')}</button><button id="close">{L(RU["collapse_all"],'Collapse all')}</button>
<span>{L(RU["rows"],'Rows')} <output aria-live="polite">{total}</output></span></nav>"""]
    for i, (pages, title, note, paths, size, rows) in enumerate(sections):
        prefix = (L(RU["page_prefix"],"Page " if "," not in pages else "Pages ")+pages
                  +L(RU["holm"]," · Holm ")+str(size)+L(RU["shown"]," · shown "))
        html.append(f'<details data-pages="{pages}"{" open" if i==0 else ""}><summary><span>{escape(title)}</span>'
                    f'<small data-prefix="{prefix}">{prefix}{len(rows)}</small></summary><p class="note">{escape(note)}</p>'
                    f'<div class="scroll" tabindex="0"><table aria-label="{escape(title)}"><thead><tr>{head}</tr></thead><tbody>')
        for r in rows:
            digits = 3 if r.unit=="%" else 5
            unit = {"%":"%", "pp":L(RU["pp"]," pp"), "bp":L(RU["bp"]," bp")}[r.unit]
            name = r.label
            if not en and "D=" in name:
                name = name.replace(".",",").replace(RU["fixed_prefix"], RU["fixed"])
            decision = L(RU["reject_h"],"Reject H₀") if r.holm<.05 else L(RU["do_not_reject_h"],"Do not reject H₀")
            if r.holm < .05:
                if r.test.startswith("K"):
                    assert r.estimate != 50
                    direction = (L(RU["declines_predominate"], "declines predominate") if r.estimate > 50
                                 else L(RU["increases_predominate"], "increases predominate"))
                else:
                    direction = (L(RU["positive_mean_difference"], "positive mean difference") if r.estimate > 0
                                 else L(RU["negative_mean_difference"], "negative mean difference"))
                decision += f'<span class="direction">{direction}</span>'
            statistic = str(r.stat) if r.test.startswith("K") else value(r.stat, 5 if r.test=="B≠" else 3)
            html.append(f'<tr><td>{escape(name)}</td><td>{r.test}</td><td>{r.n}</td>'
                        f'<td>{value(r.estimate,digits)}{unit}</td>'
                        f'<td>[{value(r.lo,digits)}{L("; ",", ")}{value(r.hi,digits)}]</td>'
                        f'<td>{statistic}</td><td>{prob(r.p)}</td><td>{prob(r.holm)}</td>'
                        f'<td class="{"yes" if r.holm<.05 else "no"}">{decision}</td></tr>')
        files = [paths] if isinstance(paths,str) else paths
        refs = "<br>".join(f"<code>{escape(path)}</code>" for path in files)
        html.append(f'</tbody></table></div><p class="source">{L(RU["data"],"Data")} · {refs}</p></details>')
    html.append(f"""<footer>{L(RU["results_come_from_the_archived_project_tables_where"],'Results come from the archived project tables. Where t was unavailable, we recovered it from the mean and t-interval limits. We verified raw p-values for the t and sign tests and checked each Holm adjustment before rounding.')}<br>
{L(RU["build"],'Build')} · <code>report/supplementary_tests.py</code> · <a href="https://openai.com/codex/">OpenAI Codex</a></footer>
</main><script>{JS}</script></body></html>""")
    return "\n".join(html)


if __name__ == "__main__":
    versions = {lang: render(lang=="en") for lang in ("ru","en")}
    for lang, text in versions.items():
        (REPORT / f"Tests-{lang}.html").write_text(text,encoding="utf-8")
